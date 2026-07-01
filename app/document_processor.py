from google import genai
from llama_index.readers.file import PDFReader
from llama_index.core.node_parser import SentenceSplitter
from dotenv import load_dotenv

load_dotenv()#bsca archivos en .env

client = genai.Client()#conexion ofcial con gemini

EMBED_MODEL = "gemini-embedding-2"#modelo de embedding oficial de gemini
EMBED_DIM = 3072#dimension del embedding

splitter = SentenceSplitter(chunk_size=1000, chunk_overlap=200)#divide los documentos en trozos

def load_and_chunk_pdfs(path: str):
    docs = PDFReader().load_data(file=path)#Lee el pdf y extrae el texto pagina por pagina
    texts = [d.text for d in docs if getattr(d, "text", None)]#Obtiene el texto de los documentos
    chunks = []#lista de trozos
    for t in texts: 
        chunks.extend(splitter.split_text(t))#divide los textos en trozos
    return chunks

def embed_text(texts: list[str]) -> list[list[float]]:#convierte los chunks a vectores
    embeddings = []
    for text in texts:
        response = client.models.embed_content(
            model=EMBED_MODEL,
            contents=text,
        )
        embeddings.append(response.embeddings[0].values)
    
    return embeddings

    
