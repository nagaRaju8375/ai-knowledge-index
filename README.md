# AI Knowledge Inbox

A minimal, production-style RAG web application that lets users save notes or URLs and ask grounded questions with source citations.

## Local Setup

### 1. Backend (FastAPI)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # Add your OPENAI_API_KEY
uvicorn app.main:app --reload --port 8000
```
API docs available at `http://localhost:8000/docs`.

### 2. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
App runs at `http://localhost:5173`.

## API Endpoints
- `POST /ingest` — Accepts `{ source_type: "note" | "url", content: string, title?: string }`. Fetches URL content server-side when `source_type="url"`, chunks text, generates embeddings, and persists to SQLite.
- `GET /items` — Lists all saved items with metadata and chunk counts.
- `POST /query` — Accepts `{ question: string }`, retrieves top-K relevant chunks via cosine similarity, and generates a cited answer using the LLM.

## Design Decisions & Tradeoffs

1. **Chunking Strategy:** Fixed-size overlapping character chunking (500 chars, 100-char overlap) with boundary snapping to sentences/spaces. It avoids cutting words in half and preserves cross-boundary context without introducing heavy tokenizer/NLP dependencies.
2. **Vector Store Choice:** Embeddings are stored as JSON in SQLite alongside raw content and metadata, with exact cosine similarity computed via NumPy. Zero external infra to run locally, and atomic writes via SQLite foreign keys.
3. **What Breaks at Scale:** Loading all chunk embeddings into memory for brute-force cosine similarity becomes slow past ~50k–100k chunks. Synchronous URL scraping and embedding during `/ingest` also increases request latency under concurrent traffic.
4. **Production Changes:**
   - Move vector storage to `pgvector` (Postgres) or Qdrant with HNSW indexing.
   - Offload URL fetching, chunking, and embedding generation to a background worker queue (Celery / ARQ / SQS) with status tracking (`pending`, `indexed`, `failed`).
   - Add SSRF protection (blocking private/internal IP ranges) for server-side URL fetching and rate limiting on `/ingest` and `/query`.
   - Add authentication, multi-tenant row-level isolation, and automated tests.
