# EngineerGPT Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        ENGINEERGPT                              │
│              Engineering Knowledge Copilot                      │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────────────┐
│   Browser    │────▶│   S3 Static Hosting  │
│   (User)     │     │   (React Frontend)   │
└──────┬───────┘     └──────────────────────┘
       │ API Requests
       ▼
┌──────────────────────┐
│    API Gateway       │
│    (HTTP API)        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐     ┌──────────────────────┐
│   Lambda Function    │────▶│   S3 Bucket          │
│   (FastAPI + Mangum) │     │   (Documents +       │
│   1024MB Memory      │     │    Metadata +         │
│                      │     │    Chat History)      │
│   ┌──────────────┐   │     └──────────────────────┘
│   │ Document     │   │
│   │ Processor    │   │
│   │ (PDF/MD/TXT) │   │
│   └──────────────┘   │
│   ┌──────────────┐   │
│   │ Embedding    │   │
│   │ Service      │   │
│   │ (MiniLM-L6)  │   │
│   └──────────────┘   │
│   ┌──────────────┐   │
│   │ FAISS Vector │   │
│   │ Store        │   │
│   └──────────────┘   │
│   ┌──────────────┐   │
│   │ RAG Engine   │   │
│   │ (Extractive) │   │
│   └──────────────┘   │
└──────────────────────┘

Data Flow:
1. User uploads PDF/MD/TXT document
2. Document Processor extracts text + chunks it
3. Embedding Service encodes chunks (MiniLM-L6-v2)
4. Chunks + embeddings stored in FAISS index
5. User asks a question
6. Query encoded → FAISS similarity search
7. RAG Engine extracts answer from top chunks
8. Answer + source citations returned
```
