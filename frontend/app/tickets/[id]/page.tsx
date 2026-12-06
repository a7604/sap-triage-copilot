"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { Suspense, useState } from "react";
import {
  Card, ConfidenceBar, DecisionBanner, ErrorBox, ModuleBadge, PriorityBadge, ReviewStatus, Spinner, useLoad,
} from "@/components/ui";
import {
  api, DECISIONS, formatDate, MODULES, PRIORITIES, type KbArticle, type Review, type TicketDetail, type TriageOutput, type TriageResult,
} from "@/lib/api";

// useParams reads URL data, which this Next version requires to sit inside a Suspense boundary.
export default function TicketPage() {
  return (
    <Suspense fallback={<Spinner label="Loading ticket" />}>
      <TicketView />
    </Suspense>
  );
}

function TicketView() {
  const { id } = useParams<{ id: string }>();
  const { data, error, reload } = useLoad(() => api<TicketDetail>(`/api/tickets/${id}`), [id]);
  const [running, setRunning] = useState(false);
  const [runError, setRunError] = useState<string | null>(null);

  async function runTriage() {
    setRunning(true);
    setRunError(null);
    try {
      await api<TriageResult>(`/api/tickets/${id}/triage`, { method: "POST" });
      reload();
    } catch (e) {
      setRunError((e as Error).message);
    } finally {
      setRunning(false);
    }
  }

  if (error) return <ErrorBox error={error} />;
  if (!data) return <Spinner label="Loading ticket…" />;
  const { ticket, triage } = data;

  return (
    <div className="space-y-4">
      <Link href="/" className="text-sm text-slate-500 hover:text-slate-900">← Inbox</Link>
      <div className="grid gap-4 lg:grid-cols-5">
        <div className="space-y-4 lg:col-span-2">
          <Card title={`Ticket #${ticket.id}`}>
            <h1 className="text-base font-semibold">{ticket.subject}</h1>
            <div className="mt-1 text-xs text-slate-500">{ticket.reporter_role} · {formatDate(ticket.created_at)}</div>
            <p className="mt-4 whitespace-pre-wrap break-words text-sm leading-relaxed text-slate-800">{ticket.body}</p>
          </Card>
          {data.history.length > 1 && (
            <Card title="Triage runs">
              <ul className="space-y-1 text-xs text-slate-600">
                {data.history.map((h) => (
                  <li key={h.id} className="flex justify-between">
                    <span>Run #{h.id} · {h.output.module} · {h.output.decision}</span>
                    <span>{formatDate(h.created_at)}</span>
                  </li>
                ))}
              </ul>
            </Card>
          )}
        </div>

        <div className="space-y-4 lg:col-span-3">
          <div className="flex items-center gap-3">
            <button onClick={runTriage} disabled={running} className="rounded-md bg-indigo-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50">
              {running ? "Triaging…" : triage ? "Re-run triage" : "Run triage"}
            </button>
            {running && <Spinner label="Retrieving KB articles and asking the model…" />}
            {triage && !running && (
              <span className="text-xs text-slate-500">{triage.model} · {(triage.latency_ms / 1000).toFixed(1)}s · {formatDate(triage.created_at)}</span>
            )}
          </div>
          {runError && <ErrorBox error={runError} />}
          {!triage && !running && <div className="rounded-lg border border-dashed border-slate-300 p-8 text-center text-sm text-slate-500">Not triaged yet.</div>}
          {triage && <TriageView triage={triage} kb={data.kb_articles} examples={data.example_tickets} />}
          {triage && <ReviewPanel triage={triage} onSaved={reload} />}
        </div>
      </div>
    </div>
  );
}

