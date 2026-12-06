export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Module = "MM" | "SD" | "FI" | "PP" | "BASIS" | "UNKNOWN";
export type Priority = "P1" | "P2" | "P3" | "P4";
export type Decision = "suggest_fix" | "need_more_info" | "escalate_l2";
export type ReviewAction = "approve" | "edit" | "reject";

export const MODULES: Module[] = ["MM", "SD", "FI", "PP", "BASIS", "UNKNOWN"];
export const PRIORITIES: Priority[] = ["P1", "P2", "P3", "P4"];
export const DECISIONS: Decision[] = ["suggest_fix", "need_more_info", "escalate_l2"];

export interface TriageOutput {
  module: Module;
  priority: Priority;
  priority_reason: string;
  category: string;
  root_cause_hypothesis: string;
  missing_information: string[];
  resolution_steps: { step: string; tcode: string | null }[];
  kb_article_ids: string[];
  confidence: number;
  decision: Decision;
  escalation_reason: string | null;
  user_reply_draft: string;
}

export interface Review {
  id: number;
  action: ReviewAction;
  edited_output: TriageOutput | null;
  reviewer_note: string | null;
  created_at: string;
}

export interface TriageResult {
  id: number;
  output: TriageOutput;
  model: string;
  latency_ms: number;
  retrieved_kb_ids: string[];
  retrieval_top_score: number;
  example_ticket_ids: number[];
  created_at: string;
  reviews: Review[];
}

export interface TicketSummary {
  id: number;
  subject: string;
  reporter_role: string;
  created_at: string;
  module: Module | null;
  priority: Priority | null;
  decision: Decision | null;
  triage_status: "new" | "triaged";
  review_status: ReviewAction | "pending" | null;
}

export interface KbArticle {
  id: string;
  module: Module;
  title: string;
  typical_priority: Priority;
  keywords: string[];
  body?: string;
}

export interface TicketDetail {
  ticket: { id: number; subject: string; body: string; reporter_role: string; created_at: string };
  triage: TriageResult | null;
  kb_articles: KbArticle[];
  example_tickets: { id: number; subject: string }[];
  history: TriageResult[];
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
    cache: "no-store",
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {}
    throw new Error(`${res.status}: ${detail}`);
  }
  return res.json() as Promise<T>;
}

export function formatDate(iso: string) {
  return new Date(iso).toLocaleString("en-GB", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
}
