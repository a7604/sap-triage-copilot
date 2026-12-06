# SAP Incident Triage Copilot

An AI copilot that triages messy SAP support tickets, grounds every fix in a known-error knowledge base, escalates when it is unsure, and keeps a consultant in control. Every correction a consultant makes is reused on the next similar ticket.

**Live demo:** [sap-triage-copilot.vercel.app](https://sap-triage-copilot.vercel.app) · **Video (2 min):** _TODO: Loom URL_ · All data is synthetic.

> The backend runs on Render's free tier and sleeps when idle. The first request can take 30–60 seconds to wake it up.

---

## The problem

ERP support is expensive, and a large share of L1/L2 work in an SAP AMS team is repetitive triage. Someone reads a vague ticket, works out the module and the urgency, recognises a known error ("posting period not open", "credit block", "IDoc status 51"), finds the right T-codes, and writes the same reply for the hundredth time. It is slow, it depends on who is on shift, and lessons learned stay in people's heads.

## What it does

- **Triages a raw ticket** into module (MM/SD/FI/PP/BASIS), priority (P1–P4 with a reason), category, root-cause hypothesis, numbered fix steps with T-codes, and a draft reply to the user.
- **Grounds its answer** in 30 known-error articles retrieved with BM25, and cites the ones it used. It may not invent T-codes or steps the articles don't support.
- **Escalates instead of guessing.** It returns `need_more_info` for vague tickets and `escalate_l2` for out-of-scope or risky requests (config changes in production, data corruption, system-wide performance). Guardrails in code enforce this.
- **Human in the loop.** A consultant approves, edits or rejects every result, and the full review history is kept.
- **Learns from corrections.** Approved and edited triages are retrieved as examples for similar new tickets, and the UI shows "Informed by N past tickets reviewed by consultants".
- **Measures itself.** It has a labeled eval set with module/priority/decision accuracy, escalation recall, citation accuracy, latency and cost, plus an ops dashboard (acceptance rate, edit/reject rate, decision mix, estimated time saved).

| Ticket triage with cited KB article and fix steps | Escalation on a risky production change |
|---|---|
| ![Ticket view](docs/screenshots/ticket.png) | ![Escalation](docs/screenshots/escalation.png) |
| **Inbox** (including German and Hinglish tickets) | **Eval results** with confusion matrices and every failure listed |
| ![Inbox](docs/screenshots/inbox.png) | ![Evals](docs/screenshots/evals.png) |

## Architecture

```mermaid
flowchart LR
    T[Ticket] --> R1[BM25 over KB<br/>top-3 articles]
    T --> R2[BM25 over reviewed tickets<br/>top-2 examples]
    R1 --> P[Prompt: rules + KB + approved examples]
    R2 --> P
    P --> L[LLM: Gemini or Claude<br/>structured output<br/>Pydantic schema]
    L --> V{Valid?}
    V -- no, retry once --> L
    V -- still no --> E[Safe escalate_l2]
    V -- yes --> G[Guardrails in code<br/>KB score threshold<br/>confidence floor<br/>drop uncited KB ids]
    G --> H[Consultant review<br/>approve / edit / reject]
    H -- approved & edited results --> R2
```

| Layer | Tech |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy 2, Pydantic v2, `rank_bm25` |
| LLM | Gemini (free tier, `google-genai`) or Claude (`anthropic`), chosen by `LLM_PROVIDER` |
| Frontend | Next.js (App Router), TypeScript strict, Tailwind |
| Data | SQLite locally, Neon Postgres in production |
| Hosting | Render (API) + Vercel (UI) |

## Design decisions and tradeoffs

**BM25, not embeddings.** The corpus is 30 articles, and the strongest signals in SAP tickets are exact tokens: T-codes (`MIGO`, `VKM1`), message numbers (`M7021`), and pasted error text ("Deficit of SL Unrestricted-use"). Keyword search matches these exactly, while embeddings tend to blur them. It needs no vector DB and no embedding calls. On the eval set, the correct article is the **top-1 BM25 hit for 21 of 21** tickets that have one. At thousands of articles, or with more free-text tickets, the next step is hybrid search (BM25 + embeddings with reciprocal-rank fusion).

**The provider sits behind one function.** `call_llm()` in `triage.py` is the only code that knows which LLM is used. Retrieval, prompt, validation, guardrails and evals are shared, so switching between Gemini and Claude is one env var, and the eval set tells you which one does better. The demo runs on Gemini's free tier. Free-tier quotas are small, so the client retries 429s with backoff, and the eval runner calls one ticket at a time and reports failed calls separately instead of scoring them as escalations.

**Structured outputs instead of parsing text.** The model returns a JSON object constrained to the `TriageOutput` Pydantic schema (Claude: `messages.parse`; Gemini: `response_json_schema`). It is still validated in code because the API schema can't express numeric bounds such as `0 ≤ confidence ≤ 1`. On a validation failure the engine retries once with the error message, and if that fails it returns a safe `escalate_l2` result. A ticket is never lost and never gets a half-parsed answer.

**Guardrails live in code, not only in the prompt.** Prompts are suggestions; code is a guarantee. After the model answers:
- If the best KB match scores below `KB_MATCH_THRESHOLD` (12.0 raw BM25), the model may not `suggest_fix`. The threshold sits in the gap observed on the eval set: real matches scored ≥ 19, vague or out-of-scope tickets mostly 6–12.
- If confidence is below 0.6, it may not `suggest_fix`.
- If it cites no retrieved article, it may not `suggest_fix`.
- KB ids it cites that were not retrieved are dropped.
- `need_more_info` is left alone. A vague ticket naturally has a weak match, and asking for details is the right next step.

**Human in the loop by default.** In a customer's production SAP system a wrong fix costs more than a slow one. The copilot drafts and a consultant decides. The system never touches SAP. Reviews are also the training signal: edits become few-shot examples, and rejections remove a ticket from the example pool.

**Cost control on a public demo.** It uses a small, fast model (a Gemini Flash/Flash-Lite model on the free tier, or `claude-haiku-5-5` at low effort), since triage is closer to classification than open-ended reasoning. There's a per-IP rate limit on the triage endpoint, and token usage is stored for every call so cost shows up on the dashboard.

## Evaluation

`backend/data/eval_set.json` has 30 hand-labeled tickets, distinct from the demo inbox: 21 that match a KB article, 5 too vague to act on, 4 out-of-scope or risky. They include typos, ALL CAPS, German and Hinglish text, and multi-issue tickets. The eval runs fresh, without reviewed examples, so results are reproducible.

```bash
cd backend && python -m evals.run_evals
```

Model: `gemini-3.5-flash-lite` (free tier), 30 tickets, no failed calls.

| Metric | Result |
|---|---|
| Module accuracy | 97% (29/30) |
| Priority exact | 77–83% across two runs (was 73% before the fix below) |
| Priority within one level | 100% |
| Decision accuracy | 93% (28/30) |
| Escalation recall | 100% (4/4 risky or out-of-scope tickets escalated) |
| Citation accuracy | 100% (cited the correct KB article on 21/21) |
| Avg latency | ~3.8 s per ticket |
| Cost | $0 (free tier) |

Module, decision, escalation and citation results were identical across all three runs.

**What I improved, and by how much.** The first run's priority misses had a pattern: 6 of 8 were tickets I labelled P2 that the model called P3, each time reasoning "single user affected". The prompt said "P3: single user affected, or a workaround exists", so the model counted reporters instead of judging impact. A month-end posting or a payment run is blocked for the business even when one person files the ticket. I rewrote the P2/P3 rules around "what process is stopped", with examples. Priority went from 73% to 83% and then 77% on a rerun. That is a small gain on 30 tickets, about the size of run-to-run noise. The clearer change is that the errors stopped being a one-directional bias and are now scattered in both directions.

**Honest failures.**
- **E09 (credit block, "PLS RELEASE"):** the model escalated because the user asked support to release a credit block, which the KB says support must never do. The better answer is "route to the credit controller (VKM1)". Erring towards escalation is the safe direction, but it is still a miss.
- **E13 (billing document, account determination error):** the model escalated, citing the KB rule that account determination (VKOA) changes need a transport. On review I think **the model is right and my label is wrong**. I kept the label unchanged so the numbers stay comparable, and I note it here.
- **E24 ("error when posting invoice", no details):** the model picked MM, my label says FI. An invoice posting error could be MIRO (MM) or FB60 (FI), so the label itself is ambiguous.

**Limitations.** 30 synthetic tickets is a regression check, not a benchmark. I wrote the labels, the tickets and the KB myself, so the set is easier and cleaner than real customer data. Priority is the most subjective label. The retrieval threshold was tuned on this same set, so it may be optimistic.

## Rollout runbook: piloting with a customer AMS team

This is how I would roll it out with a real AMS team. The main idea: never let it touch end users until the consultants trust it.

1. **Start small.** Pick one or two modules with lots of repeat tickets (usually MM and SD). Take the last few months of closed tickets and turn the most common fixes into KB articles. A senior consultant from the customer checks each article before it goes in.
2. **Shadow mode (first 2 weeks).** The copilot triages every new ticket, but the consultants work exactly like before. They just see its suggestion next to the ticket. Nothing goes to the end user. I would track how often they approve it, how often they edit it, and whether it ever said "suggest fix" when the right call was escalate.
3. **Go / no-go.** Move ahead only if most suggestions get approved (say 70%+) and there are zero unsafe ones. Every week, go through the rejection reasons and fix the KB or the prompt for the ones that keep coming up.
4. **Assisted mode.** Consultants now send the drafted reply after approving or editing it. Compare response time and SLA breaches against the shadow weeks to see if it actually saves time.
5. **Add modules one by one.** Each new module gets its own KB review and its own shadow period. FI period-close and BASIS come last because mistakes there hurt more.
6. **Keep it alive.** A monthly KB review, the dashboard goes to the AMS lead, and rejected tickets become the to-do list for new KB articles.

## What I'd build next with real customer data

- **Connect to their ticket tool** (ServiceNow or Jira) so tickets come in automatically and the triage goes back as a work note. Right now you paste tickets in.
- **Read-only SAP checks.** Instead of guessing "the posting period is probably closed", actually check it in SAP (read-only, with the customer's approval).
- **One KB per customer.** Every client has their own Z-transactions and custom processes, so one shared KB won't be enough.
- **Better language handling.** It already copes with German and Hinglish tickets, but the reply should go back in the user's language.
- **Smarter search once the KB grows.** BM25 is enough for 30 articles. With thousands of articles and old tickets I would add embeddings next to it.

## Built with Claude Code

I built this with Claude Code. I did not just type "build me an app": I gave it a CLAUDE.md with the SAP rules (modules, what P1 vs P3 means, never invent T-codes) and worked through it piece by piece, testing each part before moving on.

Claude Code wrote most of the code. My job was deciding what to build, checking the output, and catching where it was wrong. Two examples:

- **Priority was too low.** The first eval run showed it marking tickets P3 just because only one person reported them, even when a whole process was stopped. I changed the priority rules to "what is blocked", not "how many people complained", and priority accuracy went up.
- **German tickets got escalated for no reason.** When I tested the German tickets, they were going to L2 even though the KB had the exact fix. It turned out the search was dropping letters like "ü". We fixed that and added tests so it doesn't come back.

The eval set was the most useful part. Without it I would not have caught either of these problems.

## Run locally

**Backend** (Python 3.11+):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env        # then set GEMINI_API_KEY and LLM_MODEL (or switch to anthropic)
set -a && source .env && set +a
# list the Gemini models your key can use, then put one in LLM_MODEL (prefer a Flash or Flash-Lite model):
python -c "from google import genai; c = genai.Client(); [print(m.name) for m in c.models.list()]"
python -m app.seed             # loads 50 demo tickets (idempotent)
uvicorn app.main:app --reload  # http://localhost:8000/docs
python -m pytest -q            # 20 tests, LLM mocked, no API calls (also run by GitHub Actions CI)
```

**Frontend** (Node 20+):

```bash
cd frontend
npm install
cp .env.example .env.local     # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev                    # http://localhost:3000
```

## Deployment

| Where | Variable | Value |
|---|---|---|
| Render (backend) | `LLM_PROVIDER` | `gemini` (or `anthropic`) |
| | `GEMINI_API_KEY` | key from Google AI Studio (free tier, no card) |
| | `LLM_MODEL` | a Gemini model your tier allows, e.g. a Flash-Lite model (or `claude-haiku-5-5` with `ANTHROPIC_API_KEY`) |
| | `DATABASE_URL` | Neon connection string (`postgresql://...`; the app adds the psycopg driver) |
| | `FRONTEND_URL` | your Vercel URL, for CORS |
| | `TRIAGE_RATE_LIMIT` | optional, triage calls per IP per hour (default 20) |
| Vercel (frontend) | `NEXT_PUBLIC_API_URL` | your Render URL |

1. Create a Neon project and copy the connection string.
2. On Render: **New > Blueprint**, point it at this repo (uses `render.yaml`), then fill in the env vars above. Tables are created on startup and the seed runs on every start (it skips if tickets exist).
3. On Vercel: import the repo, set **Root Directory** to `frontend`, and set `NEXT_PUBLIC_API_URL`.
4. Set `FRONTEND_URL` on Render to the Vercel URL and redeploy.
5. To show eval results on the live site, run the evals locally and commit `backend/evals/results/latest.json`.
6. Check that no key ever landed in git: `git log -p | grep -E "sk-ant|AIza"` should print nothing.
