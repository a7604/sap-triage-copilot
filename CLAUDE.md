# SAP Incident Triage Copilot

## What this is
An AI copilot for SAP AMS (Application Managed Services) support teams. It takes a messy L1 support ticket, triages it (module, priority, root cause, fix steps), grounds its answer in a known-error knowledge base, escalates when unsure, and keeps a human consultant in control via approve/edit/reject. Corrections are reused as examples for future tickets. All data is synthetic.

## Stack
- backend/: Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic v2, anthropic SDK, rank_bm25, pytest
- frontend/: Next.js (App Router), TypeScript (strict), Tailwind CSS
- Database: SQLite locally, Postgres (Neon) in production, selected by the DATABASE_URL env var
- LLM: Anthropic API. Model name comes from the LLM_MODEL env var. Never hardcode API keys.

## Structure
backend/app/main.py           FastAPI app, routes
backend/app/db.py             engine, session, models
backend/app/schemas.py        Pydantic models (triage output etc.)
backend/app/retrieval.py      BM25 retrieval over KB and past reviewed tickets
backend/app/triage.py         prompt building, LLM call, validation, escalation logic
backend/app/metrics.py        dashboard metrics
backend/data/kb/              known-error articles, one markdown file each
backend/data/tickets.json     synthetic tickets
backend/data/eval_set.json    labeled eval tickets
backend/evals/run_evals.py    eval script, writes results JSON
backend/tests/                pytest tests
frontend/                     Next.js app

## Domain rules
- Modules: MM, SD, FI, PP, BASIS, UNKNOWN
- Priority: P1 = production down or business-critical process blocked for many users; P2 = important function impaired, no workaround; P3 = single user or workaround exists; P4 = question, request, or cosmetic
- Decision: "suggest_fix" (good KB match, confident), "need_more_info" (ticket lacks key details like document number, plant, or error message), "escalate_l2" (no good KB match, low confidence, or risky change)
- The model must never invent T-codes or steps not supported by retrieved KB articles. If unsure, escalate.

## Conventions
- Small, focused commits. Run tests before saying a task is done.
- Explain any non-obvious design choice in a short code comment.
- Keep the UI clean and professional: this is an enterprise tool, not a toy.
