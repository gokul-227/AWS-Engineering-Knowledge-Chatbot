"""Chat API — RAG-based Q&A endpoint."""

import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from services.s3_service import S3Service
from ai.embeddings import EmbeddingService
from ai.vector_store import VectorStore
from ai.rag_engine import RAGEngine
from utils.auth import get_current_user
from utils.logger import logger

router = APIRouter()
s3 = S3Service()
embedder = EmbeddingService()
vector_store = VectorStore()
rag = RAGEngine()


class ChatRequest(BaseModel):
    question: str
    top_k: int = 5


class ChatResponse(BaseModel):
    chat_id: str
    question: str
    answer: str
    sources: list
    confidence: float
    created_at: str


@router.post("/ask", response_model=ChatResponse)
async def ask_question(request: ChatRequest, user: dict = Depends(get_current_user)):
    """Answer a question using RAG over indexed documents."""
    logger.log("INFO", f"User {user.get('email')} asking: {request.question[:50]}...")
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty.")

        # Encode query
        query_embedding = embedder.encode([request.question])[0]

        # Retrieve relevant chunks
        results = vector_store.search(query_embedding, top_k=request.top_k)

        if not results:
            return ChatResponse(
                chat_id=str(uuid.uuid4())[:8],
                question=request.question,
                answer="I couldn't find relevant information in the indexed documents. Please upload more documentation.",
                sources=[],
                confidence=0.0,
                created_at=datetime.utcnow().isoformat(),
            )

        # Generate answer
        answer, confidence, sources = rag.generate_answer(request.question, results)

        chat_id = str(uuid.uuid4())[:8]
        record = {
            "chat_id": chat_id,
            "question": request.question,
            "answer": answer,
            "sources": sources,
            "confidence": confidence,
            "created_at": datetime.utcnow().isoformat(),
        }
        s3.save_metadata("chats", chat_id, record)
        logger.log("INFO", f"Chat response generated for chat {chat_id}")

        return ChatResponse(**record)
    except Exception as e:
        logger.log("ERROR", f"Chat processing failed for question: {request.question[:50]}", {"error": str(e)})
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def chat_history(limit: int = 20, user: dict = Depends(get_current_user)):
    records = s3.list_metadata("chats")
    records.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return {"chats": records[:limit], "total": len(records)}
