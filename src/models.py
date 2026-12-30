"""Real local models: MiniLM for embeddings, Ollama for answers.

The heavy import is inside get_model(), so tests can run without it.
"""

from functools import cache
from pathlib import Path

import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
LLM_NAME = "qwen2.5:1.5b"


@cache
def get_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("all-MiniLM-L6-v2")


def embed(text):
    return get_model().encode(text).tolist()


def llm(prompt):
    reply = requests.post(
        OLLAMA_URL,
        json={
            "model": LLM_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0},
        },
        timeout=300,
    )
    reply.raise_for_status()
    return reply.json()["response"].strip()


def load_docs(folder):
    paths = sorted(Path(folder).glob("*.txt"))
    return {p.name: p.read_text(encoding="utf-8") for p in paths}
