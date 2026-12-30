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

Add `&k=1` to answer from the single best matching note. `k` is the number of
chunks that are used to build the answer. The default is 3.

The service needs no installed packages. It uses the simple models in
`src/offline.py`, so its answers are sentences copied from the notes.

## Release

Every merge to `main` that changes more than Markdown or the report starts the
[CD workflow](https://github.com/zainujutt00-max/os-notes-rag/actions/workflows/cd.yml):

1. The CI jobs run again. If one fails, nothing is built.
2. The image is pushed to `ghcr.io/zainujutt00-max/os-notes-rag:<commit SHA>`.
3. `staging` runs that image and checks its version and one known answer.
4. `production` waits. Open the run, choose **Review deployments**, tick
   `production` and approve. The same image is then deployed and checked.

The container runs inside the workflow job, which stands in for a server.

## Roll back

1. Find the full commit SHA of the last good release in the CD runs.
2. Open **Actions > Rollback > Run workflow** and paste it as the tag, or run
   `gh workflow run rollback.yml -f tag=<full commit SHA>`.
3. Approve `production`. The old image is pulled and checked, not rebuilt.

Then undo the bad commit on `main` with `git revert` in a pull request, or the
next release will bring it back.
