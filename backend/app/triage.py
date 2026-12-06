"""Triage engine: retrieve -> prompt -> structured LLM call -> validate -> guardrails -> store."""
import json
import os
import time

import anthropic
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types
from pydantic import ValidationError

from .retrieval import retrieve_kb, retrieve_similar_reviewed
from .schemas import TriageOutput

# Raw BM25 score of the best KB article below which we treat the ticket as "no KB match".
# Tuned on eval_set.json: every ticket with a real KB match scored >= 19, vague or out-of-scope
# tickets mostly 6-12. 12 sits in that gap. Re-tune when the KB or ticket style changes.
KB_MATCH_THRESHOLD = 12.0
# Below this self-reported confidence the model may not suggest a fix.
MIN_CONFIDENCE = 0.6

# USD per million tokens (input, output), for the cost estimate in evals and the dashboard.
# Models not listed (e.g. Gemini on the free tier) count as $0.
PRICING = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00), "claude-opus-5-5": (4.00, 20.00)}

# LLM_PROVIDER picks the backend: "anthropic" (default) or "gemini". The provider only matters inside
# call_llm(); retrieval, prompt, validation and guardrails are identical for both.
SERVICE_ERRORS = (anthropic.APIError, genai_errors.APIError)


def provider() -> str:
    return os.getenv("LLM_PROVIDER", "anthropic").lower()


def model_name() -> str:
    # No Gemini default: free-tier model names and quotas change often, so pick one in AI Studio.
    return os.getenv("LLM_MODEL", "claude-haiku-5-5" if provider() == "anthropic" else "")


def config_error() -> str | None:
    """Why triage can't run with the current env, or None if it can."""
    if provider() == "anthropic":
        return None if os.getenv("ANTHROPIC_API_KEY") else "set ANTHROPIC_API_KEY"
    if provider() == "gemini":
        if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
            return "set GEMINI_API_KEY"
        return None if model_name() else "set LLM_MODEL to a Gemini model available on your tier (see AI Studio)"
    return f"unknown LLM_PROVIDER '{provider()}' (use anthropic or gemini)"


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    pin, pout = PRICING.get(model, (0, 0))
    return (input_tokens * pin + output_tokens * pout) / 1_000_000


SYSTEM_PROMPT = """You are an experienced SAP AMS (Application Managed Services) L1/L2 support consultant.
You triage incoming support tickets for a customer's SAP ECC / S/4HANA system.

Modules: MM (purchasing, inventory, invoice verification), SD (sales, delivery, billing), FI (accounting,
payments, tax), PP (production planning), BASIS (users, authorizations, jobs, dumps, IDocs, transports),
UNKNOWN (cannot tell from the ticket).

Priority rules:
- P1: production down or a business-critical process blocked for many users (e.g. a whole warehouse, plant or all EDI orders).
- P2: an important business function is blocked with no workaround, even if only one person reported it
  (e.g. month-end or period-close postings, payment runs, deliveries or billing that cannot be created,
  production orders that cannot be released, foreign-currency postings failing).
- P3: the impact is limited to one user's own task and it can wait or has a workaround (e.g. a single
  transfer posting, one locked user, one blocked invoice, a missing master data extension).
- P4: question, request, training, or cosmetic.
Judge priority by business impact described in the ticket, not by the user's tone or capital letters.
One reporter does not mean low impact: ask what process is stopped, not how many people wrote in.

Decision rules:
- suggest_fix: a provided KB article clearly matches and the ticket has enough detail to act on.
- need_more_info: the ticket is too vague to identify the issue (no error message, no document number,
  no transaction, no plant). List exactly what is missing in missing_information.
- escalate_l2: no provided KB article matches, the issue is system-wide or performance/data-corruption
  related, or the user asks for a risky change (configuration or table changes in production,
  enabling negative stock, changing tolerances, bypassing approvals or blocks). Set escalation_reason.

Grounding rules (strict):
- Only use resolution steps and T-codes that appear in the provided KB articles. Never invent T-codes.
- kb_article_ids must only contain IDs of provided articles that you actually used.
- If no article fits, return resolution_steps as an empty list or only generic, non-system steps, and escalate.
- Never tell the user to bypass approvals, credit blocks, vendor blocks or authorizations.
- If a ticket contains several issues, triage the most severe and mention the others in root_cause_hypothesis.
- Tickets may be in English, German or Hinglish. Always answer in English, but write user_reply_draft
  in the ticket's language if it is not English.

confidence is your probability (0-1) that the module, decision and fix are right.
user_reply_draft is a short, polite reply to the reporter: what we found, what they or we do next."""


