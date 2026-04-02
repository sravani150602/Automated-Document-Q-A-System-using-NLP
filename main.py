from pathlib import Path
import shutil

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import init_db
from .qa_service import answer_question
from .retrieval import list_documents, save_document
from .schemas import DocumentResponse, HealthResponse, QueryRequest, QueryResponse, SourceChunk
from .text_utils import chunk_text, read_file_content

settings = get_settings()
app = FastAPI(title=settings.app_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    init_db()


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/documents/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...)) -> DocumentResponse:
    file_path = Path(settings.upload_dir) / file.filename
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        content = read_file_content(str(file_path), file.content_type)
        chunks = chunk_text(content, settings.chunk_size, settings.chunk_overlap)
        if not chunks:
            raise HTTPException(status_code=400, detail="The uploaded document has no readable text.")
        document_id = save_document(file.filename, file.content_type, content, chunks)
    except Exception as exc:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    docs = [doc for doc in list_documents() if doc["id"] == document_id]
    if not docs:
        raise HTTPException(status_code=500, detail="Document saved but could not be retrieved.")
    return DocumentResponse(**docs[0])


@app.get("/documents", response_model=list[DocumentResponse])
def get_documents() -> list[DocumentResponse]:
    return [DocumentResponse(**doc) for doc in list_documents()]


@app.post("/chat/query", response_model=QueryResponse)
def query_documents(payload: QueryRequest) -> QueryResponse:
    if not list_documents():
        raise HTTPException(status_code=400, detail="Upload at least one document before asking questions.")
    result = answer_question(payload.question, payload.session_id, payload.top_k)
    return QueryResponse(
        answer=result["answer"],
        session_id=payload.session_id,
        sources=[SourceChunk(**item) for item in result["sources"]],
    )
