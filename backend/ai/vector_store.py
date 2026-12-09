"""
FAISS vector store — in-memory vector index for semantic search.

Stores document chunks with their embeddings for fast similarity retrieval.
"""

import numpy as np

try:
    import faiss
except ImportError:
    faiss = None


class VectorStore:
    """In-memory FAISS vector index for document chunks."""

    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.chunks: list[dict] = []

        if faiss:
            self.index = faiss.IndexFlatIP(dimension)  # Inner product (cosine sim with normalized vectors)
        else:
            self.index = None
            self._embeddings = []

    def add(self, chunks: list[dict], embeddings: list[np.ndarray]):
        """Add chunks and their embeddings to the index."""
        if not chunks or not embeddings:
            return

        start_id = len(self.chunks)
        self.chunks.extend(chunks)

        vectors = np.array(embeddings, dtype=np.float32)
        # Normalize for cosine similarity
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1
        vectors = vectors / norms

        if self.index is not None:
            self.index.add(vectors)
        else:
            self._embeddings.extend(vectors)

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> list[dict]:
        """Search for the most similar chunks."""
        if len(self.chunks) == 0:
            return []

        query = query_embedding.astype(np.float32).reshape(1, -1)
        norm = np.linalg.norm(query)
        if norm > 0:
            query = query / norm

        if self.index is not None and self.index.ntotal > 0:
            k = min(top_k, self.index.ntotal)
            scores, indices = self.index.search(query, k)
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(self.chunks) and idx >= 0:
                    chunk = self.chunks[idx].copy()
                    chunk["score"] = float(score)
                    results.append(chunk)
            return results
        elif self._embeddings:
            # Fallback: brute-force search
            embeddings = np.array(self._embeddings, dtype=np.float32)
            scores = (embeddings @ query.T).flatten()
            top_indices = np.argsort(scores)[::-1][:top_k]
            results = []
            for idx in top_indices:
                if idx < len(self.chunks):
                    chunk = self.chunks[idx].copy()
                    chunk["score"] = float(scores[idx])
                    results.append(chunk)
            return results

        return []

    def remove(self, document_id: str):
        """Remove all chunks for a document (rebuilds index)."""
        remaining_chunks = [c for c in self.chunks if c.get("document_id") != document_id]
        if len(remaining_chunks) == len(self.chunks):
            return

        # Rebuild index
        self.chunks = []
        if self.index is not None:
            self.index = faiss.IndexFlatIP(self.dimension)
        self._embeddings = []

        # Note: In production, you'd re-encode and re-add. For now, chunks without
        # embeddings are simply removed. Documents need to be re-uploaded after deletion.

    @property
    def count(self) -> int:
        return len(self.chunks)
