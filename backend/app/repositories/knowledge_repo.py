import json
from datetime import datetime, timezone
from uuid import uuid4
from app.database import get_connection
from app.schemas import ItemSummary


def save_item_with_chunks(
    source_type: str,
    title: str,
    raw_content: str,
    source_url: str | None,
    chunks: list[str],
    embeddings: list[list[float]],
) -> ItemSummary:
    item_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO items (id, source_type, title, source_url, raw_content, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (item_id, source_type, title, source_url, raw_content, created_at),
        )
        chunk_rows = [
            (str(uuid4()), item_id, idx, chunk_text, json.dumps(emb))
            for idx, (chunk_text, emb) in enumerate(zip(chunks, embeddings))
        ]
        conn.executemany(
            """
            INSERT INTO chunks (id, item_id, chunk_index, content, embedding)
            VALUES (?, ?, ?, ?, ?)
            """,
            chunk_rows,
        )
        conn.commit()

    return ItemSummary(
        id=item_id,
        source_type=source_type,
        title=title,
        source_url=source_url,
        preview=raw_content[:180] + ("..." if len(raw_content) > 180 else ""),
        created_at=created_at,
        chunk_count=len(chunk_rows),
    )


def list_items() -> list[ItemSummary]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT i.id, i.source_type, i.title, i.source_url, i.raw_content, i.created_at,
                   COUNT(c.id) AS chunk_count
            FROM items i
            LEFT JOIN chunks c ON c.item_id = i.id
            GROUP BY i.id
            ORDER BY i.created_at DESC
            """
        ).fetchall()

    return [
        ItemSummary(
            id=row["id"],
            source_type=row["source_type"],
            title=row["title"],
            source_url=row["source_url"],
            preview=row["raw_content"][:180] + ("..." if len(row["raw_content"]) > 180 else ""),
            created_at=row["created_at"],
            chunk_count=row["chunk_count"],
        )
        for row in rows
    ]


def get_all_chunks_with_items() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT c.id, c.item_id, c.content, c.embedding,
                   i.title, i.source_type, i.source_url
            FROM chunks c
            JOIN items i ON i.id = c.item_id
            """
        ).fetchall()

    return [
        {
            "chunk_id": row["id"],
            "item_id": row["item_id"],
            "content": row["content"],
            "embedding": json.loads(row["embedding"]),
            "title": row["title"],
            "source_type": row["source_type"],
            "source_url": row["source_url"],
        }
        for row in rows
    ]