function TriageView({ triage, kb, examples }: { triage: TriageResult; kb: KbArticle[]; examples: TicketDetail["example_tickets"] }) {
  const o = triage.output;
  const cited = new Set(o.kb_article_ids);
  return (
    <Card title="AI triage" right={<ConfidenceBar value={o.confidence} />}>
      <div className="space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <ModuleBadge m={o.module} />
          <PriorityBadge p={o.priority} />
          <span className="text-sm font-medium">{o.category}</span>
        </div>
        <DecisionBanner d={o.decision} reason={o.escalation_reason} />

        {examples.length > 0 && (
          <div className="rounded-md bg-indigo-50 px-3 py-2 text-xs text-indigo-900">
            Informed by {examples.length} past ticket{examples.length > 1 ? "s" : ""} reviewed by consultants:{" "}
            {examples.map((e, i) => (
              <span key={e.id}>{i > 0 && ", "}<Link href={`/tickets/${e.id}`} className="font-medium underline">#{e.id} {e.subject}</Link></span>
            ))}
          </div>
        )}

        <Field label="Priority reason">{o.priority_reason}</Field>
        <Field label="Root cause hypothesis">{o.root_cause_hypothesis}</Field>

        {o.missing_information.length > 0 && (
          <Field label="Missing information">
            <ul className="list-disc space-y-0.5 pl-5">{o.missing_information.map((m, i) => <li key={i}>{m}</li>)}</ul>
          </Field>
        )}

        {o.resolution_steps.length > 0 && (
          <Field label="Resolution steps">
            <ol className="space-y-1.5">
              {o.resolution_steps.map((s, i) => (
                <li key={i} className="flex gap-2">
                  <span className="mt-0.5 grid h-5 w-5 shrink-0 place-items-center rounded-full bg-slate-100 text-[11px] font-medium text-slate-600">{i + 1}</span>
                  <span className="min-w-0 break-words">
                    {s.step}
                    {s.tcode && <code className="ml-1.5 rounded bg-slate-900 px-1.5 py-0.5 font-mono text-[11px] text-white">{s.tcode}</code>}
                  </span>
                </li>
              ))}
            </ol>
          </Field>
        )}

        <Field label="Knowledge base">
          <div className="space-y-1.5">
            {kb.map((a) => <KbItem key={a.id} a={a} cited={cited.has(a.id)} />)}
            <div className="text-[11px] text-slate-400">Retrieved by BM25 · best match score {triage.retrieval_top_score.toFixed(1)}</div>
          </div>
        </Field>

        <Field label="Draft reply to user">
          <ReplyBox text={o.user_reply_draft} />
        </Field>
      </div>
    </Card>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <div className="mb-1 text-xs font-medium text-slate-500">{label}</div>
      <div className="text-sm text-slate-800">{children}</div>
    </div>
  );
}

function KbItem({ a, cited }: { a: KbArticle; cited: boolean }) {
  return (
    <details className={`rounded-md border ${cited ? "border-indigo-200 bg-indigo-50/40" : "border-slate-200"}`}>
      <summary className="flex cursor-pointer items-center gap-2 px-3 py-1.5 text-sm">
        <span className="font-mono text-xs text-slate-500">{a.id}</span>
        <span className="truncate">{a.title}</span>
        <span className={`ml-auto shrink-0 text-[11px] ${cited ? "font-medium text-indigo-700" : "text-slate-400"}`}>{cited ? "Cited" : "Retrieved, not used"}</span>
      </summary>
      <pre className="max-h-80 overflow-auto whitespace-pre-wrap border-t border-slate-100 px-3 py-2 font-sans text-xs leading-relaxed text-slate-700">{a.body}</pre>
    </details>
  );
}

function ReplyBox({ text }: { text: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <div className="relative rounded-md border border-slate-200 bg-slate-50 p-3 pr-16">
      <p className="whitespace-pre-wrap text-sm">{text}</p>
      <button
        onClick={() => navigator.clipboard.writeText(text).then(() => { setCopied(true); setTimeout(() => setCopied(false), 1500); })}
        className="absolute right-2 top-2 rounded border border-slate-300 bg-white px-2 py-0.5 text-xs text-slate-600 hover:bg-slate-100"
      >
        {copied ? "Copied" : "Copy"}
      </button>
    </div>
  );
}

// ---------- Human-in-the-loop review ----------

