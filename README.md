# BookExpert Document Q&A Bot using RAG

## 1. Project Description

BookExpert Document Q&A Bot is a Retrieval-Augmented Generation based application that answers user questions from a custom document collection. The system reads documents, chunks the extracted text, creates embeddings, stores them in ChromaDB, retrieves relevant chunks for a user question, and generates grounded answers using Gemini with source citations.

This project is built for the AI Engineering Internship assignment and demonstrates a complete beginner-friendly RAG pipeline.

---

## 2. Tech Stack

* Python 3.11 or higher
* Google Gemini API
* ChromaDB
* pypdf
* python-docx
* python-dotenv
* tqdm
* Streamlit

Exact dependency versions are available in `requirements.txt`.

---

## 3. Project Architecture

The project follows a Retrieval-Augmented Generation pipeline:

```text
Documents in data/
        ↓
Document ingestion
        ↓
Text extraction from PDF, TXT, and DOCX
        ↓
Text chunking with overlap
        ↓
Embedding generation using Gemini embedding model
        ↓
Vector storage in ChromaDB
        ↓
User asks a question
        ↓
Question embedding is created
        ↓
Top-k relevant chunks are retrieved
        ↓
Retrieved chunks are sent to Gemini
        ↓
Grounded answer is generated with citations
```

---

## 4. Folder Structure

```text
document-qa-bot/
│
├── data/
│   ├── ai_basics.pdf
│   ├── cloud_computing.txt
│   ├── data_science.txt
│   ├── machine_learning.txt
│   └── software_engineering.pdf
│
├── db/
│   └── ChromaDB persistent vector database files
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── ingest.py
│   ├── query.py
│   └── main.py
│
├── app.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 5. Component Explanation

### `src/config.py`

Stores project configuration such as document folder path, database folder path, Gemini API key, embedding model, generation model, chunk size, chunk overlap, top-k retrieval count, and ChromaDB collection name.

### `src/ingest.py`

Handles the indexing pipeline. It loads documents from the `data/` folder, extracts text from PDF/TXT/DOCX files, splits text into chunks, creates embeddings, and stores them in ChromaDB.

### `src/query.py`

Handles the querying pipeline. It takes the user question, creates a query embedding, retrieves the most relevant chunks from ChromaDB, builds a grounded prompt, and generates an answer using Gemini.

### `src/main.py`

Runs the command-line interface for asking questions.

### `app.py`

Runs the Streamlit web interface for asking questions and viewing answers with source chunks.

---

## 6. Chunking Strategy

I used fixed-size character chunking with overlap.

* Chunk size: 1000 characters
* Chunk overlap: 200 characters

The reason for using overlap is to avoid losing important context at chunk boundaries. If an important sentence is split between two chunks, overlap helps preserve meaning and improves retrieval quality.

---

## 7. Embedding Model and Vector Database

### Embedding Model

The project uses Gemini embedding model:

```text
models/gemini-embedding-001
```

This model converts document chunks and user questions into vector embeddings for semantic search.

### Vector Database

The project uses ChromaDB as the vector database.

Reasons for choosing ChromaDB:

* Easy to use for beginner RAG projects
* Stores vectors locally
* Supports persistent storage
* Works well with small document collections
* Does not require a separate database server

---

## 8. LLM for Answer Generation

The project uses Gemini for answer generation:

```text
gemini-2.5-flash
```

The prompt instructs the model to answer only from the retrieved document context. If the answer is not present in the retrieved chunks, the bot should say that the answer cannot be found in the provided documents.

---

## 9. Setup Instructions

### Step 1: Clone the repository

```bash
git clone <your-github-repository-url>
cd document-qa-bot
```

### Step 2: Create virtual environment

```bash
python -m venv venv
```

### Step 3: Activate virtual environment

For Windows:

```bash
venv\Scripts\activate
```

For macOS/Linux:

```bash
source venv/bin/activate
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Add environment variable

Create a `.env` file in the root folder:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Do not commit the `.env` file to GitHub.

### Step 6: Add documents

Place 4 to 5 documents inside the `data/` folder. At least one document should be a PDF.

Example:

```text
data/
├── ai_basics.pdf
├── cloud_computing.txt
├── data_science.txt
├── machine_learning.txt
└── software_engineering.pdf
```

### Step 7: Run indexing

```bash
python -m src.ingest
```

This command loads documents, extracts text, creates chunks, generates embeddings, and stores them in ChromaDB.

### Step 8: Run command-line Q&A bot

```bash
python -m src.main
```

### Step 9: Run Streamlit UI

```bash
streamlit run app.py
```

or

```bash
python -m streamlit run app.py
```

---

## 10. Example Queries

1. What is artificial intelligence?
2. What is cloud computing?
3. Explain machine learning in simple words.
4. What is data science?
5. What is software engineering?
6. Who won the cricket world cup in 1983?

The last question is intentionally not related to the document collection. The expected behavior is that the bot should say it cannot find the answer in the provided documents.

---

## 11. Known Limitations

* The bot depends on the quality of extracted text from PDFs.
* Scanned image-based PDFs may not work because OCR is not implemented.
* The current chunking strategy is simple fixed-size chunking, not advanced semantic chunking.
* The system works best when documents are meaningful and contain enough text.
* The answer quality depends on the retrieved chunks and Gemini model response.
* The current version is designed for a small document collection.

---

## 12. How to Use

First run the indexing command:

```bash
python -m src.ingest
```

Then run either the CLI bot:

```bash
python -m src.main
```

or the Streamlit UI:

```bash
streamlit run app.py
```

Ask a question, and the bot will return a grounded answer along with the source filename, page number, and chunk used.

---

## 13. Assignment Requirements Covered

* Ingests 4 to 5 documents
* Supports PDF and TXT documents
* Supports DOCX documents
* Extracts clean text
* Splits documents into chunks
* Uses chunk overlap
* Stores metadata such as source filename and page number
* Creates embeddings
* Stores vectors in ChromaDB
* Persists vector database to disk
* Separates indexing and querying steps
* Retrieves top-k relevant chunks
* Generates grounded answers using Gemini
* Shows source citations and source chunks
* Provides command-line interface
* Provides optional Streamlit web UI

---

## 14. Author

Name: Chandra Sekhar

Project: BookExpert Document Q&A Bot using RAG
