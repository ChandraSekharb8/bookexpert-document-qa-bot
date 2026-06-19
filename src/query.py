import google.generativeai as genai
import chromadb

from src.config import (
    DB_DIR,
    GEMINI_API_KEY,
    EMBEDDING_MODEL,
    GENERATION_MODEL,
    COLLECTION_NAME,
    TOP_K,
    validate_config,
)


def create_query_embedding(question: str):
    """
    Convert user question into embedding vector.
    """
    genai.configure(api_key=GEMINI_API_KEY)

    response = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=question,
        task_type="retrieval_query"
    )

    return response["embedding"]


def retrieve_chunks(question: str, top_k: int = TOP_K):
    """
    Search ChromaDB and retrieve most relevant chunks.
    """
    query_embedding = create_query_embedding(question)

    client = chromadb.PersistentClient(path=str(DB_DIR))

    collection = client.get_collection(name=COLLECTION_NAME)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    retrieved_chunks = []

    for doc, meta in zip(documents, metadatas):
        retrieved_chunks.append({
            "text": doc,
            "source": meta.get("source"),
            "page": meta.get("page"),
            "chunk_number": meta.get("chunk_number")
        })

    return retrieved_chunks


def build_prompt(question: str, chunks: list):
    """
    Build grounded prompt using retrieved chunks.
    """
    context_text = ""

    for i, chunk in enumerate(chunks, start=1):
        context_text += f"""
[Chunk {i}]
Source: {chunk['source']}
Page: {chunk['page']}
Text: {chunk['text']}
"""

    prompt = f"""
You are a professional Document Q&A assistant.

Answer the user's question using ONLY the provided document context.

Rules:
1. Do not use outside knowledge.
2. If the answer is not found in the context, say:
   "I cannot find the answer in the provided documents."
3. Include source citations using filename and page number.
4. Keep the answer clear and simple.

DOCUMENT CONTEXT:
{context_text}

USER QUESTION:
{question}

FINAL ANSWER:
"""

    return prompt


def generate_answer(question: str):
    """
    Retrieve chunks and generate answer using Gemini.
    """
    validate_config()

    chunks = retrieve_chunks(question)

    prompt = build_prompt(question, chunks)

    genai.configure(api_key=GEMINI_API_KEY)

    model = genai.GenerativeModel(GENERATION_MODEL)

    response = model.generate_content(prompt)

    return {
        "answer": response.text,
        "sources": chunks
    }


def print_result(result):
    """
    Print answer and source chunks.
    """
    print("\nANSWER:")
    print(result["answer"])

    print("\nSOURCE CHUNKS USED:")
    for i, source in enumerate(result["sources"], start=1):
        print(f"\nSource {i}:")
        print(f"File: {source['source']}")
        print(f"Page: {source['page']}")
        print(f"Chunk: {source['chunk_number']}")
        print(f"Text Preview: {source['text'][:300]}...")


def main():
    print("BookExpert Document Q&A Bot")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("Ask your question: ")

        if question.lower() in ["exit", "quit", "q"]:
            print("Goodbye!")
            break

        result = generate_answer(question)
        print_result(result)


if __name__ == "__main__":
    main()