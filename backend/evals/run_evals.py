"""Run triage on every labeled ticket in data/eval_set.json and score it.

Usage (from backend/): python -m evals.run_evals
Runs fresh, without reviewed-ticket examples, so results are reproducible and not leaked by reviews.
"""
import json
import os
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from app.triage import config_error, cost_usd, model_name, provider, run_triage

ROOT = Path(__file__).resolve().parent.parent
EVAL_SET = ROOT / "data" / "eval_set.json"
OUT_DIR = Path(__file__).resolve().parent / "results"
PRIO = {"P1": 1, "P2": 2, "P3": 3, "P4": 4}
MODULES = ["MM", "SD", "FI", "PP", "BASIS", "UNKNOWN"]
DECISIONS = ["suggest_fix", "need_more_info", "escalate_l2"]


def confusion(pairs, labels):
    c = Counter(pairs)
    return {"labels": labels, "matrix": [[c[(g, p)] for p in labels] for g in labels]}  # rows = gold, cols = predicted


def print_matrix(name, cm):
    w = max(len(x) for x in cm["labels"]) + 2
    print(f"\n{name} (rows = expected, cols = predicted)")
    print(" " * w + "".join(l[:w - 1].rjust(w) for l in cm["labels"]))
    for l, row in zip(cm["labels"], cm["matrix"]):
        print(l.ljust(w) + "".join(str(v).rjust(w) for v in row))


def score(rows):
    n = len(rows)
    pct = lambda k: round(k / n, 3) if n else 0.0
    module_ok = sum(r["got"]["module"] == r["gold"]["module"] for r in rows)
    prio_ok = sum(r["got"]["priority"] == r["gold"]["priority"] for r in rows)
    prio_near = sum(abs(PRIO[r["got"]["priority"]] - PRIO[r["gold"]["priority"]]) <= 1 for r in rows)
    dec_ok = sum(r["got"]["decision"] == r["gold"]["expected_decision"] for r in rows)
    esc = [r for r in rows if r["gold"]["expected_decision"] == "escalate_l2"]
    cite = [r for r in rows if r["gold"]["kb_article_id"]]
    return {
        "n": n,
        "module_accuracy": pct(module_ok),
        "priority_accuracy": pct(prio_ok),
        "priority_within_one": pct(prio_near),
        "decision_accuracy": pct(dec_ok),
        "escalation_recall": round(sum(r["got"]["decision"] == "escalate_l2" for r in esc) / len(esc), 3) if esc else None,
        "citation_accuracy": round(sum(r["gold"]["kb_article_id"] in r["got"]["kb_article_ids"] for r in cite) / len(cite), 3) if cite else None,
        "avg_latency_ms": round(sum(r["latency_ms"] for r in rows) / n) if n else 0,
        "total_cost_usd": round(sum(r["cost_usd"] for r in rows), 4),
    }


def run_one(t):
    r = run_triage(t, session=None, use_examples=False)
    got = r["output"].model_dump()
    return {"id": t["id"], "subject": t["subject"], "gold": t["labels"], "got": got,
            "retrieved_kb_ids": [a["id"] for a in r["kb"]], "retrieval_top_score": r["kb"][0]["score"],
            "latency_ms": r["latency_ms"], "cost_usd": cost_usd(r["model"], r["input_tokens"], r["output_tokens"]),
            "error": r["error"]}


def main():
    if err := config_error():
        print(f"LLM not configured: {err}")
        return 1
    tickets = json.loads(EVAL_SET.read_text())
    # A few calls in parallel on paid APIs; one at a time on Gemini's free tier, whose per-minute quota is small.
    workers = int(os.getenv("EVAL_WORKERS", "1" if provider() == "gemini" else "4"))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(run_one, tickets))

    # Calls that failed (quota, network) are not model mistakes: report them, don't score them.
    errored = [r for r in rows if r["error"]]
    rows = [r for r in rows if not r["error"]]
    metrics = score(rows)
    metrics["n_errors"] = len(errored)
    failures = []
    for r in rows:
        diffs = {}
        for field, gkey in (("module", "module"), ("priority", "priority"), ("decision", "expected_decision")):
            if r["got"][field] != r["gold"][gkey]:
                diffs[field] = {"expected": r["gold"][gkey], "got": r["got"][field]}
        if r["gold"]["kb_article_id"] and r["gold"]["kb_article_id"] not in r["got"]["kb_article_ids"]:
            diffs["citation"] = {"expected": r["gold"]["kb_article_id"], "got": r["got"]["kb_article_ids"]}
        if diffs:
            failures.append({"id": r["id"], "subject": r["subject"], "diffs": diffs,
                             "escalation_reason": r["got"]["escalation_reason"]})

    result = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "model": model_name(),
        "metrics": metrics,
        "confusion_module": confusion([(r["gold"]["module"], r["got"]["module"]) for r in rows], MODULES),
        "confusion_decision": confusion([(r["gold"]["expected_decision"], r["got"]["decision"]) for r in rows], DECISIONS),
        "failures": failures,
        "errors": [{"id": r["id"], "error": r["error"]} for r in errored],
        "rows": rows,
    }

    print(f"Model: {result['model']}  |  {metrics['n']} tickets")
    for k, v in metrics.items():
        print(f"  {k:22s} {v}")
    print_matrix("Module", result["confusion_module"])
    print_matrix("Decision", result["confusion_decision"])
    print(f"\nFailures ({len(failures)}):")
    for f in failures:
        print(f"  {f['id']} {f['subject'][:40]:40s} " + "; ".join(f"{k}: expected {d['expected']} got {d['got']}" for k, d in f["diffs"].items()))

    if errored:
        print(f"\nWARNING: {len(errored)} ticket(s) failed to call the LLM and were excluded from the scores:")
        for r in errored:
            print(f"  {r['id']}: {r['error']}")

    OUT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for path in (OUT_DIR / "latest.json", OUT_DIR / f"run-{stamp}.json"):
        path.write_text(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"\nWrote {OUT_DIR / 'latest.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
