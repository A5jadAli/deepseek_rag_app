import streamlit as st
from dotenv import load_dotenv
import os
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.chains.question_answering import load_qa_chain
from langchain_openai import ChatOpenAI
from PyPDF2 import PdfReader

# Load environment variables
load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL")

# streamlit config
st.set_page_config(page_title="DeepSeek RAG")
st.header("Ask anything about your PDF 📚")

pdf = st.file_uploader("Upload your PDF", type="pdf")

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if pdf is not None:
    pdf_reader = PdfReader(pdf)
    text = "".join([page.extract_text() for page in pdf_reader.pages])

    text_splitter = CharacterTextSplitter(
        separator="\n",
        chunk_size = 1000,
        chunk_overlap = 200,
        length_function = len
    )

    chunks = text_splitter.split_text(text)

    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    st.session_state.vector_store = FAISS.from_texts(embeddings, chunks)

    st.success("PDF uploaded successfully")

# question handling
if st.session_state.vector_store is not None:
    question = st.text_input("Ask a question about your PDF")

    if question:
        docs = st.session_state.vector_store.similarity_search(question)
        # initialize llm
        llm = ChatOpenAI(
            model_name = "deepseek-chat",
            temperature=0,
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
            streaming=False
        )

        chain = load_qa_chain(llm, chain_type="stuff")
        response = chain.invoke({"input_documents": docs, "question": question})["output_text"]

        st.write("Answer:")
        st.write(response)