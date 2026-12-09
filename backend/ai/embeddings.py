"""
Embedding service — sentence-transformers for document and query encoding.

Uses all-MiniLM-L6-v2 (22MB model) — lightweight, fast, and Lambda-compatible.
"""

import os
import numpy as np

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
_model = None


def _get_model():
    """Lazy-load the embedding model."""
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer(EMBEDDING_MODEL)
        except ImportError:
            _model = "fallback"
    return _model


class EmbeddingService:
    """Generate embeddings using sentence-transformers."""

    def encode(self, texts: list) -> list:
        """
        Encode a list of texts into embeddings.

        Returns list of numpy arrays (384-dimensional for MiniLM).
        """
        model = _get_model()

        if model == "fallback":
            # Fallback: simple TF-based embedding for development without sentence-transformers
            return [self._simple_embed(text) for text in texts]

        embeddings = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        return [emb.astype(np.float32) for emb in embeddings]

    @staticmethod
    def _simple_embed(text: str, dim: int = 384) -> np.ndarray:
        """
        Simple hash-based embedding fallback.
        NOT for production — just allows the app to run without sentence-transformers installed.
        """
        embedding = np.zeros(dim, dtype=np.float32)
        words = text.lower().split()
        for i, word in enumerate(words):
            idx = hash(word) % dim
            embedding[idx] += 1.0 / (1 + i * 0.1)
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
        return embedding
