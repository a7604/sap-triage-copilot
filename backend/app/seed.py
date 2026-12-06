"""Load data/tickets.json into the DB. Idempotent: skips if tickets already exist.

Usage (from backend/): python -m app.seed
"""
import json
from datetime import datetime
from pathlib import Path

from sqlalchemy import func, select

from .db import SessionLocal, Ticket, init_db

DATA = Path(__file__).resolve().parent.parent / "data" / "tickets.json"


def seed() -> int:
    init_db()
    with SessionLocal() as s:
        if s.scalar(select(func.count(Ticket.id))):
            return 0
        rows = json.loads(DATA.read_text())
        s.add_all(Ticket(subject=r["subject"], body=r["body"], reporter_role=r["reporter_role"],
                         created_at=datetime.fromisoformat(r["created_at"])) for r in rows)
        s.commit()
        return len(rows)


if __name__ == "__main__":
    print(f"seeded {seed()} tickets")
