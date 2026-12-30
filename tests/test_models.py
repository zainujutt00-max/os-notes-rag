"""Tests for the model wrappers and the command line app. No real model runs."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import app
import models
from rag import Answer


def test_load_docs_reads_txt_files_in_name_order(tmp_path):
    (tmp_path / "b.txt").write_text("B", encoding="utf-8")
    (tmp_path / "a.txt").write_text("caf\u00e9", encoding="utf-8")
    (tmp_path / "notes.md").write_text("ignored", encoding="utf-8")
    assert list(models.load_docs(tmp_path).items()) == [("a.txt", "caf\u00e9"), ("b.txt", "B")]


def test_load_docs_does_not_depend_on_system_encoding(tmp_path, monkeypatch):
    (tmp_path / "a.txt").write_text("A", encoding="utf-8")
    used = []

    def fake_read_text(self, encoding=None):
        used.append(encoding)
        return "A"

    monkeypatch.setattr(Path, "read_text", fake_read_text)
    models.load_docs(tmp_path)
    assert [str(name).lower() for name in used] == ["utf-8"]


def test_llm_sends_prompt_and_returns_stripped_text(monkeypatch):
    calls = []

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"response": " hi "})

    monkeypatch.setattr(models.requests, "post", fake_post)
    assert models.llm("my prompt") == "hi"
    body = {
        "model": models.LLM_NAME,
        "prompt": "my prompt",
        "stream": False,
        "options": {"temperature": 0},
    }
    assert calls == [(models.OLLAMA_URL, {"json": body, "timeout": 300})]


def test_llm_raises_on_http_error(monkeypatch):
    def fail():
        raise RuntimeError("500")

    reply = SimpleNamespace(raise_for_status=fail, json=lambda: {"response": "x"})
    monkeypatch.setattr(models.requests, "post", lambda *args, **kwargs: reply)
    with pytest.raises(RuntimeError):
        models.llm("prompt")


def test_embed_uses_minilm_and_encodes_the_text(monkeypatch):
    class FakeModel:
        def __init__(self, name):
            assert name == "all-MiniLM-L6-v2"

        def encode(self, text):
            return SimpleNamespace(tolist=lambda: [float(len(text))])

    fake_module = SimpleNamespace(SentenceTransformer=FakeModel)
    monkeypatch.setitem(sys.modules, "sentence_transformers", fake_module)
    models.get_model.cache_clear()
    assert models.embed("four") == [4.0]
    models.get_model.cache_clear()


def test_app_answers_until_blank_line(monkeypatch, capsys):
    typed = iter([" What is a PCB? ", "Who won?", "  "])
    prompts, calls = [], []
    replies = iter([Answer("a table", ["a.txt", "b.txt"]), Answer("I don't know", [])])

    def fake_input(prompt):
        prompts.append(prompt)
        return next(typed)

    def fake_build_index(docs, embed, size, overlap):
        return (docs, embed, size, overlap)

    def fake_answer(*args):
        calls.append(args)
        return next(replies)

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr(app, "load_docs", lambda folder: folder)
    monkeypatch.setattr(app, "build_index", fake_build_index)
    monkeypatch.setattr(app, "answer", fake_answer)
    app.main()

    index = (Path(app.DOCS), app.embed, 500, 100)
    assert calls == [
        ("What is a PCB?", index, app.embed, app.llm),
        ("Who won?", index, app.embed, app.llm),
    ]
    assert prompts == ["Question (blank = exit): "] * 3
    assert capsys.readouterr().out == (
        "a table\nSources: a.txt, b.txt\nI don't know\nSources: none\n"
    )
