"use client";

import { useState } from "react";
import { ErrorBox, ModuleBadge, PriorityBadge, Spinner, useLoad } from "@/components/ui";
import { api, MODULES, type KbArticle } from "@/lib/api";

export default function KnowledgeBase() {
  const { data, error } = useLoad(() => api<KbArticle[]>("/api/kb"));
  const [selected, setSelected] = useState<string | null>(null);
  const article = useLoad(() => (selected ? api<KbArticle>(`/api/kb/${selected}`) : Promise.resolve(null)), [selected]);

  if (error) return <ErrorBox error={error} />;
  if (!data) return <Spinner label="Loading knowledge base…" />;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-lg font-semibold">Known-error knowledge base</h1>
        <p className="text-sm text-slate-500">{data.length} articles. The copilot may only suggest steps and T-codes found here.</p>
      </div>
      <div className="grid gap-4 lg:grid-cols-5">
        <div className="space-y-4 lg:col-span-2">
          {MODULES.filter((m) => data.some((a) => a.module === m)).map((m) => (
            <section key={m} className="rounded-lg border border-slate-200 bg-white">
              <h2 className="flex items-center gap-2 border-b border-slate-100 px-3 py-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                <ModuleBadge m={m} /> {data.filter((a) => a.module === m).length} articles
              </h2>
              <ul className="divide-y divide-slate-100">
                {data.filter((a) => a.module === m).map((a) => (
                  <li key={a.id}>
                    <button onClick={() => setSelected(a.id)} className={`flex w-full items-center gap-2 px-3 py-2 text-left text-sm hover:bg-slate-50 ${selected === a.id ? "bg-indigo-50" : ""}`}>
                      <span className="font-mono text-xs text-slate-500">{a.id}</span>
                      <span className="flex-1">{a.title}</span>
                      <PriorityBadge p={a.typical_priority} />
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
        <div className="lg:col-span-3">
          <div className="sticky top-4 rounded-lg border border-slate-200 bg-white p-5">
            {!selected && <p className="text-sm text-slate-500">Select an article to read it.</p>}
            {selected && !article.data && <Spinner />}
            {article.data && (
              <article>
                <div className="flex items-center gap-2"><span className="font-mono text-xs text-slate-500">{article.data.id}</span><ModuleBadge m={article.data.module} /><PriorityBadge p={article.data.typical_priority} /></div>
                <h2 className="mt-2 text-base font-semibold">{article.data.title}</h2>
                <div className="mt-2 flex flex-wrap gap-1">
                  {article.data.keywords.map((k) => <span key={k} className="rounded bg-slate-100 px-1.5 py-0.5 text-[11px] text-slate-600">{k}</span>)}
                </div>
                <Markdown text={article.data.body ?? ""} />
              </article>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

// The KB only uses "## headings", "- bullets" and "1. steps", so a tiny renderer beats a markdown dependency.
function Markdown({ text }: { text: string }) {
  return (
    <div className="mt-4 space-y-1 text-sm leading-relaxed text-slate-800">
      {text.split("\n").map((line, i) => {
        if (line.startsWith("## ")) return <h3 key={i} className="pt-3 text-xs font-semibold uppercase tracking-wide text-slate-500">{line.slice(3)}</h3>;
        if (/^(- |\d+\. )/.test(line)) return <p key={i} className="pl-4 -indent-3">{line.startsWith("- ") ? "• " + line.slice(2) : line}</p>;
        return line.trim() ? <p key={i}>{line}</p> : null;
      })}
    </div>
  );
}
