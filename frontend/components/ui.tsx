"use client";

import { useEffect, useState } from "react";
import type { Decision, Priority, ReviewAction } from "@/lib/api";

const PRIORITY_STYLE: Record<Priority, string> = {
  P1: "bg-red-600 text-white",
  P2: "bg-orange-100 text-orange-800 ring-1 ring-orange-300",
  P3: "bg-slate-100 text-slate-700 ring-1 ring-slate-300",
  P4: "bg-slate-50 text-slate-500 ring-1 ring-slate-200",
};

const DECISION_STYLE: Record<Decision, { label: string; badge: string; banner: string }> = {
  suggest_fix: { label: "Suggest fix", badge: "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200", banner: "border-emerald-300 bg-emerald-50 text-emerald-900" },
  need_more_info: { label: "Need more info", badge: "bg-amber-50 text-amber-800 ring-1 ring-amber-200", banner: "border-amber-300 bg-amber-50 text-amber-900" },
  escalate_l2: { label: "Escalate to L2", badge: "bg-red-50 text-red-700 ring-1 ring-red-200", banner: "border-red-300 bg-red-50 text-red-900" },
};

const REVIEW_STYLE: Record<ReviewAction | "pending", string> = {
  approve: "text-emerald-700",
  edit: "text-indigo-700",
  reject: "text-red-700",
  pending: "text-slate-500",
};

const pill = "inline-flex items-center rounded px-1.5 py-0.5 text-xs font-medium whitespace-nowrap";

export function PriorityBadge({ p }: { p: Priority | null }) {
  return p ? <span className={`${pill} ${PRIORITY_STYLE[p]}`}>{p}</span> : <span className="text-slate-300">—</span>;
}

export function ModuleBadge({ m }: { m: string | null }) {
  return m ? <span className={`${pill} bg-indigo-50 font-mono text-indigo-700 ring-1 ring-indigo-200`}>{m}</span> : <span className="text-slate-300">—</span>;
}

export function DecisionBadge({ d }: { d: Decision | null }) {
  return d ? <span className={`${pill} ${DECISION_STYLE[d].badge}`}>{DECISION_STYLE[d].label}</span> : <span className="text-slate-300">—</span>;
}

export function ReviewStatus({ s }: { s: ReviewAction | "pending" | null }) {
  if (!s) return <span className="text-slate-300">—</span>;
  const label = { approve: "Approved", edit: "Edited", reject: "Rejected", pending: "Awaiting review" }[s];
  return <span className={`text-xs font-medium ${REVIEW_STYLE[s]}`}>{label}</span>;
}

export function DecisionBanner({ d, reason }: { d: Decision; reason: string | null }) {
  const s = DECISION_STYLE[d];
  return (
    <div className={`rounded-md border-l-4 px-4 py-3 ${s.banner}`}>
      <div className="text-sm font-semibold">{s.label}</div>
      {reason && <div className="mt-0.5 text-sm">{reason}</div>}
    </div>
  );
}

export function ConfidenceBar({ value }: { value: number }) {
  const pct = Math.round(value * 100);
  const color = value >= 0.8 ? "bg-emerald-500" : value >= 0.6 ? "bg-amber-500" : "bg-red-500";
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-32 overflow-hidden rounded-full bg-slate-200" role="meter" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label="Confidence">
        <div className={`h-full ${color}`} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-xs tabular-nums text-slate-600">{pct}%</span>
    </div>
  );
}

export function Card({ title, children, right }: { title?: string; children: React.ReactNode; right?: React.ReactNode }) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white">
      {title && (
        <div className="flex items-center justify-between border-b border-slate-100 px-4 py-2.5">
          <h2 className="text-xs font-semibold uppercase tracking-wide text-slate-500">{title}</h2>
          {right}
        </div>
      )}
      <div className="p-4">{children}</div>
    </section>
  );
}

export function ErrorBox({ error }: { error: string }) {
  return <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800">{error}</div>;
}

export function Spinner({ label }: { label?: string }) {
  return (
    <div className="flex items-center gap-2 text-sm text-slate-500">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-indigo-600" />
      {label}
    </div>
  );
}

/** Fetch-on-mount helper with loading/error state; `reload` refetches. */
export function useLoad<T>(fn: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tick, setTick] = useState(0);
  useEffect(() => {
    let alive = true;
    fn().then(
      (d) => alive && (setData(d), setError(null)),
      (e: Error) => alive && setError(e.message),
    );
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick]);
  return { data, error, reload: () => setTick((t) => t + 1), setData };
}
