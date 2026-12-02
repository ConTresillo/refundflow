# Decision/run record 0097 — Local RAG lab workbench

- **Date:** 2026-12-03 (IST)
- **Goal:** Deliver a visible and demonstrable RAG path using the existing policy/index modules.
- **Context:** User prioritized a polished RAG lab showing chunk changes and HLD/LLD flow. The repo security charter remains simulation-only and loopback-only.
- **Decision:** Add a responsive `/rag-lab` workbench. Use bounded deterministic whitespace word windows for interactive preview and persist the same strategy/settings in reviewed policy versions. Keep SQLite FTS5 as the real retrieval engine; surface FTS5 BM25 rank and citations. Label embeddings and generated answers as unconfigured.
- **Touched:** `app/chunking.py`, policy ingestion/change/index/retrieval/routes/runtime, `tests/test_chunking.py`, `tests/test_rag_lab_web.py`, existing policy workflow/index tests, demo/HLD/LLD/roadmap docs.
- **Dependency/security:** No dependency or provider credential changes. No public service/deployment. Demo auth remains selectable simulated identity, local fixture document grants, loopback-only; not production authentication.
- **Checks:** `E:\refundflow\.venv\Scripts\python.exe -m pytest -o addopts='' -q` — 263 passed; `ruff check app tests` — passed; `python -m compileall -q app tests` — passed; `python -m pip check` — no broken requirements; `git diff --check` — clean. RAG route integration and chunk workflow tests are included. Existing pytest deprecation warnings remain.
- **Live local check:** Uvicorn process was started on `127.0.0.1:8000`; `GET /health/live` returned 200. Root and RAG page require a local demo sign-in. The first health probe ran before the server finished startup; a subsequent request returned 200. A duplicate hidden launch failed with port-in-use, then was stopped; the first server remains active.
- **Commit/remote:** To be recorded after verified local gates. No push performed yet.
- **Limitations/next:** Preview accepts local text but does not itself create a document; publication is through the existing reviewed policy draft flow. No embedding model/vector index or generated answer. Complete remaining roadmap and production OIDC/storage work before any public deployment.
