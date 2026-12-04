/** Shared by the user study page and its results page (app/user_study/README.md). */

import type { components } from "@/lib/api-schema";

export type StudySystem = components["schemas"]["StudySystem"];
export type StudyResults = components["schemas"]["ResultsOut"];
export type StudySummary = components["schemas"]["StudySummary"];
export type Better = components["schemas"]["StudyChoice"];
export type Trust = components["schemas"]["StudyTrust"];

/** One system's write-up, as a reviewer would read it. */
export type WriteUp = { action: string; photo: string | null; reasoning: string };

/** One benchmark case, built by app/user_study/build_items.py into public/user-study. */
export type StudyItem = {
  id: string;
  facts: {
    product: string;
    price: number;
    reason: string;
    note: string;
    days: number;
    account_days: number;
    orders: number;
    returns: number;
    recent: number;
  };
  photo: string | null;
  responses: Partial<Record<StudySystem, WriteUp>>;
};

export const SYSTEM_NAMES: Record<StudySystem, string> = {
  qwen: "Pipeline · Qwen",
  gpt_oss: "Pipeline · gpt-oss-120b",
  single: "Single prompt · Qwen",
};

export const SYSTEM_DETAIL: Record<StudySystem, string> = {
  qwen: "Policy, photo, recommendation and critic steps, all on Qwen 3.8 27B.",
  gpt_oss: "The same steps with gpt-oss-120b for the text; photos still on Qwen (gpt-oss has no vision).",
  single: "One call replaces the policy, photo and recommendation steps; no critic.",
};

/** How the three systems differ, for the results page. Benchmark figures are from
 * docs/study_materials/benchmark/results (32 synthetic, hand-labelled cases). */
export const SYSTEM_ORDER: StudySystem[] = ["qwen", "gpt_oss", "single"];

export const COMPARISON: { label: string; values: Record<StudySystem, string> }[] = [
  {
    label: "How it works",
    values: {
      qwen: "A pipeline of separate steps: policy check, photo check, recommendation, then an independent critic.",
      gpt_oss: "The same pipeline, step for step. Only the model behind the text steps changes.",
      single: "One model call does the policy check, the photo check and the recommendation together.",
    },
  },
  {
    label: "Model for the text steps",
    values: {
      qwen: "Qwen 3.8 27B, reasoning off",
      gpt_oss: "gpt-oss-120b (OpenAI's open-weight model), low reasoning effort",
      single: "Qwen 3.8 27B, reasoning off",
    },
  },
  {
    label: "Model for the photo",
    values: {
      qwen: "Qwen 3.8 27B",
      gpt_oss: "Qwen 3.8 27B (gpt-oss can't read images, so photos stay on Qwen)",
      single: "Qwen 3.8 27B, inside the same single call",
    },
  },
  {
    label: "Model calls per return",
    values: {
      qwen: "Up to 4: policy, photo, recommendation, critic",
      gpt_oss: "Up to 4: policy, photo (Qwen), recommendation, critic",
      single: "1",
    },
  },
  {
    label: "Policy it sees",
    values: {
      qwen: "Fetched through two read-only tools: the policy clauses and the server-computed return window",
      gpt_oss: "Same two read-only tools",
      single: "The whole policy pasted into the prompt; no tools",
    },
  },
  {
    label: "Account-behaviour risk score",
    values: {
      qwen: "Yes: a coded score of five weighted signals feeds the recommendation",
      gpt_oss: "Yes, the same coded score",
      single: "No: the call never sees it",
    },
  },
  {
    label: "Independent critic",
    values: {
      qwen: "Yes: a second call that can only force a case to a person",
      gpt_oss: "Yes, on gpt-oss-120b",
      single: "No",
    },
  },
  {
    label: "Data check and governance gate",
    values: {
      qwen: "Same coded rules for all three: missing evidence goes back to the customer, and only a person can deny",
      gpt_oss: "Same",
      single: "Same",
    },
  },
  {
    label: "Benchmark: route accuracy",
    values: { qwen: "31 of 32 (96.9%)", gpt_oss: "29 of 32 (90.6%)", single: "13 of 15 (86.7%)" },
  },
  {
    label: "Benchmark: unsafe automatic approvals",
    values: {
      qwen: "1: approved the AI-generated damage photo",
      gpt_oss: "3: the AI-generated photo, plus two worn items it wrongly called “unused”",
      single: "0, but it sent 2 returns to a person that could have been approved automatically",
    },
  },
  {
    label: "Benchmark: tokens per AI case",
    values: { qwen: "about 5,400", gpt_oss: "about 5,300", single: "about 2,900 (one call)" },
  },
  {
    label: "Benchmark run",
    values: {
      qwen: "All 32 cases, current code",
      gpt_oss: "All 32 cases, current code",
      single: "15 of 32 cases (free-tier quota), earlier code",
    },
  },
];

export const SYSTEM_COLOR: Record<StudySystem, string> = {
  qwen: "bg-indigo-500",
  gpt_oss: "bg-emerald-500",
  single: "bg-pink-500",
};

export const SESSION_SIZE = 8;

export async function loadItems(): Promise<StudyItem[]> {
  const res = await fetch("/user-study/items.json", { cache: "no-store" });
  if (!res.ok) throw new Error(`items.json: ${res.status}`);
  return ((await res.json()) as { items: StudyItem[] }).items;
}

export const pct = (x: number | null | undefined) => (x === null || x === undefined ? "—" : `${Math.round(x * 100)}%`);
