from app.config import settings
from app.repositories.knowledge_repo import get_all_chunks_with_items
from app.schemas import Citation, QueryResponse
from app.services.embeddings import cosine_similarity, generate_embeddings, get_openai_client


async def answer_question(question: str) -> QueryResponse:
    stored_chunks = get_all_chunks_with_items()
    if not stored_chunks:
        return QueryResponse(
            question=question,
            answer="Your knowledge inbox is currently empty. Add a note or URL first.",
            citations=[],
        )

    [query_embedding] = await generate_embeddings([question])

    scored = []
    for chunk in stored_chunks:
        score = cosine_similarity(query_embedding, chunk["embedding"])
        scored.append((score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_matches = scored[: settings.top_k]

    context_blocks = []
    citations: list[Citation] = []

    for idx, (score, chunk) in enumerate(top_matches, start=1):
        context_blocks.append(f"[Source {idx} | {chunk['title']}]: {chunk['content']}")
        citations.append(
            Citation(
                item_id=chunk["item_id"],
                title=chunk["title"],
                source_type=chunk["source_type"],
                source_url=chunk["source_url"],
                snippet=chunk["content"],
                similarity_score=round(score, 4),
            )
        )

    context_text = "\n\n".join(context_blocks)
    system_prompt = (
        "You are a concise, grounded assistant for a personal AI Knowledge Inbox. "
        "Answer the user's question using ONLY the provided context snippets. "
        "Cite sources inline like [Source 1]. If the answer is not in the context, "
        "say clearly that you do not have enough saved information to answer."
    )

    client = get_openai_client()
    completion = await client.chat.completions.create(
        model=settings.chat_model,
        temperature=0.2,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Context:\n{context_text}\n\nQuestion: {question}",
            },
        ],
    )

    answer = completion.choices[0].message.content or "No answer generated."
    return QueryResponse(question=question, answer=answer, citations=citations)
