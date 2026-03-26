"""Semantic search API."""

from fastapi import APIRouter
from pydantic import BaseModel

from ai.embeddings import EmbeddingService
from ai.vector_store import VectorStore

router = APIRouter()
embedder = EmbeddingService()
vector_store = VectorStore()


class SearchRequest(BaseModel):
    query: str
    top_k: int = 10


@router.post("/")
async def semantic_search(request: SearchRequest):
    """Search documents using semantic similarity."""
    query_embedding = embedder.encode([request.query])[0]
    results = vector_store.search(query_embedding, top_k=request.top_k)

    return {
        "query": request.query,
        "results": [
            {
                "text": r["text"],
                "document": r.get("document_name", "Unknown"),
                "document_id": r.get("document_id", ""),
                "score": round(r.get("score", 0), 4),
                "chunk_index": r.get("chunk_index", 0),
            }
            for r in results
        ],
        "total": len(results),
    }
