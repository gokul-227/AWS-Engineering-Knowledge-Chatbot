"""
RAG Engine — Retrieval-Augmented Generation using extractive summarization.

Instead of calling an LLM, this engine uses an extractive approach:
1. Retrieve relevant chunks via vector similarity
2. Score sentences for relevance to the question
3. Compose an answer from the most relevant sentences
4. Provide citations back to source documents
"""

import re


class RAGEngine:
    """Extract answers from retrieved document chunks."""

    def generate_answer(self, question: str, retrieved_chunks: list) -> tuple[str, float, list]:
        """
        Generate an answer from retrieved chunks using extractive methods.

        Returns: (answer, confidence, sources)
        """
        if not retrieved_chunks:
            return "No relevant information found.", 0.0, []

        # Score and rank sentences across all chunks
        question_words = set(question.lower().split())
        scored_sentences = []

        for chunk in retrieved_chunks:
            text = chunk.get("text", "")
            sentences = self._split_sentences(text)
            chunk_score = chunk.get("score", 0)

            for sentence in sentences:
                if len(sentence.split()) < 5:
                    continue

                # Score by word overlap with question
                sentence_words = set(sentence.lower().split())
                overlap = len(question_words & sentence_words)
                length_penalty = min(len(sentence.split()) / 50, 1.0)
                score = (overlap * 0.4 + chunk_score * 0.6) * length_penalty

                scored_sentences.append({
                    "sentence": sentence,
                    "score": score,
                    "document": chunk.get("document_name", "Unknown"),
                    "document_id": chunk.get("document_id", ""),
                    "chunk_index": chunk.get("chunk_index", 0),
                })

        # Sort by relevance score
        scored_sentences.sort(key=lambda x: x["score"], reverse=True)

        # Take top sentences for the answer
        top_sentences = scored_sentences[:5]
        if not top_sentences:
            return "I found some related content but couldn't extract a specific answer.", 0.2, []

        # Compose answer
        answer_parts = [s["sentence"] for s in top_sentences]
        answer = " ".join(answer_parts)

        # Calculate confidence
        avg_score = sum(s["score"] for s in top_sentences) / len(top_sentences)
        confidence = min(round(avg_score, 2), 1.0)

        # Deduplicate sources
        seen = set()
        sources = []
        for s in top_sentences:
            key = (s["document_id"], s["chunk_index"])
            if key not in seen:
                seen.add(key)
                sources.append({
                    "document": s["document"],
                    "document_id": s["document_id"],
                    "chunk_index": s["chunk_index"],
                    "relevance": round(s["score"], 4),
                })

        return answer, confidence, sources

    @staticmethod
    def _split_sentences(text: str) -> list[str]:
        """Split text into sentences."""
        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s.strip() for s in sentences if s.strip()]
