# Automated Document Q&A System using NLP

An end-to-end document question-answering system built with **Python, OpenAI API, FastAPI, SQLite, and REST**. The project ingests source documents, chunks them, stores embeddings in SQLite, retrieves the most relevant chunks for a question, and generates grounded answers using the OpenAI API.

## Features

- Upload `.txt`, `.md`, and `.pdf` documents
- Chunk and embed source content with OpenAI embeddings
- Store documents, chunks, and conversation history in SQLite
- Retrieve relevant chunks using cosine similarity
- Answer questions with grounded context to reduce hallucinations
- Maintain lightweight session-based conversation history
- FastAPI REST endpoints with JSON responses
- Docker support for easy deployment

## Project Structure

```text
Automated-Document-Q-A-System-using-NLP/
├── app/
│   ├── config.py
│   ├── conversation.py
│   ├── database.py
│   ├── main.py
│   ├── openai_client.py
│   ├── qa_service.py
│   ├── retrieval.py
│   ├── schemas.py
│   └── text_utils.py
├── data/uploads/
├── scripts/seed_sample_data.py
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## How It Works

1. A document is uploaded through the `/documents/upload` API.
2. The text is extracted and split into overlapping chunks.
3. Each chunk is embedded using the OpenAI embedding model.
4. Chunks and metadata are stored in SQLite.
5. When a user asks a question, the system embeds the question.
6. The most relevant chunks are retrieved with cosine similarity.
7. The chat model answers using only the retrieved context.
8. Conversation history is stored per `session_id`.

## Tech Stack

- **Backend:** FastAPI
- **LLM + Embeddings:** OpenAI API
- **Database:** SQLite
- **Document Parsing:** PyPDF
- **Deployment:** Docker / Render / Railway / local VPS

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/sravani150602/Automated-Document-Q-A-System-using-NLP.git
cd Automated-Document-Q-A-System-using-NLP
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add environment variables

```bash
cp .env.example .env
```

Then update `.env` with your OpenAI API key.

### 5. Run the API

```bash
uvicorn app.main:app --reload
```

The API will start at:

```text
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### Health Check

```http
GET /health
```

### Upload Document

```http
POST /documents/upload
```

Upload a file as `multipart/form-data`.

### List Documents

```http
GET /documents
```

### Ask a Question

```http
POST /chat/query
Content-Type: application/json
```

Sample request:

```json
{
  "question": "What backend framework does this system use?",
  "session_id": "demo-session-1",
  "top_k": 5
}
```

Sample response:

```json
{
  "answer": "The system uses FastAPI as the backend framework, based on the uploaded source document.",
  "session_id": "demo-session-1",
  "sources": [
    {
      "document_id": 1,
      "filename": "sample_document.txt",
      "chunk_id": 1,
      "score": 0.9123,
      "content": "This is a sample project document..."
    }
  ]
}
```

## Run with Docker

```bash
docker build -t document-qa-system .
docker run -p 8000:8000 --env-file .env document-qa-system
```

## Deployment Options

### Render

- Create a new Web Service
- Connect the GitHub repository
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port 10000`
- Add the `OPENAI_API_KEY` environment variable

### Railway

- Create a new project from GitHub
- Add environment variables from `.env.example`
- Deploy directly using the included `Dockerfile`

## Notes on Grounding and Hallucination Control

- The answer prompt explicitly asks the model to use only retrieved context.
- The API returns the source chunks used for the answer.
- If the retrieved context is insufficient, the model is instructed to say so instead of guessing.
- Keeping chunk text visible in the API response makes answers easier to verify.

## Future Improvements

- Add support for DOCX files
- Replace manual cosine search with a vector database
- Add authentication and user-level document isolation
- Build a React frontend for upload and chat
- Add test coverage and CI/CD

## Resume-Ready Description

**Automated Document Q&A System using NLP | Python, OpenAI API, FastAPI, SQLite, REST**

- Built a document Q&A system using Python and the OpenAI API, applying prompt engineering techniques to structure inputs and reduce hallucination risk by grounding model responses in retrieved source content.
- Designed a FastAPI REST backend with a SQLite retrieval layer to chunk and query source documents, managing conversation context within the model’s token window and returning structured JSON responses via API.

---
Built by **Sravani Elavarthi**.
