"""Small RAG pipeline. embed and llm are always passed in."""

import heapq
import math
from dataclasses import dataclass


@dataclass
class Hit:
    text: str
    source: str
    score: float


@dataclass
class Answer:
    text: str
    sources: list


def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("need size > 0 and 0 <= overlap < size")
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start : start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return chunks


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm = math.hypot(*a) * math.hypot(*b)
    if norm == 0:
        return 0.0
    return dot / norm


def build_index(documents: dict, embed, size: int, overlap: int) -> list[dict]:
    return [
        {"text": chunk, "source": name, "vector": embed(chunk)}
        for name, text in documents.items()
        for chunk in chunk_text(text, size, overlap)
    ]


def retrieve(query, index, embed, k=3, min_score=0.3) -> list[Hit]:
    query_vector = embed(query)
    hits = [
        Hit(item["text"], item["source"], cosine(query_vector, item["vector"])) for item in index
    ]
    good = (hit for hit in hits if hit.score >= min_score)
    # nlargest() is stable like sorted(), so ties keep document order
    return heapq.nlargest(k, good, key=lambda hit: hit.score)


def build_prompt(question: str, hits: list[Hit]) -> str:
    context = "\n\n".join(f"[Source: {hit.source}]\n{hit.text}" for hit in hits)
    return (
        "Answer only from the chunks below. "
        "If they do not contain the answer, say I don't know.\n\n"
        f"{context}\n\nQuestion: {question}\nAnswer:"
    )


def answer(question, index, embed, llm, k=3, min_score=0.3) -> Answer:
    hits = retrieve(question, index, embed, k, min_score)
    if not hits:
        return Answer("I don't know", [])
    sources = list(dict.fromkeys(hit.source for hit in hits))
    return Answer(llm(build_prompt(question, hits)), sources)
