from pathlib import Path
from typing import List, Dict

import chromadb
import google.generativeai as genai
from docx import Document
from pypdf import PdfReader
from tqdm import tqdm

from src.config import (
    DATA_DIR,
    DB_DIR,
    GEMINI_API_KEY,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    COLLECTION_NAME,
    validate_config,
)


def extract_pdf(file_path: Path) -> List[Dict]:
    pages = []

    try:
        reader = PdfReader(str(file_path))

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text()

            if text and text.strip():
                clean_text = " ".join(text.split())
                pages.append({
                    "text": clean_text,
                    "metadata": {
                        "source": file_path.name,
                        "page": page_number
                    }
                })

    except Exception as e:
        print(f"Error reading PDF {file_path.name}: {e}")

    return pages


def extract_txt(file_path: Path) -> List[Dict]:
    try:
        text = file_path.read_text(encoding="utf-8")

        if text.strip():
            return [{
                "text": " ".join(text.split()),
                "metadata": {
                    "source": file_path.name,
                    "page": 1
                }
            }]

    except Exception as e:
        print(f"Error reading TXT {file_path.name}: {e}")

    return []


def extract_docx(file_path: Path) -> List[Dict]:
    try:
        document = Document(str(file_path))
        paragraphs = []

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                paragraphs.append(paragraph.text.strip())

        text = " ".join(paragraphs)

        if text.strip():
            return [{
                "text": text,
                "metadata": {
                    "source": file_path.name,
                    "page": 1
                }
            }]

    except Exception as e:
        print(f"Error reading DOCX {file_path.name}: {e}")

    return []


def load_documents() -> List[Dict]:
    all_pages = []
    supported_extensions = [".pdf", ".txt", ".docx"]

    files = [
        file for file in DATA_DIR.iterdir()
        if file.is_file() and file.suffix.lower() in supported_extensions
    ]

    if not files:
        raise FileNotFoundError("No PDF, TXT, or DOCX files found inside data folder.")

    print(f"Found {len(files)} documents.")

    for file_path in files:
        print(f"Reading: {file_path.name}")

        if file_path.suffix.lower() == ".pdf":
            pages = extract_pdf(file_path)
        elif file_path.suffix.lower() == ".txt":
            pages = extract_txt(file_path)
        elif file_path.suffix.lower() == ".docx":
            pages = extract_docx(file_path)
        else:
            pages = []

        all_pages.extend(pages)

    return all_pages


def chunk_text(text: str) -> List[str]:
    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def create_chunks(pages: List[Dict]) -> List[Dict]:
    all_chunks = []

    for page in pages:
        chunks = chunk_text(page["text"])

        for index, chunk in enumerate(chunks, start=1):
            all_chunks.append({
                "text": chunk,
                "metadata": {
                    "source": page["metadata"]["source"],
                    "page": page["metadata"]["page"],
                    "chunk_number": index
                }
            })

    return all_chunks


def create_embeddings(texts: List[str], batch_size: int = 10) -> List[List[float]]:
    genai.configure(api_key=GEMINI_API_KEY)

    all_embeddings = []

    for i in tqdm(range(0, len(texts), batch_size), desc="Creating embeddings"):
        batch = texts[i:i + batch_size]

        response = genai.embed_content(
            model=EMBEDDING_MODEL,
            content=batch,
            task_type="retrieval_document"
        )

        embeddings = response["embedding"]

        if batch_size == 1 and isinstance(embeddings[0], float):
            embeddings = [embeddings]

        all_embeddings.extend(embeddings)

    return all_embeddings


def save_to_chroma(chunks: List[Dict]) -> None:
    if not chunks:
        raise ValueError("No chunks created. Please check your documents.")

    client = chromadb.PersistentClient(path=str(DB_DIR))

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    texts = [chunk["text"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]
    ids = [f"chunk_{i}" for i in range(len(chunks))]

    embeddings = create_embeddings(texts)

    collection.add(
        ids=ids,
        documents=texts,
        metadatas=metadatas,
        embeddings=embeddings
    )

    print(f"Successfully stored {len(chunks)} chunks in ChromaDB.")


def main():
    validate_config()

    print("Starting document ingestion...")

    pages = load_documents()
    print(f"Extracted {len(pages)} pages/files.")

    chunks = create_chunks(pages)
    print(f"Created {len(chunks)} chunks.")

    save_to_chroma(chunks)

    print("Indexing completed successfully.")


if __name__ == "__main__":
    main()