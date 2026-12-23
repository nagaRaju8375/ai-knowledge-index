import json
import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.repositories.knowledge_repo import list_items, save_item_with_chunks
from app.schemas import IngestRequest, IngestResponse, ItemsListResponse, QueryRequest, QueryResponse
from app.services.chunker import chunk_text
from app.services.embeddings import generate_embeddings
from app.services.rag import answer_question
from app.services.scraper import URLFetchError, fetch_url_content

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("knowledge_inbox")


def log_event(event: str, **kwargs) -> None:
    logger.info(json.dumps({"event": event, **kwargs}))


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    log_event("startup", db=settings.database_path)
    yield


app = FastAPI(title="AI Knowledge Inbox", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def structured_request_logger(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    log_event(
        "http_request",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )
    return response


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/ingest", response_model=IngestResponse, status_code=status.HTTP_201_CREATED)
async def ingest(payload: IngestRequest):
    try:
        if payload.source_type == "url":
            fetched_title, raw_content = await fetch_url_content(payload.content)
            title = payload.title or fetched_title
            source_url = payload.content
        else:
            raw_content = payload.content
            title = payload.title or (raw_content[:60] + ("..." if len(raw_content) > 60 else ""))
            source_url = None

        chunks = chunk_text(
            raw_content,
            chunk_size=settings.chunk_size,
            overlap=settings.chunk_overlap,
        )
        if not chunks:
            raise HTTPException(status_code=400, detail="Content produced no indexable text.")

        embeddings = await generate_embeddings(chunks)
        item = save_item_with_chunks(
            source_type=payload.source_type,
            title=title,
            raw_content=raw_content,
            source_url=source_url,
            chunks=chunks,
            embeddings=embeddings,
        )

        log_event("item_ingested", item_id=item.id, source_type=item.source_type, chunks=len(chunks))
        return IngestResponse(item=item, message="Item saved and indexed successfully.")

    except URLFetchError as exc:
        log_event("ingest_url_error", url=payload.content, error=str(exc))
        raise HTTPException(status_code=422, detail=str(exc))
    except RuntimeError as exc:
        log_event("config_error", error=str(exc))
        raise HTTPException(status_code=503, detail=str(exc))
    except HTTPException:
        raise
    except Exception as exc:
        log_event("ingest_error", error=str(exc))
        raise HTTPException(status_code=500, detail="Failed to ingest content.")


@app.get("/items", response_model=ItemsListResponse)
async def get_items():
    items = list_items()
    return ItemsListResponse(items=items, total=len(items))


@app.post("/query", response_model=QueryResponse)
async def query_knowledge(payload: QueryRequest):
    try:
        result = await answer_question(payload.question)
        log_event("query_answered", question_len=len(payload.question), citations=len(result.citations))
        return result
    except RuntimeError as exc:
        log_event("config_error", error=str(exc))
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        log_event("query_error", error=str(exc))
        raise HTTPException(status_code=500, detail="Failed to process query.")
