"""Ask questions about the documents in docs/ from the command line."""

from pathlib import Path

from models import embed, llm, load_docs
from rag import answer, build_index

DOCS = Path(__file__).parent.parent / "docs"


def main():
    index = build_index(load_docs(DOCS), embed, size=500, overlap=100)
    while question := input("Question (blank = exit): ").strip():
        result = answer(question, index, embed, llm)
        print(result.text)
        print("Sources:", ", ".join(result.sources) or "none")


if __name__ == "__main__":
    main()
