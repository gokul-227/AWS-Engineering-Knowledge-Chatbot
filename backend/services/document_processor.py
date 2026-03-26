"""Document processor — extraction, parsing, and chunking."""

import os
import re
import io
from PyPDF2 import PdfReader


CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))


class DocumentProcessor:
    """Extracts text from documents and splits into chunks."""

    def extract_text(self, content: bytes, file_type: str) -> str:
        """Extract text from a document file."""
        if file_type == "pdf":
            return self._extract_pdf(content)
        elif file_type in ("md", "markdown", "txt"):
            return content.decode("utf-8", errors="ignore")
        return ""

    def _extract_pdf(self, content: bytes) -> str:
        """Extract text from a PDF file."""
        try:
            reader = PdfReader(io.BytesIO(content))
            text_parts = []
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            return "\n\n".join(text_parts)
        except Exception as e:
            return f"[PDF extraction error: {str(e)}]"

    def chunk_text(self, text: str, document_id: str, document_name: str) -> list:
        """Split text into overlapping chunks for embedding."""
        # Clean text
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r" {2,}", " ", text)

        chunks = []
        words = text.split()

        if len(words) <= CHUNK_SIZE:
            chunks.append({
                "text": text.strip(),
                "document_id": document_id,
                "document_name": document_name,
                "chunk_index": 0,
            })
            return chunks

        i = 0
        chunk_idx = 0
        while i < len(words):
            chunk_words = words[i : i + CHUNK_SIZE]
            chunk_text = " ".join(chunk_words).strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "document_id": document_id,
                    "document_name": document_name,
                    "chunk_index": chunk_idx,
                })
                chunk_idx += 1

            i += CHUNK_SIZE - CHUNK_OVERLAP

        return chunks
