# os-notes-rag

[![CI](https://github.com/zainujutt00-max/os-notes-rag/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/zainujutt00-max/os-notes-rag/actions/workflows/ci.yml)

A small question-answering bot over ten short notes on operating systems.
It is the starting project for a Git, GitHub and GitHub Actions release pipeline.

## Run the command line app

Python 3.12 or newer. Install [Ollama](https://ollama.com), then:

    pip install -r requirements.txt
    ollama pull qwen2.5:1.5b
    python src/app.py

## Test

    pip install -r requirements-dev.txt
    ruff check . && ruff format --check .
    pytest --cov

No model, network or API key is needed.

## Run the HTTP service

    python src/service.py
    curl "http://localhost:8000/health"
    curl "http://localhost:8000/ask?q=What+information+is+stored+in+a+PCB%3F"

The service needs no installed packages. It uses the simple models in
`src/offline.py`, so its answers are sentences copied from the notes.
