def chunk_text(text, max_chars=1000, overlap=200):
    text = text.strip()
    if len(text) <= max_chars:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        chunk = text[start:end].strip()
        chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap
    return chunks
