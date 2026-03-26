"""
EngineerGPT — FastAPI Backend Entry Point
AI documentation assistant with RAG architecture.
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from mangum import Mangum

load_dotenv()

from api.documents import router as documents_router
from api.chat import router as chat_router
from api.search import router as search_router
from api.health import router as health_router

app = FastAPI(
    title="EngineerGPT",
    description="AI documentation assistant with RAG-powered Q&A",
    version="1.0.0",
)

cors_origins = [
    os.getenv("CORS_ORIGINS", "*"),
    "http://localhost:5173",
    "http://localhost:8000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api", tags=["Health"])
app.include_router(documents_router, prefix="/api/documents", tags=["Documents"])
app.include_router(chat_router, prefix="/api/chat", tags=["Chat"])
app.include_router(search_router, prefix="/api/search", tags=["Search"])

handler = Mangum(app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=os.getenv("API_HOST", "0.0.0.0"), port=int(os.getenv("API_PORT", "8000")), reload=True)
