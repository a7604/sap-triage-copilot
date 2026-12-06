import json
import os
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from .db import Review, SessionLocal, Ticket, TriageResult, init_db
from .metrics import compute_metrics
from .retrieval import get_article, load_kb
from .schemas import ReviewIn, TicketIn
from .triage import triage_and_store

EVAL_RESULTS = Path(__file__).resolve().parent.parent / "evals" / "results" / "latest.json"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    load_kb()  # parse the KB once at startup, fail fast if an article is malformed
    yield


app = FastAPI(title="SAP Incident Triage Copilot", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o for o in ["http://localhost:3000", os.getenv("FRONTEND_URL")] if o],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    with SessionLocal() as s:
        yield s


# ponytail: in-memory per-IP limiter; resets on restart and is per-process. Fine for one free-tier
# instance; use Redis or the platform's rate limiting if the demo scales out.
RATE_LIMIT, RATE_WINDOW_S = int(os.getenv("TRIAGE_RATE_LIMIT", "20")), 3600
_calls: dict[str, deque] = defaultdict(deque)


def rate_limit(request: Request):
    # Render sits behind a proxy, so the client IP is the first X-Forwarded-For entry.
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "?")).split(",")[0].strip()
    q, now = _calls[ip], time.time()
    while q and q[0] < now - RATE_WINDOW_S:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        raise HTTPException(429, f"Rate limit: {RATE_LIMIT} triage calls per hour. This is a public demo and each call costs money.")
    q.append(now)


def review_dict(rv: Review) -> dict:
    return {"id": rv.id, "action": rv.action, "edited_output": rv.edited_output_json,
            "reviewer_note": rv.reviewer_note, "created_at": rv.created_at.isoformat()}


def triage_dict(tr: TriageResult) -> dict:
    return {"id": tr.id, "output": tr.output_json, "model": tr.model, "latency_ms": tr.latency_ms,
            "retrieved_kb_ids": tr.retrieved_kb_ids, "retrieval_top_score": tr.retrieval_top_score,
            "example_ticket_ids": tr.example_ticket_ids, "created_at": tr.created_at.isoformat(),
            "reviews": [review_dict(r) for r in tr.reviews]}


def ticket_summary(t: Ticket) -> dict:
    tr = t.triage_results[-1] if t.triage_results else None
    rv = tr.reviews[-1] if tr and tr.reviews else None
    out = (rv.edited_output_json if rv and rv.edited_output_json else tr.output_json) if tr else None
    return {"id": t.id, "subject": t.subject, "reporter_role": t.reporter_role, "created_at": t.created_at.isoformat(),
            "module": out["module"] if out else None, "priority": out["priority"] if out else None,
            "decision": out["decision"] if out else None, "triage_status": "triaged" if tr else "new",
            "review_status": rv.action if rv else ("pending" if tr else None)}


def load_ticket(s: Session, ticket_id: int) -> Ticket:
    t = s.scalar(select(Ticket).where(Ticket.id == ticket_id)
                 .options(selectinload(Ticket.triage_results).selectinload(TriageResult.reviews)))
    if not t:
        raise HTTPException(404, "Ticket not found")
    return t


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/tickets", status_code=201)
def create_ticket(body: TicketIn, s: Session = Depends(get_db)):
    t = Ticket(**body.model_dump())
    s.add(t)
    s.commit()
    return {"id": t.id}


@app.get("/api/tickets")
def list_tickets(s: Session = Depends(get_db)):
    rows = s.scalars(select(Ticket).order_by(Ticket.id.desc())
                     .options(selectinload(Ticket.triage_results).selectinload(TriageResult.reviews))).all()
    return [ticket_summary(t) for t in rows]


@app.get("/api/tickets/{ticket_id}")
def get_ticket(ticket_id: int, s: Session = Depends(get_db)):
    t = load_ticket(s, ticket_id)
    tr = t.triage_results[-1] if t.triage_results else None
    examples = []
    if tr and tr.example_ticket_ids:
        examples = [{"id": e.id, "subject": e.subject} for e in s.scalars(select(Ticket).where(Ticket.id.in_(tr.example_ticket_ids)))]
    return {
        "ticket": {"id": t.id, "subject": t.subject, "body": t.body, "reporter_role": t.reporter_role,
                   "created_at": t.created_at.isoformat()},
        "triage": triage_dict(tr) if tr else None,
        "kb_articles": [a for i in (tr.retrieved_kb_ids if tr else []) if (a := get_article(i))],
        "example_tickets": examples,
        "history": [triage_dict(x) for x in t.triage_results],
    }


@app.post("/api/tickets/{ticket_id}/triage", dependencies=[Depends(rate_limit)])
def triage_ticket(ticket_id: int, s: Session = Depends(get_db)):
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(503, "LLM not configured: set ANTHROPIC_API_KEY on the backend.")
    tr =triage_and_store(load_ticket(s, ticket_id), s)
    return triage_dict(tr)


@app.post("/api/triage-results/{result_id}/review", status_code=201)
def review(result_id: int, body: ReviewIn, s: Session = Depends(get_db)):
    if not s.get(TriageResult, result_id):
        raise HTTPException(404, "Triage result not found")
    if body.action == "edit" and not body.edited_output:
        raise HTTPException(422, "edited_output is required for action 'edit'")
    if body.action == "reject" and not (body.reviewer_note or "").strip():
        raise HTTPException(422, "reviewer_note (reason) is required for action 'reject'")
    rv = Review(triage_result_id=result_id, action=body.action, reviewer_note=body.reviewer_note,
                edited_output_json=body.edited_output.model_dump() if body.action == "edit" else None)
    s.add(rv)
    s.commit()
    return review_dict(rv)


@app.get("/api/kb")
def list_kb():
    return [{k: a[k] for k in ("id", "module", "title", "typical_priority", "keywords")} for a in load_kb()[0]]


@app.get("/api/kb/{article_id}")
def kb_article(article_id: str):
    a = get_article(article_id)
    if not a:
        raise HTTPException(404, "Article not found")
    return {k: a[k] for k in ("id", "module", "title", "typical_priority", "keywords", "body")}


@app.get("/api/metrics")
def metrics(s: Session = Depends(get_db)):
    return compute_metrics(s)


@app.get("/api/evals/latest")
def evals_latest():
    if not EVAL_RESULTS.exists():
        raise HTTPException(404, "No eval results yet. Run: python -m evals.run_evals")
    return json.loads(EVAL_RESULTS.read_text())
