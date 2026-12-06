from collections import Counter, defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import Review, TriageResult
from .triage import cost_usd

# Assumption shown on the dashboard: minutes of consultant time saved per AI triage approved without edits.
MINUTES_SAVED_PER_APPROVAL = 12


def compute_metrics(s: Session) -> dict:
    results = s.scalars(select(TriageResult).order_by(TriageResult.id)).all()
    latest_by_ticket = {tr.ticket_id: tr for tr in results}  # one triage per ticket counts (the latest)
    latest = list(latest_by_ticket.values())

    reviews = s.scalars(select(Review).order_by(Review.id)).all()
    final_review = {rv.triage_result_id: rv for rv in reviews}  # latest review per triage result
    reviewed = [final_review[tr.id] for tr in latest if tr.id in final_review]
    actions = Counter(rv.action for rv in reviewed)
    n_rev = len(reviewed) or 1

    per_day = Counter(tr.created_at.date().isoformat() for tr in latest)
    decision_mix = Counter(tr.output_json["decision"] for tr in latest)

    by_module: dict[str, dict] = defaultdict(lambda: {"tickets": 0, "reviewed": 0, "approved": 0})
    for tr in latest:
        m = by_module[tr.output_json["module"]]
        m["tickets"] += 1
        if tr.id in final_review:
            m["reviewed"] += 1
            m["approved"] += final_review[tr.id].action == "approve"
    modules = [{"module": k, **v, "acceptance_rate": round(v["approved"] / v["reviewed"], 3) if v["reviewed"] else None}
               for k, v in sorted(by_module.items())]

    rejection_reasons = Counter((rv.reviewer_note or "(no reason)").strip() for rv in reviewed if rv.action == "reject")

    return {
        "tickets_triaged": len(latest),
        "triage_runs": len(results),
        "triaged_per_day": [{"date": d, "count": c} for d, c in sorted(per_day.items())],
        "reviewed": len(reviewed),
        "acceptance_rate": round(actions["approve"] / n_rev, 3),
        "edit_rate": round(actions["edit"] / n_rev, 3),
        "reject_rate": round(actions["reject"] / n_rev, 3),
        "by_module": modules,
        "decision_mix": {k: decision_mix.get(k, 0) for k in ("suggest_fix", "need_more_info", "escalate_l2")},
        "minutes_saved_per_approval": MINUTES_SAVED_PER_APPROVAL,
        "estimated_hours_saved": round(actions["approve"] * MINUTES_SAVED_PER_APPROVAL / 60, 1),
        "avg_latency_ms": round(sum(tr.latency_ms for tr in results) / len(results)) if results else 0,
        "total_cost_usd": round(sum(cost_usd(tr.model, tr.input_tokens, tr.output_tokens) for tr in results), 4),
        "top_rejection_reasons": [{"reason": r, "count": c} for r, c in rejection_reasons.most_common(5)],
    }
