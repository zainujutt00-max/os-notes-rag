# os-notes-rag

A small question-answering bot over ten short notes on operating systems.
It is the starting project for a Git, GitHub and GitHub Actions release pipeline.

## Run the command line app

Python 3.12 or newer. Install [Ollama](https://ollama.com), then:

    pip install -r requirements.txt
    ollama pull qwen2.5:1.5b
    python src/app.py
