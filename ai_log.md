# AI log

Tool used: Claude Code (Claude Opus 5.6), 30 December 2026. It had access to the
project folder, Git and the GitHub CLI. It wrote the code, workflows, commits, pull
requests and first drafts of the documents. My own part in this session was the
request, the decisions in entry 1 and the answers to its questions.

My request was the assignment PDF and "ya assigment karo" ("do this assignment").
Entries 2 to 7 follow from that one prompt. In them, "changed" means that the AI
corrected its own output after the check that is named.

## 1. Permission and decisions

- **Prompt:** the request above. The AI asked three questions before it published anything.
- **AI gave:** a plan to turn the RAG project from Assignment 2 into a public repository.
- **Missing:** it could not decide what may be public, who approves production, or who
  reviews the work.
- **Changed:** I allowed the public repository, let the AI approve the production runs of
  this assignment, and named the classmate who will review pull request 17.

## 2. Word-count embedder for the service - corrected

- **AI gave:** `src/offline.py` with word counts hashed into 1024 slots.
- **Wrong:** "What information is stored in a PCB?" was answered with a sentence about
  threads. A check of every word in the notes showed that "information" and "thread"
  had the same slot, so they counted as the same word.
- **Changed:** 8192 slots. The right note then came first for all 12 answerable questions
  of Assignment 2. `test_information_and_thread_do_not_collide` guards this.

## 3. Unlocked packages in CI - corrected

- **AI gave:** `requirements-dev.txt` with exact versions of four direct packages.
- **Missing:** the packages that those four install were not fixed. SonarCloud, which is
  installed on my GitHub account, failed pull request 7 for this.
- **Changed:** a lock file with hashes, installed with `--require-hashes` and
  `--only-binary :all:`.

## 4. Invalid workflow file - rejected by GitHub, then corrected

- **AI gave:** the fix from entry 3 as
  `run: pip install --require-hashes --only-binary :all: -r requirements-dev.txt`.
- **Wrong:** YAML reads the colon and space after `:all` as a new key, so the file was
  invalid. The run failed after 0 seconds and no test job started. The AI had pushed it
  without parsing it. Branch protection refused the merge because the checks were missing.
- **Changed:** the command moved into a `run: |` block (commit `b4c71a8`). Every workflow
  was parsed with PyYAML before later pushes.

## 5. Failed image push - checked before changing anything

- **AI gave:** `cd.yml`. Its first run failed at `docker push` with "denied".
- **Wrong:** nothing was found wrong in the workflow. The log showed that the token had
  `packages: write` and that all layers were pushed before the last step was denied.
- **Changed:** nothing. Wider permissions would have been the wrong fix. Only the failed
  job was run again, and the same workflow passed. The cause was not found; this was the
  first push of a new package.

## 6. AI review of pull request 17

- **Prompt:** the AI reviewed its own change, as the assignment asks for an AI review.
- **AI gave:** four comments, listed in `report.pdf`. The main one is that `k=abc` raises
  `ValueError`, so the client gets no reply. A test request confirmed it.
- **Wrong or missing:** the same AI had written this bug, and its tests and CI passed.
  A review by the author of the code is weaker than one by another person.
- **Changed:** the bug was left in place until the classmate had reviewed the same code.
  Then a bad `k` was made to return status 400, with four test cases (commit `eb5603f`).

## 7. The AI-written workflow in the assignment - rejected

- **Prompt:** the workflow printed in the assignment, to be reviewed and not run.
- **AI gave:** a list of problems and a corrected version, both in `report.pdf`.
- **Wrong:** the printed workflow runs code from strangers with a write token and secrets,
  and `pytest || true` can never fail.
- **Changed:** it was never run. The meaning of `allow-unsafe-pr-checkout` was checked in
  the `action.yml` of `actions/checkout` v7.0.1, not taken from memory.
