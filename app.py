from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.chains.question_answering import load_qa_chain
from langchain_openai import ChatOpenAI
from PyPDF2 import PdfReader
from uuid import uuid4
import logging

# Load environment variables
load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL")

app = FastAPI()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Session management
sessions = {}

class SessionData(BaseModel):
    vector_store: FAISS = None
    text: str = ""

class Question(BaseModel):
    question: str

@app.on_event("startup")
async def startup_event():
    logger.info("Starting up...")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down...")

@app.post("/upload_pdf/")
async def upload_pdf(pdf: bytes) -> dict:
    """
    Upload a PDF and process it for question answering.

    Args:
        pdf (bytes): The PDF file content as bytes.

    Returns:
        dict: A dictionary containing the session ID and a success message.
    """
    session_id = str(uuid4())
    try:
        pdf_reader = PdfReader(pdf)
        text = "".join([page.extract_text() for page in pdf_reader.pages])

        text_splitter = CharacterTextSplitter(
            separator="\n",
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )

        chunks = text_splitter.split_text(text)

        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

        vector_store = FAISS.from_texts(embeddings, chunks)

        sessions[session_id] = SessionData(vector_store=vector_store, text=text)

        logger.info(f"PDF uploaded successfully for session_id: {session_id}")
        return {"session_id": session_id, "message": "PDF uploaded successfully"}
    except Exception as e:
        logger.error(f"Error uploading PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask_question/{session_id}")
async def ask_question(session_id: str, question: Question) -> dict:
    """
    Answer a question based on the uploaded PDF content.

    Args:
        session_id (str): The session ID for the uploaded PDF.
        question (Question): The question to be answered.

    Returns:
        dict: A dictionary containing the answer to the question.
    """
    session_data = sessions.get(session_id)
    if not session_data or not session_data.vector_store:
        logger.error(f"Session not found or PDF not uploaded for session_id: {session_id}")
        raise HTTPException(status_code=404, detail="Session not found or PDF not uploaded")

    try:
        docs = session_data.vector_store.similarity_search(question.question)
        llm = ChatOpenAI(
            model_name="deepseek-chat",
            temperature=0,
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
            streaming=False
        )

        chain = load_qa_chain(llm, chain_type="stuff")
        response = chain.invoke({"input_documents": docs, "question": question.question})["output_text"]

        logger.info(f"Question answered for session_id: {session_id}")
        return {"answer": response}
    except Exception as e:
        logger.error(f"Error answering question for session_id: {session_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))