import streamlit as st
from src.query import generate_answer


st.set_page_config(
    page_title="BookExpert Document Q&A Bot",
    page_icon="📚",
    layout="wide"
)

st.markdown(
    """
    <style>
    .main-title {
        font-size: 40px;
        font-weight: 800;
        color: #1f4e79;
        text-align: center;
        margin-bottom: 10px;
    }

    .subtitle {
        font-size: 18px;
        text-align: center;
        color: #555;
        margin-bottom: 30px;
    }

    .answer-box {
        background-color: #f5f7fa;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #1f4e79;
        font-size: 16px;
        line-height: 1.6;
    }

    .source-box {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #ddd;
        margin-bottom: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


st.markdown('<div class="main-title">📚 BookExpert Document Q&A Bot</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Ask questions from your uploaded documents using RAG with source citations</div>',
    unsafe_allow_html=True
)

with st.sidebar:
    st.header("About Project")
    st.write(
        """
        This project uses Retrieval-Augmented Generation.

        Workflow:
        1. Documents are indexed
        2. Text is chunked
        3. Embeddings are stored in ChromaDB
        4. User question retrieves relevant chunks
        5. Gemini generates a grounded answer
        """
    )

    st.header("Sample Questions")
    st.write("• What is artificial intelligence?")
    st.write("• What is cloud computing?")
    st.write("• Explain machine learning.")
    st.write("• What is data science?")
    st.write("• What is software engineering?")


question = st.text_input(
    "Enter your question:",
    placeholder="Example: What is artificial intelligence?"
)

ask_button = st.button("Ask BookExpert")

if ask_button:
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Searching documents and generating answer..."):
            try:
                result = generate_answer(question)

                st.subheader("Answer")
                st.markdown(
                    f'<div class="answer-box">{result["answer"]}</div>',
                    unsafe_allow_html=True
                )

                st.subheader("Source Chunks Used")

                for index, source in enumerate(result["sources"], start=1):
                    with st.expander(f"Source {index}: {source['source']} - Page {source['page']}"):
                        st.markdown(
                            f"""
                            <div class="source-box">
                            <b>File:</b> {source['source']}<br>
                            <b>Page:</b> {source['page']}<br>
                            <b>Chunk:</b> {source['chunk_number']}<br><br>
                            <b>Text Preview:</b><br>
                            {source['text']}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

            except Exception as e:
                st.error("Something went wrong.")
                st.code(str(e))