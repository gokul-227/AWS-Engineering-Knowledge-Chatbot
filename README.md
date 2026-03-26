# EngineerGPT — Engineering Knowledge Copilot

An AI-powered documentation assistant that lets engineering teams upload documents, build a searchable knowledge base, and ask questions using RAG (Retrieval-Augmented Generation). Answers are generated from your actual documentation with source citations.

## 🚀 Tech Stack

### Frontend
- React 18 + Vite + Tailwind CSS

### Backend (Serverless)
- Python 3.11 + FastAPI + sentence-transformers + FAISS + PyPDF2

### AWS Services
- **S3** — Document storage + frontend hosting
- **Lambda** — Backend compute (1024MB for embeddings)
- **API Gateway** — HTTP API

### Infrastructure
- Terraform

## 🏗️ Architecture

```
User ──▶ S3 (Frontend) ──▶ API Gateway ──▶ Lambda (FastAPI)
                                              │
                      ┌───────────────────────┼─────────────────┐
                      ▼                       ▼                 ▼
                S3 (Documents)        Embeddings + FAISS    RAG Engine
```

## 📂 Project Structure

```
├── frontend/           # React + Vite + Tailwind
│   └── src/
│       ├── pages/      # Login, Dashboard, Upload, Chat, Search
│       └── components/ # Layout
├── backend/
│   ├── api/            # FastAPI routes (documents, chat, search)
│   ├── services/       # S3 service, Document processor
│   ├── ai/             # Embeddings, FAISS Vector Store, RAG Engine
│   └── utils/          # Text utilities
├── infra/              # Terraform (S3, Lambda, API Gateway)
├── scripts/            # deploy.sh, destroy.sh
├── data/               # Sample engineering documentation
└── docs/               # Architecture diagram
```

## ✅ Features

- **Document Upload** — PDF, Markdown, TXT with auto-indexing
- **Text Chunking** — Overlapping chunks for context preservation
- **Semantic Embeddings** — sentence-transformers (MiniLM-L6-v2)
- **Vector Search** — FAISS cosine similarity retrieval
- **RAG Q&A** — Extractive answers from indexed documents
- **Source Citations** — Every answer cites the source document + chunk
- **Confidence Scores** — Transparency on answer reliability
- **Semantic Search** — Find relevant passages across all documents
- **Chat Interface** — Conversation-style Q&A with suggested prompts
- **Knowledge Dashboard** — Overview of indexed docs and conversations

## 🛠 Setup

### Local Development

```bash
git clone https://github.com/gokul-r-7/AWS-Engineering-Knowledge-Copilot.git
cd AWS-Engineering-Knowledge-Copilot

# Backend
cd backend && pip install -r requirements.txt && python main.py

# Frontend (new terminal)
cd frontend && npm install && npm run dev
```

### Deploy / Destroy

```bash
chmod +x scripts/deploy.sh scripts/destroy.sh
./scripts/deploy.sh    # Deploy to AWS
./scripts/destroy.sh   # Tear down all resources
```

## 📡 API Documentation

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/documents/upload` | Upload & index document |
| `GET` | `/api/documents/` | List documents |
| `DELETE` | `/api/documents/{id}` | Delete document |
| `POST` | `/api/chat/ask` | Ask a question (RAG) |
| `GET` | `/api/chat/history` | Chat history |
| `POST` | `/api/search/` | Semantic search |

## 📊 Sample Questions

Upload the sample docs, then try:
- *"How does the deployment process work?"*
- *"What are the authorization levels?"*
- *"Explain the CI/CD pipeline stages"*
- *"What happens when rate limits are exceeded?"*
- *"How does authentication work?"*

## 🔒 Security

- IAM least privilege roles
- S3 encryption (AES-256)
- Environment variable configuration

## 📄 License

MIT
