"use client";

import { Card, ErrorBox, Spinner, useLoad } from "@/components/ui";
import { api, formatDate } from "@/lib/api";

interface Matrix { labels: string[]; matrix: number[][] }
interface EvalResult {
  run_at: string;
  model: string;
  metrics: Record<string, number | null>;
  confusion_module: Matrix;
  confusion_decision: Matrix;
  failures: { id: string; subject: string; diffs: Record<string, { expected: unknown; got: unknown }>; escalation_reason: string | null }[];
}

const CARDS: [string, string, (v: number) => string][] = [
  ["module_accuracy", "Module accuracy", pct],
  ["decision_accuracy", "Decision accuracy", pct],
  ["escalation_recall", "Escalation recall", pct],
  ["citation_accuracy", "Citation accuracy", pct],
  ["priority_accuracy", "Priority (exact)", pct],
  ["priority_within_one", "Priority (±1 level)", pct],
  ["avg_latency_ms", "Avg latency", (v) => `${(v / 1000).toFixed(1)}s`],
  ["total_cost_usd", "Cost of run", (v) => `$${v.toFixed(3)}`],
];

function pct(v: number) {
  return `${Math.round(v * 100)}%`;
}

export default function Evals() {
  const { data, error } = useLoad(() => api<EvalResult>("/api/evals/latest"));
  if (error) return <ErrorBox error={error} />;
  if (!data) return <Spinner label="Loading eval results…" />;
  const m = data.metrics;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-lg font-semibold">Evaluation</h1>
        <p className="text-sm text-slate-500">
          {m.n} hand-labeled synthetic tickets · {data.model} · run {formatDate(data.run_at)}. Small synthetic set: treat as a regression check, not a benchmark.
        </p>
      </div>
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {CARDS.map(([k, label, fmt]) => (
          <div key={k} className="rounded-lg border border-slate-200 bg-white p-4">
            <div className="text-xs text-slate-500">{label}</div>
            <div className="mt-1 text-2xl font-semibold tabular-nums">{m[k] == null ? "—" : fmt(m[k] as number)}</div>
          </div>
        ))}
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Module confusion (rows expected, columns predicted)"><ConfusionMatrix cm={data.confusion_module} /></Card>
        <Card title="Decision confusion (rows expected, columns predicted)"><ConfusionMatrix cm={data.confusion_decision} /></Card>
      </div>
      <Card title={`Failures (${data.failures.length})`}>
        {data.failures.length === 0 ? <p className="text-sm text-slate-500">No failures.</p> : (
          <table className="w-full text-sm">
            <thead className="text-left text-xs text-slate-500">
              <tr><th className="py-1 pr-3 font-medium">Ticket</th><th className="py-1 pr-3 font-medium">Subject</th><th className="py-1 font-medium">Expected vs got</th></tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {data.failures.map((f) => (
                <tr key={f.id} className="align-top">
                  <td className="py-2 pr-3 font-mono text-xs">{f.id}</td>
                  <td className="py-2 pr-3">{f.subject}</td>
                  <td className="py-2 text-xs">
                    {Object.entries(f.diffs).map(([field, d]) => (
                      <div key={field}><span className="text-slate-500">{field}:</span> expected <b>{JSON.stringify(d.expected)}</b>, got <b className="text-red-700">{JSON.stringify(d.got)}</b></div>
                    ))}
                    {f.escalation_reason && <div className="text-slate-400">reason: {f.escalation_reason}</div>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  );
}

function ConfusionMatrix({ cm }: { cm: Matrix }) {
  const max = Math.max(1, ...cm.matrix.flat());
  const short = (l: string) => l.replace("_", " ").replace("need more info", "more info").replace("suggest fix", "fix").replace("escalate l2", "escalate");
  return (
    <div className="overflow-x-auto">
      <table className="text-xs tabular-nums">
        <thead>
          <tr><th />{cm.labels.map((l) => <th key={l} className="px-2 py-1 font-medium text-slate-500">{short(l)}</th>)}</tr>
        </thead>
        <tbody>
          {cm.labels.map((row, i) => (
            <tr key={row}>
              <th className="pr-2 text-right font-medium text-slate-500">{short(row)}</th>
              {cm.matrix[i].map((v, j) => (
                <td key={j} className={`h-9 w-12 border border-white text-center ${i === j ? "text-emerald-950" : v ? "text-red-950" : "text-slate-300"}`}
                  style={{ background: v ? (i === j ? `rgba(16,185,129,${0.15 + 0.6 * (v / max)})` : `rgba(239,68,68,${0.15 + 0.6 * (v / max)})`) : "#f8fafc" }}>
                  {v}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
