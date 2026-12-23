def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    """
    Splits text into overlapping chunks, preferring sentence/whitespace boundaries
    so semantic meaning isn't cut mid-word.
    """
    normalized = " ".join(text.split())
    if not normalized:
        return []

    if len(normalized) <= chunk_size:
        return [normalized]

    chunks: list[str] = []
    start = 0
    step_limit = max(chunk_size - overlap, 1)

    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))

        if end < len(normalized):
            # Try to snap back to a sentence or space boundary
            boundary = max(
                normalized.rfind(". ", start, end),
                normalized.rfind("? ", start, end),
                normalized.rfind("! ", start, end),
                normalized.rfind(" ", start, end),
            )
            if boundary > start + (chunk_size // 2):
                end = boundary + 1

        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end == len(normalized):
            break

        next_start = max(end - overlap, start + step_limit // 2)
        start = next_start

    return chunks
