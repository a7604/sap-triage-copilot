"use client";

import { Card, ErrorBox, Spinner, useLoad } from "@/components/ui";
import { api } from "@/lib/api";

interface Metrics {
  tickets_triaged: number;
  triage_runs: number;
  triaged_per_day: { date: string; count: number }[];
  reviewed: number;
  acceptance_rate: number;
  edit_rate: number;
  reject_rate: number;
  by_module: { module: string; tickets: number; reviewed: number; approved: number; acceptance_rate: number | null }[];
  decision_mix: Record<"suggest_fix" | "need_more_info" | "escalate_l2", number>;
  minutes_saved_per_approval: number;
  estimated_hours_saved: number;
  avg_latency_ms: number;
  total_cost_usd: number;
  top_rejection_reasons: { reason: string; count: number }[];
}

const pct = (v: number) => `${Math.round(v * 100)}%`;

// Plain CSS bars: three small charts don't justify a charting dependency.
function Bars({ items, color = "bg-indigo-500" }: { items: { label: string; value: number; display?: string }[]; color?: string }) {
  const max = Math.max(1, ...items.map((i) => i.value));
  return (
    <div className="space-y-1.5">
      {items.map((i) => (
        <div key={i.label} className="flex items-center gap-2 text-xs">
          <span className="w-28 shrink-0 truncate text-slate-600">{i.label}</span>
          <div className="h-4 flex-1 rounded-sm bg-slate-100"><div className={`h-full rounded-sm ${color}`} style={{ width: `${(i.value / max) * 100}%` }} /></div>
          <span className="w-12 text-right tabular-nums text-slate-700">{i.display ?? i.value}</span>
        </div>
      ))}
    </div>
  );
}

export default function Dashboard() {
  const { data: m, error } = useLoad(() => api<Metrics>("/api/metrics"));
  if (error) return <ErrorBox error={error} />;
  if (!m) return <Spinner label="Loading metrics…" />;

  const stats = [
    ["Tickets triaged", String(m.tickets_triaged)],
    ["Reviewed by consultants", String(m.reviewed)],
    ["Accepted without edits", m.reviewed ? pct(m.acceptance_rate) : "—"],
    ["Edited / rejected", m.reviewed ? `${pct(m.edit_rate)} / ${pct(m.reject_rate)}` : "—"],
    ["Est. consultant time saved", `${m.estimated_hours_saved} h`],
    ["Avg triage latency", `${(m.avg_latency_ms / 1000).toFixed(1)}s`],
    ["LLM cost so far", `$${m.total_cost_usd.toFixed(3)}`],
    ["Triage runs", String(m.triage_runs)],
  ];
  const mix = m.decision_mix;

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Operations dashboard</h1>
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {stats.map(([label, value]) => (
          <div key={label} className="rounded-lg border border-slate-200 bg-white p-4">
            <div className="text-xs text-slate-500">{label}</div>
            <div className="mt-1 text-2xl font-semibold tabular-nums">{value}</div>
          </div>
        ))}
      </div>
      <p className="text-xs text-slate-500">
        Time saved assumes {m.minutes_saved_per_approval} minutes of consultant triage per ticket approved without edits. Edited and rejected tickets are counted as zero savings.
      </p>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Decision mix">
          <Bars items={[
            { label: "Suggest fix", value: mix.suggest_fix },
            { label: "Need more info", value: mix.need_more_info },
            { label: "Escalate to L2", value: mix.escalate_l2 },
          ]} />
        </Card>
        <Card title="Triaged per day">
          {m.triaged_per_day.length ? <Bars items={m.triaged_per_day.map((d) => ({ label: d.date, value: d.count }))} color="bg-slate-500" /> : <p className="text-sm text-slate-500">No data yet.</p>}
        </Card>
        <Card title="By module">
          <table className="w-full text-sm">
            <thead className="text-left text-xs text-slate-500"><tr><th className="py-1 font-medium">Module</th><th className="font-medium">Tickets</th><th className="font-medium">Reviewed</th><th className="font-medium">Acceptance</th></tr></thead>
            <tbody className="divide-y divide-slate-100 tabular-nums">
              {m.by_module.map((r) => (
                <tr key={r.module}><td className="py-1.5 font-mono text-xs">{r.module}</td><td>{r.tickets}</td><td>{r.reviewed}</td><td>{r.acceptance_rate == null ? "—" : pct(r.acceptance_rate)}</td></tr>
              ))}
            </tbody>
          </table>
        </Card>
        <Card title="Top rejection reasons">
          {m.top_rejection_reasons.length ? (
            <ul className="space-y-1 text-sm">{m.top_rejection_reasons.map((r) => <li key={r.reason} className="flex justify-between gap-3"><span>{r.reason}</span><span className="tabular-nums text-slate-500">{r.count}</span></li>)}</ul>
          ) : <p className="text-sm text-slate-500">No rejections yet.</p>}
        </Card>
      </div>
    </div>
  );
}