function ReviewPanel({ triage, onSaved }: { triage: TriageResult; onSaved: () => void }) {
  const [mode, setMode] = useState<"idle" | "edit" | "reject">("idle");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [note, setNote] = useState("");
  const [draft, setDraft] = useState<TriageOutput>(triage.output);

  async function submit(action: Review["action"]) {
    setBusy(true);
    setError(null);
    try {
      await api(`/api/triage-results/${triage.id}/review`, {
        method: "POST",
        body: JSON.stringify({ action, reviewer_note: note.trim() || null, edited_output: action === "edit" ? draft : null }),
      });
      setMode("idle");
      setNote("");
      onSaved();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const btn = "rounded-md px-3 py-1.5 text-sm font-medium disabled:opacity-50";
  const input = "w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500";
  const last = triage.reviews.at(-1);

  return (
    <Card title="Consultant review" right={last && <ReviewStatus s={last.action} />}>
      <div className="space-y-3">
        {mode === "idle" && (
          <div className="flex flex-wrap gap-2">
            <button disabled={busy} onClick={() => submit("approve")} className={`${btn} bg-emerald-600 text-white hover:bg-emerald-700`}>Approve</button>
            <button disabled={busy} onClick={() => { setDraft(last?.edited_output ?? triage.output); setMode("edit"); }} className={`${btn} border border-slate-300 bg-white hover:bg-slate-50`}>Edit</button>
            <button disabled={busy} onClick={() => setMode("reject")} className={`${btn} border border-red-300 bg-white text-red-700 hover:bg-red-50`}>Reject</button>
          </div>
        )}

        {mode === "reject" && (
          <div className="space-y-2">
            <label className="block text-xs font-medium text-slate-600">Reason for rejection (required)
              <input autoFocus value={note} onChange={(e) => setNote(e.target.value)} className={`${input} mt-1`} placeholder="e.g. Wrong module: this is a credit block (SD)" />
            </label>
            <div className="flex gap-2">
              <button disabled={busy || !note.trim()} onClick={() => submit("reject")} className={`${btn} bg-red-600 text-white hover:bg-red-700`}>Reject</button>
              <button onClick={() => setMode("idle")} className={`${btn} text-slate-600 hover:bg-slate-100`}>Cancel</button>
            </div>
          </div>
        )}

        {mode === "edit" && (
          <div className="space-y-3">
            <div className="grid grid-cols-3 gap-2">
              <label className="text-xs font-medium text-slate-600">Module
                <select value={draft.module} onChange={(e) => setDraft({ ...draft, module: e.target.value as TriageOutput["module"] })} className={`${input} mt-1`}>
                  {MODULES.map((m) => <option key={m}>{m}</option>)}
                </select>
              </label>
              <label className="text-xs font-medium text-slate-600">Priority
                <select value={draft.priority} onChange={(e) => setDraft({ ...draft, priority: e.target.value as TriageOutput["priority"] })} className={`${input} mt-1`}>
                  {PRIORITIES.map((p) => <option key={p}>{p}</option>)}
                </select>
              </label>
              <label className="text-xs font-medium text-slate-600">Decision
                <select value={draft.decision} onChange={(e) => setDraft({ ...draft, decision: e.target.value as TriageOutput["decision"] })} className={`${input} mt-1`}>
                  {DECISIONS.map((d) => <option key={d}>{d}</option>)}
                </select>
              </label>
            </div>
            <label className="block text-xs font-medium text-slate-600">Category
              <input value={draft.category} onChange={(e) => setDraft({ ...draft, category: e.target.value })} className={`${input} mt-1`} />
            </label>
            <label className="block text-xs font-medium text-slate-600">Root cause
              <textarea rows={2} value={draft.root_cause_hypothesis} onChange={(e) => setDraft({ ...draft, root_cause_hypothesis: e.target.value })} className={`${input} mt-1`} />
            </label>
            <div className="text-xs font-medium text-slate-600">Resolution steps</div>
            {draft.resolution_steps.map((s, i) => (
              <div key={i} className="flex gap-2">
                <input aria-label={`Step ${i + 1}`} value={s.step} onChange={(e) => setDraft({ ...draft, resolution_steps: draft.resolution_steps.map((x, j) => (j === i ? { ...x, step: e.target.value } : x)) })} className={input} />
                <input aria-label={`T-code ${i + 1}`} value={s.tcode ?? ""} placeholder="T-code" onChange={(e) => setDraft({ ...draft, resolution_steps: draft.resolution_steps.map((x, j) => (j === i ? { ...x, tcode: e.target.value || null } : x)) })} className={`${input} w-28 font-mono`} />
                <button aria-label={`Remove step ${i + 1}`} onClick={() => setDraft({ ...draft, resolution_steps: draft.resolution_steps.filter((_, j) => j !== i) })} className="px-2 text-slate-400 hover:text-red-600">×</button>
              </div>
            ))}
            <button onClick={() => setDraft({ ...draft, resolution_steps: [...draft.resolution_steps, { step: "", tcode: null }] })} className="text-xs text-indigo-700 hover:underline">+ Add step</button>
            <label className="block text-xs font-medium text-slate-600">Reply to user
              <textarea rows={3} value={draft.user_reply_draft} onChange={(e) => setDraft({ ...draft, user_reply_draft: e.target.value })} className={`${input} mt-1`} />
            </label>
            <label className="block text-xs font-medium text-slate-600">Note (optional)
              <input value={note} onChange={(e) => setNote(e.target.value)} className={`${input} mt-1`} placeholder="What did the AI get wrong?" />
            </label>
            <div className="flex gap-2">
              <button disabled={busy} onClick={() => submit("edit")} className={`${btn} bg-indigo-600 text-white hover:bg-indigo-700`}>Save edited triage</button>
              <button onClick={() => setMode("idle")} className={`${btn} text-slate-600 hover:bg-slate-100`}>Cancel</button>
            </div>
          </div>
        )}

        {error && <ErrorBox error={error} />}

        {triage.reviews.length > 0 && (
          <ul className="divide-y divide-slate-100 border-t border-slate-100 pt-2 text-xs">
            {[...triage.reviews].reverse().map((r) => (
              <li key={r.id} className="flex gap-3 py-1.5">
                <ReviewStatus s={r.action} />
                <span className="flex-1 text-slate-600">
                  {r.reviewer_note}
                  {r.edited_output && <span className="text-slate-400"> (now {r.edited_output.module} · {r.edited_output.priority} · {r.edited_output.decision})</span>}
                </span>
                <span className="text-slate-400">{formatDate(r.created_at)}</span>
              </li>
            ))}
          </ul>
        )}
        <p className="text-[11px] text-slate-400">Approved and edited triages are reused as examples when similar tickets come in.</p>
      </div>
    </Card>
  );
}
