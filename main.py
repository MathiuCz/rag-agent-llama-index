import logging
from fastapi import FastAPI
import inngest
from inngest.fast_api import serve
from dotenv import load_dotenv
import uuid
import os
import datetime
from inngest.experimental import ai

load_dotenv() # carga variables de entorno

inngest_client = inngest.Inngest(
    app_id="rag_app",
    logger=logging.getLogger("uvicorn"),
    is_production=False,
    serializer=inngest.PydanticSerializer()
)

@inngest_client.create_function(
    fn_id="Rag: Ingest PDF",
    trigger=inngest.TriggerEvent(event="rag/ingest_pdf")
)
async def rag_ingest_pdf(ctx: inngest.Context):
    # TODO: Implement PDF ingestion logic here
    return {"message": "Ingested PDF"}
    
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

serve(app, inngest_client, [rag_ingest_pdf])