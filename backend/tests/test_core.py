import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app import triage
from app.main import app
from app.retrieval import retrieve_kb
from app.schemas import TriageOutput


def make_output(**kw) -> TriageOutput:
    base = dict(module="MM", priority="P3", priority_reason="single user", category="Deficit of stock",
                root_cause_hypothesis="GR not posted", missing_information=[],
                resolution_steps=[{"step": "Check stock", "tcode": "MMBE"}], kb_article_ids=["MM-002"],
                confidence=0.9, decision="suggest_fix", escalation_reason=None, user_reply_draft="Hi")
    return TriageOutput(**{**base, **kw})


# --- schema ---

def test_schema_accepts_valid():
    assert make_output().resolution_steps[0].tcode == "MMBE"


@pytest.mark.parametrize("bad", [{"module": "HR"}, {"priority": "P0"}, {"confidence": 1.5}, {"decision": "fix"}])
def test_schema_rejects_invalid(bad):
    with pytest.raises(ValidationError):
        make_output(**bad)


# --- retrieval ---

def test_deficit_ticket_retrieves_mm_deficit_article():
    ids = [a["id"] for a in retrieve_kb("cant issue material, error deficit of stock unrestricted use", k=3)]
    assert "MM-002" in ids


def test_tcode_tokens_match():
    assert retrieve_kb("order stuck in VKM1 credit limit exceeded")[0]["id"] == "SD-001"


# --- guardrails ---

def kb(score):
    return [{"id": "MM-002", "score": score}, {"id": "MM-001", "score": 1.0}]


def test_guardrail_low_retrieval_forces_escalation():
    out = triage.apply_guardrails(make_output(), kb(3.0))
    assert out.decision == "escalate_l2" and "KB" in out.escalation_reason


def test_guardrail_low_confidence_forces_escalation():
    out = triage.apply_guardrails(make_output(confidence=0.4), kb(30.0))
    assert out.decision == "escalate_l2"


def test_guardrail_drops_unretrieved_citations():
    out = triage.apply_guardrails(make_output(kb_article_ids=["MM-002", "FI-999"]), kb(30.0))
    assert out.kb_article_ids == ["MM-002"] and out.decision == "suggest_fix"


def test_guardrail_keeps_need_more_info():
    out = triage.apply_guardrails(make_output(decision="need_more_info", confidence=0.3, kb_article_ids=[]), kb(2.0))
    assert out.decision == "need_more_info"


# --- LLM failure handling ---

TICKET = {"subject": "deficit", "body": "Deficit of SL Unrestricted-use on goods issue MIGO", "reporter_role": "clerk"}


def test_retry_once_then_succeed(monkeypatch):
    calls = []

    def fake(system, user, client=None):
        calls.append(user)
        if len(calls) == 1:
            raise ValueError("bad json")
        return make_output(), 100, 50

    monkeypatch.setattr(triage, "call_llm", fake)
    r = triage.run_triage(TICKET)
    assert len(calls) == 2 and "previous answer was invalid" in calls[1]
    assert r["output"].decision == "suggest_fix" and r["input_tokens"] == 100


def test_two_failures_give_safe_escalation(monkeypatch):
    monkeypatch.setattr(triage, "call_llm", lambda *a, **k: (_ for _ in ()).throw(ValueError("bad")))
    r = triage.run_triage(TICKET)
    assert r["output"].decision == "escalate_l2" and r["output"].confidence == 0.0


# --- API + learning loop ---

def test_learning_loop_end_to_end(monkeypatch):
    prompts = []

    def fake(system, user, client=None):
        prompts.append(user)
        return make_output(module="FI", category="wrong guess"), 10, 10

    monkeypatch.setattr(triage, "call_llm", fake)
    with TestClient(app) as c:
        t1 = c.post("/api/tickets", json={"subject": "Kreditlimit überschritten Auftrag gesperrt",
                                          "body": "Auftrag 12004700 gesperrt wegen Kreditlimit, Kunde hat bezahlt",
                                          "reporter_role": "sales rep"}).json()["id"]
        tr = c.post(f"/api/tickets/{t1}/triage").json()
        assert tr["example_ticket_ids"] == []

        corrected = make_output(module="SD", category="Credit block", kb_article_ids=["SD-001"]).model_dump()
        assert c.post(f"/api/triage-results/{tr['id']}/review",
                      json={"action": "edit", "edited_output": corrected, "reviewer_note": "credit block is SD"}).status_code == 201

        t2 = c.post("/api/tickets", json={"subject": "Auftrag gesperrt Kreditlimit",
                                          "body": "Auftrag 12004999 gesperrt wegen Kreditlimit überschritten",
                                          "reporter_role": "sales rep"}).json()["id"]
        tr2 = c.post(f"/api/tickets/{t2}/triage").json()
        assert tr2["example_ticket_ids"] == [t1]
        assert '"module": "SD"' in prompts[-1] and "approved by a human consultant" in prompts[-1]

        detail = c.get(f"/api/tickets/{t2}").json()
        assert detail["example_tickets"][0]["id"] == t1

        m = c.get("/api/metrics").json()
        assert m["tickets_triaged"] == 2 and m["edit_rate"] == 1.0


def test_reject_requires_reason(monkeypatch):
    monkeypatch.setattr(triage, "call_llm", lambda *a, **k: (make_output(), 1, 1))
    with TestClient(app) as c:
        t = c.post("/api/tickets", json={"subject": "x", "body": "deficit MIGO", "reporter_role": "r"}).json()["id"]
        tr = c.post(f"/api/tickets/{t}/triage").json()
        assert c.post(f"/api/triage-results/{tr['id']}/review", json={"action": "reject"}).status_code == 422
        assert c.post(f"/api/triage-results/{tr['id']}/review", json={"action": "reject", "reviewer_note": "wrong"}).status_code == 201