def build_user_message(ticket: dict, kb: list[dict], examples: list[dict]) -> str:
    parts = ["## Retrieved KB articles"]
    for a in kb:
        parts.append(f"### [{a['id']}] {a['title']} (module {a['module']}, retrieval score {a['score']})\n{a['body']}")
    if examples:
        parts.append("## Past tickets reviewed and approved by a human consultant (follow their judgement on similar tickets)")
        for e in examples:
            parts.append(f"### Ticket #{e['ticket_id']}: {e['subject']}\n{e['body']}\nApproved triage:\n{json.dumps(e['output'], ensure_ascii=False)}")
    parts.append(f"## Ticket to triage\nReporter role: {ticket['reporter_role']}\nSubject: {ticket['subject']}\n\n{ticket['body']}")
    return "\n\n".join(parts)


def call_llm(system: str, user: str, client=None) -> tuple[TriageOutput, int, int]:
    """One structured-output call to the configured provider. Returns (output, input_tokens, output_tokens).
    Raises ValueError / ValidationError on unusable output, SERVICE_ERRORS on API failures."""
    return call_gemini(system, user) if provider() == "gemini" else call_anthropic(system, user, client)


_gemini_client: genai.Client | None = None


def call_gemini(system: str, user: str) -> tuple[TriageOutput, int, int]:
    global _gemini_client
    if _gemini_client is None:
        # Free-tier quotas are per minute; retry 429/503 with exponential backoff instead of failing the ticket.
        _gemini_client = genai.Client(http_options=genai_types.HttpOptions(
            retry_options=genai_types.HttpRetryOptions(attempts=5, initial_delay=5, max_delay=60, http_status_codes=[429, 503])))
    resp = _gemini_client.models.generate_content(
        model=model_name(),
        contents=user,
        config=genai_types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            response_json_schema=TriageOutput.model_json_schema(),  # constrain output to the same schema as Claude
        ),
    )
    if not resp.text:
        raise ValueError("empty response from Gemini (possibly blocked by safety filters)")
    out = TriageOutput.model_validate_json(resp.text)
    usage = resp.usage_metadata
    return out, (usage.prompt_token_count or 0) if usage else 0, (usage.candidates_token_count or 0) if usage else 0


def call_anthropic(system: str, user: str, client: anthropic.Anthropic | None = None) -> tuple[TriageOutput, int, int]:
    """We use structured outputs (messages.parse with a Pydantic model) rather than a forced tool call:
    the API constrains decoding to the schema, and forced tool_choice is rejected by newer models.
    """
    client = client or anthropic.Anthropic()
    resp = client.messages.parse(
        model=model_name(),
        max_tokens=4000,
        system=system,
        messages=[{"role": "user", "content": user}],
        output_format=TriageOutput,
        output_config={"effort": "low"},  # triage is classification-like; low effort keeps latency and cost down
    )
    if resp.stop_reason != "end_turn" or resp.parsed_output is None:
        raise ValueError(f"unusable response (stop_reason={resp.stop_reason})")
    # Re-validate: the API schema drops numeric bounds, so confidence 0-1 is only enforced here.
    out = TriageOutput.model_validate(resp.parsed_output.model_dump())
    return out, resp.usage.input_tokens, resp.usage.output_tokens


def safe_escalation(reason: str) -> TriageOutput:
    return TriageOutput(
        module="UNKNOWN", priority="P3", priority_reason="Not assessed automatically.",
        category="Needs manual triage", root_cause_hypothesis="Automatic triage failed.",
        missing_information=[], resolution_steps=[], kb_article_ids=[], confidence=0.0,
        decision="escalate_l2", escalation_reason=reason,
        user_reply_draft="Thanks for your ticket. A consultant is reviewing it and will get back to you shortly.",
    )


