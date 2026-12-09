"""Document management API routes."""

import uuid
from datetime import datetime

from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from pydantic import BaseModel

from services.s3_service import S3Service
from services.document_processor import DocumentProcessor
from ai.embeddings import EmbeddingService
from ai.vector_store import VectorStore
from utils.auth import get_current_user
from utils.logger import logger

router = APIRouter()
s3 = S3Service()
processor = DocumentProcessor()
embedder = EmbeddingService()
vector_store = VectorStore()


class DocumentResponse(BaseModel):
    document_id: str
    name: str
    file_type: str
    size_bytes: int
    chunk_count: int
    created_at: str
    status: str


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...), user: dict = Depends(get_current_user)):
    """Upload and index a document (PDF, Markdown, TXT)."""
    logger.log("INFO", f"User {user.get('email')} uploading document: {file.filename}")
    try:
        ext = file.filename.rsplit(".", 1)[-1].lower() if file.filename else ""
        if ext not in ("pdf", "md", "txt", "markdown"):
            raise HTTPException(status_code=400, detail="Unsupported file type. Upload PDF, Markdown, or TXT.")

        document_id = str(uuid.uuid4())[:8]
        contents = await file.read()
        size_bytes = len(contents)

        if size_bytes == 0:
            raise HTTPException(status_code=400, detail="File is empty.")
        if size_bytes > 20 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File exceeds 20MB limit.")

        # Parse document into text
        text = processor.extract_text(contents, ext)
        if not text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from file.")

        # Chunk the document
        chunks = processor.chunk_text(text, document_id, file.filename)

        # Generate embeddings and index
        embeddings = embedder.encode([c["text"] for c in chunks])
        vector_store.add(chunks, embeddings)

        # Store file and metadata
        s3_key = f"documents/{document_id}/{file.filename}"
        s3.upload_file(contents, s3_key, ext)

        metadata = {
            "document_id": document_id,
            "name": file.filename,
            "file_type": ext,
            "size_bytes": size_bytes,
            "chunk_count": len(chunks),
            "s3_key": s3_key,
            "created_at": datetime.utcnow().isoformat(),
            "status": "indexed",
        }
        s3.save_metadata("documents", document_id, metadata)
        logger.log("INFO", f"Document {document_id} indexed successfully")

        return DocumentResponse(**metadata)
    except Exception as e:
        logger.log("ERROR", f"Failed to upload document {file.filename}", {"error": str(e)})
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def list_documents(user: dict = Depends(get_current_user)):
    docs = s3.list_metadata("documents")
    return {"documents": docs, "total": len(docs)}


@router.get("/{document_id}")
async def get_document(document_id: str, user: dict = Depends(get_current_user)):
    metadata = s3.get_metadata("documents", document_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Document not found.")
    return metadata


@router.delete("/{document_id}")
async def delete_document(document_id: str, user: dict = Depends(get_current_user)):
    metadata = s3.get_metadata("documents", document_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Document not found.")
    s3.delete_file(metadata["s3_key"])
    s3.delete_metadata("documents", document_id)
    vector_store.remove(document_id)
    return {"message": f"Document {document_id} deleted."}
