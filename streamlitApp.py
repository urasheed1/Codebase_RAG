import streamlit as st
import os
import tempfile
import re
from urllib.parse import urlsplit
from github import Github
from git import Repo
from sentence_transformers import SentenceTransformer
from langchain_pinecone import PineconeVectorStore
from langchain_community.embeddings import HuggingFaceEmbeddings
from pinecone import Pinecone
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from openai import OpenAI

# Initialize Pinecone
pc = Pinecone(api_key=st.secrets["PINECONE_API_KEY"])
pinecone_index = pc.Index("codebase-rag")

# Initialize OpenAI client
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=st.secrets["GROQ_API_KEY"]
)

# Canonical GitHub repository identity, shared by indexing and retrieval.
def repository_identity(repo_url):
    parsed = urlsplit(repo_url.strip())
    path = parsed.path.rstrip("/")
    if path.endswith(".git"):
        path = path[:-4]
    if (parsed.scheme not in {"http", "https"} or
            parsed.netloc.lower() != "github.com" or
            parsed.query or parsed.fragment or
            not re.fullmatch(r"/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", path) or
            path.split("/")[-1] in {".", ".."}):
        raise ValueError("Enter a GitHub repository URL (https://github.com/owner/repo).")
    identity = path[1:].lower()
    return f"https://github.com/{identity}.git", identity


# The caller owns the temporary directory and its cleanup.
def clone_repository(repo_url, repo_path):
    Repo.clone_from(repo_url, repo_path)

# Function to get file content
def get_file_content(file_path, repo_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        rel_path = os.path.relpath(file_path, repo_path)
        return {"name": rel_path, "content": content}
    except Exception as e:
        st.error(f"Error processing file {file_path}: {str(e)}")
        return None

# Function to get main files content
def get_main_files_content(repo_path):
    SUPPORTED_EXTENSIONS = {'.py', '.js', '.tsx', '.jsx', '.ipynb', '.java', '.cpp', '.ts', '.go', '.rs', '.vue', '.swift', '.c', '.h'}
    IGNORED_DIRS = {'node_modules', 'venv', 'env', 'dist', 'build', '.git', '__pycache__', '.next', '.vscode', 'vendor'}
    files_content = []
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS)
        for file in sorted(files):
            file_path = os.path.join(root, file)
            if os.path.splitext(file)[1] in SUPPORTED_EXTENSIONS:
                file_content = get_file_content(file_path, repo_path)
                if file_content:
                    files_content.append(file_content)
    return files_content

# Function to get Hugging Face embeddings
def get_huggingface_embeddings(text, model_name="sentence-transformers/all-mpnet-base-v2"):
    model = SentenceTransformer(model_name)
    return model.encode(text)

# Function to get code chunks
def get_code_chunks(file_content):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    return text_splitter.split_text(file_content)

# Function to perform RAG
def perform_rag(query, namespace):
    raw_query_embedding = get_huggingface_embeddings(query)
    top_matches = pinecone_index.query(vector=raw_query_embedding.tolist(), top_k=5, include_metadata=True, namespace=namespace)
    contexts = [item['metadata']['text'] for item in top_matches['matches']]
    augmented_query = "<CONTEXT>\n" + "\n\n-------\n\n".join(contexts[:10]) + "\n-------\n</CONTEXT>\n\n\n\nMY QUESTION:\n" + query
    system_prompt = """You are a Senior Software Engineer, specializing in TypeScript.
    Answer any questions I have about the codebase, based on the code provided. Always consider all of the context provided when forming a response."""
    llm_response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": augmented_query}
        ]
    )
    return llm_response.choices[0].message.content

# Streamlit UI
st.title("Codebase RAG Chatbot")

# Repository URL input
repo_url = st.text_input("Enter GitHub Repository URL:")

if repo_url:
    try:
        clone_url, namespace = repository_identity(repo_url)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    if st.session_state.get("processed_namespace") != namespace:
        # Never mark a repository processed until indexing succeeds.
        st.session_state.pop("processed_namespace", None)
        with st.spinner("Processing repository..."):
            with tempfile.TemporaryDirectory(prefix="codebase-rag-") as repo_path:
                clone_repository(clone_url, repo_path)
                file_content = get_main_files_content(repo_path)

            documents = []
            ids = []
            for file in file_content:
                for i, chunk in enumerate(get_code_chunks(file["content"])):
                    documents.append(Document(
                        page_content=chunk,
                        metadata={"source": file["name"], "chunk_id": i, "text": chunk}
                    ))
                    ids.append(f'{file["name"]}:{i}')

            if not documents:
                st.warning("No supported source files found.")
                st.stop()

            vectorstore = PineconeVectorStore.from_documents(
                documents=documents,
                embedding=HuggingFaceEmbeddings(),
                index_name="codebase-rag",
                namespace=namespace,
                ids=ids
            )

            st.session_state.processed_namespace = namespace
            st.success("Repository processed and embeddings stored!")

    if st.session_state.get("processed_namespace") == namespace:
        st.subheader("Ask questions about the codebase:")
        user_question = st.text_input("Your question:")
        if user_question:
            with st.spinner("Generating response..."):
                response = perform_rag(user_question, namespace)
                st.write(response)

else:
    st.info("Please enter a GitHub repository URL to begin.")
