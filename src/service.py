"""HTTP service: GET /health and GET /ask?q=... with JSON replies."""

import json
import os
from functools import cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from offline import embed, llm
from rag import answer, build_index

DOCS = Path(__file__).parent.parent / "docs"
VERSION = os.environ.get("APP_VERSION", "dev")
# The default is longer than any note, so no sentence is cut
CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "1200"))
CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "0"))
MIN_SCORE = 0.1


@cache
def get_index():
    documents = {p.name: p.read_text(encoding="utf-8") for p in sorted(DOCS.glob("*.txt"))}
    return build_index(documents, embed, CHUNK_SIZE, CHUNK_OVERLAP)


def respond(url):
    """Return the HTTP status and the JSON body for a request path."""
    parts = urlsplit(url)
    if parts.path == "/health":
        return 200, {"status": "ok", "version": VERSION}
    if parts.path != "/ask":
        return 404, {"error": "use /health or /ask?q=your question"}
    query = parse_qs(parts.query)
    question = query.get("q", [""])[0].strip()
    if not question:
        return 400, {"error": "q must not be empty"}
    # k is how many of the best matching chunks are used, not a number of questions
    try:
        k = int(query.get("k", ["3"])[0])
    except ValueError:
        k = 0
    if k < 1:
        return 400, {"error": "k must be a whole number of at least 1"}
    result = answer(question, get_index(), embed, llm, k=k, min_score=MIN_SCORE)
    return 200, {"answer": result.text, "sources": result.sources}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, body = respond(self.path)
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    port = int(os.environ.get("PORT", "8000"))
    ThreadingHTTPServer(("", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
