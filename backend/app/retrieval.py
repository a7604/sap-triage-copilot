"""BM25 retrieval over the known-error KB and over past human-reviewed tickets.

Why BM25 and not embeddings: the corpus is small (30 articles), and the strongest signals in SAP
tickets are exact tokens (T-codes like MIGO/VKM1, message numbers like M7021, phrases like
"deficit of SL unrestricted-use") that keyword search matches exactly while embeddings can blur.
It also needs no vector DB or embedding API. Scale-up path: hybrid search (BM25 + embeddings,
reciprocal rank fusion) once the KB grows to thousands of articles or tickets get more free-form.
"""
import re
from functools import lru_cache
from pathlib import Path

import yaml
from rank_bm25 import BM25Okapi
from sqlalchemy import select
from sqlalchemy.orm import Session

KB_DIR = Path(__file__).resolve().parent.parent / "data" / "kb"

STOPWORDS = set("""a an the is are was were be been to of in on for and or not no it this that with
as at by from i we you my our pls please can cant can't but have has do does did so me us
""".split())

# Example tickets below this BM25 score are too dissimilar to be useful few-shot examples.
MIN_EXAMPLE_SCORE = 4.0


def tokenize(text: str) -> list[str]:
    # Keeps T-codes and tokens like "gr/ir", "v.02", "m7021" intact. [^\W_] is "any Unicode letter or
    # digit", so German words like "überschritten" stay whole instead of losing their umlauts.
    return [t for t in re.findall(r"[^\W_]+(?:[./_][^\W_]+)*", text.lower()) if t not in STOPWORDS]


def _parse(path: Path) -> dict:
    _, fm, body = path.read_text().split("---", 2)
    meta = yaml.safe_load(fm)
    symptoms = body.split("## Likely causes")[0]
    return {**meta, "body": body.strip(), "file": path.name,
            "index_text": " ".join([meta["title"], " ".join(meta["keywords"]), symptoms])}


@lru_cache
def load_kb() -> tuple[list[dict], BM25Okapi]:
    articles = [_parse(p) for p in sorted(KB_DIR.glob("*.md"))]
    return articles, BM25Okapi([tokenize(a["index_text"]) for a in articles])


def get_article(article_id: str) -> dict | None:
    return next((a for a in load_kb()[0] if a["id"] == article_id), None)


def retrieve_kb(query: str, k: int = 3) -> list[dict]:
    """Top-k articles. `score` is raw BM25 (used by the escalation threshold), `norm` is score / best."""
    articles, bm25 = load_kb()
    scores = bm25.get_scores(tokenize(query))
    ranked = sorted(zip(articles, scores), key=lambda x: -x[1])[:k]
    top = ranked[0][1] if ranked and ranked[0][1] > 0 else 1.0
    return [{"id": a["id"], "module": a["module"], "title": a["title"], "body": a["body"],
             "score": round(float(s), 3), "norm": round(max(float(s), 0) / top, 3)} for a, s in ranked]


def retrieve_similar_reviewed(query: str, session: Session, k: int = 2, exclude_ticket_id: int | None = None) -> list[dict]:
    """Past tickets whose latest review is approve/edit, with the final (edited if present) output.

    Built on demand from the DB so new reviews are used immediately. The KB articles are added to
    the BM25 corpus as background documents only for stable IDF: with just a handful of reviewed
    tickets, BM25's IDF goes negative for shared words and scores become meaningless.
    """
    from .db import Review, Ticket, TriageResult

    rows = session.execute(
        select(Ticket, TriageResult, Review)
        .join(TriageResult, TriageResult.ticket_id == Ticket.id)
        .join(Review, Review.triage_result_id == TriageResult.id)
        .order_by(Review.id)
    ).all()
    latest: dict[int, tuple] = {}  # ticket_id -> (ticket, final_output); later reviews override earlier ones
    for t, tr, rv in rows:
        if t.id == exclude_ticket_id:
            continue
        if rv.action == "reject":
            latest.pop(t.id, None)
        else:
            latest[t.id] = (t, rv.edited_output_json or tr.output_json, rv.action)
    if not latest:
        return []

    examples = list(latest.values())
    background = [tokenize(a["index_text"]) for a in load_kb()[0]]
    bm25 = BM25Okapi([tokenize(f"{t.subject} {t.body}") for t, _, _ in examples] + background)
    scores = bm25.get_scores(tokenize(query))[: len(examples)]
    ranked = sorted(zip(examples, scores), key=lambda x: -x[1])[:k]
    return [{"ticket_id": t.id, "subject": t.subject, "body": t.body, "review_action": action,
             "output": out, "score": round(float(s), 3)}
            for (t, out, action), s in ranked if s >= MIN_EXAMPLE_SCORE]
