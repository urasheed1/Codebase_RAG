
# CodeBaseRAG: Codebase Retrieval-Augmented Generator Chatbot

**CodeBaseRAG** is an interactive chatbot application designed to provide in-depth insights into GitHub codebases. Built using modern technologies like Streamlit, LangChain, Pinecone, and OpenAI, the tool allows developers to query and understand large code repositories efficiently.

---

## **Features**

- Clone and process GitHub repositories in real-time.
- Automatically splits code into manageable chunks for efficient embedding and querying.
- Stores and retrieves embeddings using Pinecone for fast and scalable search.
- Leverages LangChain and Sentence Transformers for creating context-rich responses.
- Powered by OpenAI's GPT models for natural language understanding and response generation.

---

## **Installation**

### Prerequisites
1. Python 3.8 or later
2. Pip (Python package installer)
3. API keys for:
   - **Pinecone**: To store and query embeddings.
   - **OpenAI**: To generate responses from the LLM.

### Steps
1. Clone the repository:
   ```bash
   git clone https://github.com/urasheed1/Codebase_RAG.git
   cd Codebase_RAG
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables in a `.streamlit/secrets.toml` file:
   ```toml
   [secrets]
   PINECONE_API_KEY = "your_pinecone_api_key"
   GROQ_API_KEY = "your_openai_api_key"
   ```

4. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

---

## **Usage**

### Step 1: Input Repository URL
Enter the URL of the GitHub repository you wish to query in the app's input field.

### Step 2: Process Repository
The app will:
- Clone the repository.
- Extract the content of supported files (e.g., `.py`, `.js`, `.java`).
- Generate embeddings for code chunks using Hugging Face models.
- Store embeddings in Pinecone for quick retrieval.

### Step 3: Ask Questions
Once processing is complete, ask natural language questions about the codebase (e.g., "How does the authentication system work?"). The chatbot will provide responses based on the code context.

---

## **Supported File Types**
The application processes files with the following extensions:
- `.py`, `.js`, `.tsx`, `.jsx`, `.java`, `.cpp`, `.ts`, `.go`, `.rs`, `.vue`, `.swift`, `.c`, `.h`

Directories like `node_modules`, `venv`, `.git`, and other temporary folders are ignored during processing.

---

## **Technologies Used**

- **Streamlit**: For the interactive UI.
- **LangChain**: To create robust language models for document analysis.
- **Pinecone**: For vector storage and fast similarity searches.
- **Hugging Face Sentence Transformers**: To generate embeddings for code chunks.
- **OpenAI**: For context-aware chatbot responses.
- **GitPython**: To clone repositories and extract file contents.

---

## **Requirements**

Dependencies are listed in the `requirements.txt` file:

```plaintext
streamlit
pygithub
gitpython
sentence-transformers
langchain
langchain-community
openai
pinecone-client
langchain-pinecone
```

---

## **Future Enhancements**
- Add support for more file types and languages.
- Integrate advanced prompt engineering for specific use cases.
- Provide detailed visualization of the code structure and relationships.

---

## **Contributions**

Contributions are welcome! Please fork the repository and create a pull request with detailed descriptions of your changes.

---

## **License**

This project is licensed under the [MIT License](LICENSE).

---

## **Acknowledgments**

Special thanks to the developers and open-source communities behind Streamlit, LangChain, Pinecone, and Hugging Face for enabling this project.
