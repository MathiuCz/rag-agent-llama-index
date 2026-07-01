from fastapi import FastAPI
from inngest.fast_api import serve
from dotenv import load_dotenv

from .inngest_client import inngest_client
from .inngest_functions import rag_ingest_pdf, rag_query_pdf_ai

load_dotenv() # carga variables de entorno

app = FastAPI()

@app.get("/")
def read_root():
    return {
        "message": "Welcome to the RAG Agent API!",
        "documentation": "/docs",
        "inngest_dashboard": "http://localhost:8288"
    }

@app.get("/notes")
def get_notes():
    return {"notes": []}

serve(app, inngest_client, [rag_ingest_pdf, rag_query_pdf_ai])