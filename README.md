# 🤖 RAG Agent LlamaIndex

Un sistema completo de Generación Aumentada por Recuperación (RAG) diseñado para extraer conocimiento de documentos PDF y responder preguntas con inteligencia artificial utilizando **Google Gemini** y **LlamaIndex**.

Este proyecto implementa una arquitectura modular profesional que separa el Backend (FastAPI, Inngest) y el Frontend (Streamlit), utilizando **Qdrant** como motor de búsqueda vectorial.

---

## 🛠️ Tecnologías Principales

- **[FastAPI](https://fastapi.tiangolo.com/):** Framework web para construir la API.
- **[Inngest](https://www.inngest.com/):** Orquestador de trabajos en segundo plano y flujos de eventos asíncronos.
- **[Streamlit](https://streamlit.io/):** Interfaz gráfica de usuario interactiva y fácil de usar.
- **[Qdrant](https://qdrant.tech/):** Base de datos vectorial superrápida (desplegada vía Docker).
- **[Google GenAI (Gemini)](https://ai.google.dev/):** Modelos de lenguaje y embeddings para el procesamiento RAG.
- **[uv](https://github.com/astral-sh/uv):** Gestor de paquetes y dependencias ultrarrápido para Python.

---

## 📂 Arquitectura del Proyecto

El proyecto está diseñado siguiendo una Arquitectura Modular (*Modular Monolith*):

```text
rag_agent_llama_index/
├── .env                        # Variables de entorno (API keys)
├── pyproject.toml              # Dependencias de Python gestionadas con uv
├── comandos.txt                # Comandos útiles de referencia
│
├── frontend/
│   └── app.py                  # Interfaz gráfica en Streamlit
│
├── app/                        # Capa del Backend
│   ├── main.py                 # Punto de entrada de FastAPI
│   ├── inngest_client.py       # Inicialización del cliente Inngest
│   ├── inngest_functions.py    # Trabajos asíncronos (Ingesta y Consulta de PDFs)
│   ├── document_processor.py   # Lógica de LlamaIndex para chunking y conexión a Gemini
│   ├── qdrant_client.py        # Adaptador para conexión con la DB Vectorial
│   └── schemas.py              # Modelos de datos (Pydantic)
│
├── uploads/                    # (Generado) PDFs temporales subidos por los usuarios
└── qdrant_storage/             # (Generado) Base de datos vectorial local
```

---

## 🚀 Requisitos Previos

Antes de comenzar, asegúrate de tener instalado:
1. **[Python 3.12+](https://www.python.org/downloads/)**
2. **[Docker](https://www.docker.com/products/docker-desktop/)** (para ejecutar Qdrant)
3. **[uv](https://github.com/astral-sh/uv)** (el instalador rápido de Python)
4. **[Node.js y npm](https://nodejs.org/)** (requerido para instalar el CLI de Inngest)

---

## ⚙️ Instalación

1. **Clona este repositorio y navega a la carpeta:**
   ```bash
   git clone https://github.com/MathiuCz/rag-agent-llama-index.git
   cd rag-agent-llama-index
   ```

2. **Instala las dependencias con `uv`:**
   ```bash
   uv pip install fastapi uvicorn pydantic python-dotenv qdrant-client google-genai inngest llama-index-core llama-index-readers-file streamlit
   ```

3. **Configura tus variables de entorno:**
   Crea un archivo `.env` en la raíz del proyecto y añade tus credenciales (por ejemplo, tu API Key de Google Gemini).
   ```env
   GEMINI_API_KEY=tu_api_key_aqui
   ```

---

## ▶️ Ejecución del Proyecto

Para levantar el sistema de manera correcta, debes ejecutar **cuatro componentes** en terminales separadas. 

**Terminal 1: Levantar Qdrant (Base de Datos)**
```bash
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

**Terminal 2: Levantar el Backend (FastAPI)**
```bash
uv run uvicorn app.main:app --reload
```

**Terminal 3: Levantar el Orquestador (Inngest)**
```bash
npx inngest-cli@latest dev -u http://127.0.0.1:8000/api/inngest --no-discovery
```

**Terminal 4: Levantar el Frontend (Streamlit)**
```bash
uv run streamlit run frontend/app.py
```

> **¡Todo listo!** Ahora puedes navegar a la URL de Streamlit que aparezca en tu consola (usualmente `http://localhost:8501`) para empezar a subir tus PDFs y realizarles preguntas.

---

## 🧠 Flujo de Trabajo (Cómo funciona)

1. **Subir PDF:** A través de la interfaz de Streamlit, subes un PDF.
2. **Ingesta:** Se dispara un evento en Inngest que lee el archivo (LlamaIndex), lo divide en trozos pequeños (*chunks*), genera representaciones vectoriales matemáticas (*embeddings*) a través de Gemini, y guarda todo en Qdrant.
3. **Consulta:** El usuario hace una pregunta. Inngest lanza un trabajo que convierte la pregunta en vector, busca fragmentos similares en Qdrant y le da ese contexto al modelo Gemini-2.5-Flash para que formule una respuesta inteligente y precisa.
