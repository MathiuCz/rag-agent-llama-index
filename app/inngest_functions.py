import uuid
import inngest
from google import genai
from .inngest_client import inngest_client
from .document_processor import load_and_chunk_pdfs, embed_text
from .qdrant_client import QdrantStorage
from .schemas import RAGChunkAndSrc, RAGUpsertResult, RAGSearchResult, RAGQueryResult

@inngest_client.create_function(
    fn_id="Rag: Ingest PDF",
    trigger=inngest.TriggerEvent(event="rag/ingest_pdf")
)
async def rag_ingest_pdf(ctx: inngest.Context):
    def _load(ctx: inngest.Context)->RAGChunkAndSrc:
        pdf_path = ctx.event.data["pdf_path"]
        source_id = ctx.event.data.get("source_id", pdf_path)
        chunks = load_and_chunk_pdfs(pdf_path)
        return RAGChunkAndSrc(chunks=chunks, source_id=source_id)
    
    def _upsert(chunk_and_src: RAGChunkAndSrc)->RAGUpsertResult:
        chunks = chunk_and_src.chunks
        source_id = chunk_and_src.source_id
        vecs= embed_text(chunks)
        ids = [str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source_id}:{i}")) for i in range(len(chunks))]
        payloads = [{
            "source": source_id,
            "text": chunks[i]
        } for i in range(len(chunks))]

        QdrantStorage().upsert(ids, vecs, payloads)
        return RAGUpsertResult(ingested=len(chunks))

    chunks_and_src = await ctx.step.run("load-and-chunk", lambda: _load(ctx), output_type=RAGChunkAndSrc)
    ingested= await ctx.step.run("embed-and-upsert",lambda: _upsert(chunks_and_src), output_type=RAGUpsertResult)
    return ingested.model_dump()

@inngest_client.create_function(
    fn_id="RAG: Query PDF",
    trigger=inngest.TriggerEvent(event="rag/query_pdf_ai")
)
async def rag_query_pdf_ai(ctx: inngest.Context):
    def _search(question: str, top_k: int = 5) -> RAGSearchResult:
        query_vec = embed_text([question])[0]
        store = QdrantStorage()
        found = store.search(query_vec, top_k)
        return RAGSearchResult(
            contexts=found["contexts"],
            sources=found["sources"]
        )

    def _ask_gemini(question: str, context: str) -> str:
        client = genai.Client()
        prompt = (
            "Responde de manera concreta y basate en el contexto proporcionado, no uses informacion externa.\n\n"
            f"Contexto:\n{context}\n\n"
            f"Pregunta: {question}"
        )
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=prompt
        )
        return response.text

    question = ctx.event.data["question"]
    top_k = int(ctx.event.data.get("top_k", 5))

    found = await ctx.step.run("embed-and-search", lambda: _search(question, top_k), output_type=RAGSearchResult)
    context_block = "\n\n".join(f"- {c}" for c in found.contexts)
    answer = await ctx.step.run("ask-gemini", lambda: _ask_gemini(question, context_block))

    return { 
        "answer": answer,
        "sources": found.sources,
        "num_contexts": len(found.contexts)
    }