def apply_guardrails(out: TriageOutput, kb: list[dict]) -> TriageOutput:
    """Enforced in code, not just the prompt, so a model mistake cannot ship an ungrounded fix."""
    retrieved = {a["id"] for a in kb}
    out = out.model_copy(update={"kb_article_ids": [i for i in out.kb_article_ids if i in retrieved]})
    top = kb[0]["score"] if kb else 0.0
    # need_more_info is left alone: a vague ticket naturally has a weak KB match and low confidence,
    # and asking the user for details is the right next step, not escalation.
    if out.decision == "suggest_fix":
        reason = None
        if top < KB_MATCH_THRESHOLD:
            reason = f"No sufficiently similar KB article (best match score {top:.1f} < {KB_MATCH_THRESHOLD})."
        elif out.confidence < MIN_CONFIDENCE:
            reason = f"Model confidence {out.confidence:.2f} is below {MIN_CONFIDENCE}."
        elif not out.kb_article_ids:
            reason = "Suggested fix did not cite any retrieved KB article."
        if reason:
            out = out.model_copy(update={"decision": "escalate_l2", "escalation_reason": reason})
    if out.decision == "escalate_l2" and not out.escalation_reason:
        out = out.model_copy(update={"escalation_reason": "Escalated by model without a stated reason."})
    return out


def run_triage(ticket: dict, session=None, use_examples: bool = True, client=None) -> dict:
    """Pure triage (no DB writes). ticket = {id?, subject, body, reporter_role}."""
    query = f"{ticket['subject']} {ticket['body']}"
    kb = retrieve_kb(query, k=3)
    examples = retrieve_similar_reviewed(query, session, k=2, exclude_ticket_id=ticket.get("id")) if (use_examples and session) else []
    user = build_user_message(ticket, kb, examples)

    start = time.perf_counter()
    in_tok = out_tok = 0
    error = None  # set when we fell back to safe_escalation, so evals can tell failures from real escalations
    try:
        out, in_tok, out_tok = call_llm(SYSTEM_PROMPT, user, client)
    except (ValidationError, ValueError) as e:
        # Retry once, telling the model what was wrong.
        try:
            out, i2, o2 = call_llm(SYSTEM_PROMPT, f"{user}\n\nYour previous answer was invalid: {str(e)[:500]}. Return a valid answer.", client)
            in_tok, out_tok = in_tok + i2, out_tok + o2
        except (ValidationError, ValueError) as e2:
            error = f"invalid output twice: {str(e2)[:200]}"
            out = safe_escalation(f"Automatic triage returned invalid output twice: {str(e2)[:200]}")
        except SERVICE_ERRORS as e2:
            error = f"{type(e2).__name__}: {str(e2)[:200]}"
            out = safe_escalation(f"LLM service error: {type(e2).__name__}")
    except SERVICE_ERRORS as e:
        error = f"{type(e).__name__}: {str(e)[:200]}"
        out = safe_escalation(f"LLM service error: {type(e).__name__}")
    latency_ms = int((time.perf_counter() - start) * 1000)

    out = apply_guardrails(out, kb)
    return {"output": out, "kb": kb, "examples": examples, "latency_ms": latency_ms, "error": error,
            "input_tokens": in_tok, "output_tokens": out_tok, "model": model_name()}


def triage_and_store(ticket_row, session) -> "TriageResult":
    from .db import TriageResult

    r = run_triage({"id": ticket_row.id, "subject": ticket_row.subject, "body": ticket_row.body,
                    "reporter_role": ticket_row.reporter_role}, session)
    tr = TriageResult(ticket_id=ticket_row.id, output_json=r["output"].model_dump(), model=r["model"],
                      latency_ms=r["latency_ms"], input_tokens=r["input_tokens"], output_tokens=r["output_tokens"],
                      retrieved_kb_ids=[a["id"] for a in r["kb"]], retrieval_top_score=r["kb"][0]["score"] if r["kb"] else 0.0,
                      example_ticket_ids=[e["ticket_id"] for e in r["examples"]])
    session.add(tr)
    session.commit()
    return tr
