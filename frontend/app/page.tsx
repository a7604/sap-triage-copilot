"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { DecisionBadge, ErrorBox, ModuleBadge, PriorityBadge, ReviewStatus, Spinner, useLoad } from "@/components/ui";
import { api, formatDate, MODULES, type TicketSummary } from "@/lib/api";

const STATUS_FILTERS = [
  { value: "all", label: "All" },
  { value: "new", label: "Not triaged" },
  { value: "pending", label: "Awaiting review" },
  { value: "reviewed", label: "Reviewed" },
] as const;

function matchesStatus(t: TicketSummary, f: string) {
  if (f === "new") return t.triage_status === "new";
  if (f === "pending") return t.review_status === "pending";
  if (f === "reviewed") return t.review_status !== null && t.review_status !== "pending";
  return true;
}

export default function Inbox() {
  const router = useRouter();
  const { data, error, reload } = useLoad(() => api<TicketSummary[]>("/api/tickets"));
  const [module, setModule] = useState("all");
  const [status, setStatus] = useState("all");
  const [showForm, setShowForm] = useState(false);

  const rows = (data ?? []).filter((t) => (module === "all" || t.module === module) && matchesStatus(t, status));

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <h1 className="text-lg font-semibold">Ticket inbox</h1>
        {data && <span className="text-sm text-slate-500">{rows.length} of {data.length}</span>}
        <div className="ml-auto flex flex-wrap items-center gap-2">
          <select aria-label="Filter by module" value={module} onChange={(e) => setModule(e.target.value)} className="rounded-md border border-slate-300 bg-white px-2 py-1.5 text-sm">
            <option value="all">All modules</option>
            {MODULES.map((m) => <option key={m} value={m}>{m}</option>)}
          </select>
          <div className="flex rounded-md border border-slate-300 bg-white p-0.5 text-sm">
            {STATUS_FILTERS.map((f) => (
              <button key={f.value} onClick={() => setStatus(f.value)} className={`rounded px-2.5 py-1 ${status === f.value ? "bg-slate-900 text-white" : "text-slate-600 hover:bg-slate-100"}`}>
                {f.label}
              </button>
            ))}
          </div>
          <button onClick={() => setShowForm((s) => !s)} className="rounded-md bg-indigo-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-indigo-700">
            New ticket
          </button>
        </div>
      </div>

      {showForm && <NewTicketForm onCreated={(id) => router.push(`/tickets/${id}`)} onCancel={() => setShowForm(false)} />}
      {error && <ErrorBox error={`Could not load tickets (${error}). If the backend was idle it may take up to a minute to wake up.`} />}
      {error && <button onClick={reload} className="text-sm text-indigo-700 underline">Retry</button>}
      {!data && !error && <Spinner label="Loading tickets…" />}

      {data && (
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
          <table className="w-full text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-500">
              <tr>
                {["ID", "Subject", "Reporter", "Created", "Module", "Priority", "Decision", "Review"].map((h) => (
                  <th key={h} className="px-3 py-2 font-medium">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {rows.map((t) => (
                <tr key={t.id} onClick={() => router.push(`/tickets/${t.id}`)} className="cursor-pointer hover:bg-indigo-50/40">
                  <td className="px-3 py-2 font-mono text-xs text-slate-500">#{t.id}</td>
                  <td className="max-w-md truncate px-3 py-2 font-medium">
                    <Link href={`/tickets/${t.id}`} onClick={(e) => e.stopPropagation()} className="hover:underline">{t.subject}</Link>
                  </td>
                  <td className="whitespace-nowrap px-3 py-2 text-slate-600">{t.reporter_role}</td>
                  <td className="whitespace-nowrap px-3 py-2 text-xs text-slate-500">{formatDate(t.created_at)}</td>
                  <td className="px-3 py-2"><ModuleBadge m={t.module} /></td>
                  <td className="px-3 py-2"><PriorityBadge p={t.priority} /></td>
                  <td className="px-3 py-2"><DecisionBadge d={t.decision} /></td>
                  <td className="px-3 py-2">{t.triage_status === "new" ? <span className="text-xs text-slate-400">Not triaged</span> : <ReviewStatus s={t.review_status} />}</td>
                </tr>
              ))}
              {rows.length === 0 && (
                <tr><td colSpan={8} className="px-3 py-8 text-center text-slate-500">No tickets match these filters.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

function NewTicketForm({ onCreated, onCancel }: { onCreated: (id: number) => void; onCancel: () => void }) {
  const [form, setForm] = useState({ subject: "", body: "", reporter_role: "" });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const input = "w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500";

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const { id } = await api<{ id: number }>("/api/tickets", { method: "POST", body: JSON.stringify(form) });
      onCreated(id);
    } catch (err) {
      setError((err as Error).message);
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="space-y-3 rounded-lg border border-slate-200 bg-white p-4">
      <div className="grid gap-3 sm:grid-cols-3">
        <label className="sm:col-span-2 text-sm">
          <span className="mb-1 block text-xs font-medium text-slate-600">Subject</span>
          <input required maxLength={300} value={form.subject} onChange={(e) => setForm({ ...form, subject: e.target.value })} className={input} placeholder="MIGO error deficit of stock" />
        </label>
        <label className="text-sm">
          <span className="mb-1 block text-xs font-medium text-slate-600">Reporter role</span>
          <input required maxLength={100} value={form.reporter_role} onChange={(e) => setForm({ ...form, reporter_role: e.target.value })} className={input} placeholder="warehouse clerk" />
        </label>
      </div>
      <label className="block text-sm">
        <span className="mb-1 block text-xs font-medium text-slate-600">Description</span>
        <textarea required maxLength={5000} rows={5} value={form.body} onChange={(e) => setForm({ ...form, body: e.target.value })} className={input} placeholder="Paste the error message, document numbers, plant…" />
      </label>
      {error && <ErrorBox error={error} />}
      <div className="flex gap-2">
        <button disabled={busy} className="rounded-md bg-indigo-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50">{busy ? "Creating…" : "Create ticket"}</button>
        <button type="button" onClick={onCancel} className="rounded-md px-3 py-1.5 text-sm text-slate-600 hover:bg-slate-100">Cancel</button>
      </div>
    </form>
  );
}
