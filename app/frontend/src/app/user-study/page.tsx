"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { ErrorNotice, LoadingRows, PageHeader } from "@/components/ui";
import { api, errorMessage, formatMoney } from "@/lib/api";

import {
  loadItems,
  SESSION_SIZE,
  type Better,
  type StudyItem,
  type StudySystem,
  type Trust,
  type WriteUp,
} from "./study";

// Anonymous: a random id this browser keeps, and the cases it has already answered.
const PARTICIPANT_KEY = "returnguard.user-study.participant";
const SEEN_KEY = "returnguard.user-study.seen";

type Trial = { item: StudyItem; a: StudySystem; b: StudySystem };

function shuffle<T>(xs: T[]): T[] {
  const out = [...xs];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j]!, out[i]!];
  }
  return out;
}

/** Up to SESSION_SIZE unseen cases, each with a random pair of systems in random order. */
function plan(items: StudyItem[], seen: Set<string>): Trial[] {
  return shuffle(items.filter((i) => !seen.has(i.id)))
    .slice(0, SESSION_SIZE)
    .map((item) => {
      const [a, b] = shuffle(Object.keys(item.responses) as StudySystem[]);
      return { item, a: a!, b: b! };
    });
}

function readSeen(): Set<string> {
  try {
    return new Set(JSON.parse(localStorage.getItem(SEEN_KEY) ?? "[]") as string[]);
  } catch {
    return new Set();
  }
}

function participantId(): string {
  let id = localStorage.getItem(PARTICIPANT_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(PARTICIPANT_KEY, id);
  }
  return id;
}

export default function UserStudyPage() {
  const [items, setItems] = useState<StudyItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [trials, setTrials] = useState<Trial[] | null>(null);
  const [index, setIndex] = useState(0);
  const [seenCount, setSeenCount] = useState(0);

  useEffect(() => {
    let cancelled = false;
    loadItems()
      .then((xs) => {
        if (cancelled) return;
        setItems(xs);
        setSeenCount(readSeen().size);
      })
      .catch(() => !cancelled && setError("We couldn't load the study. Please try again in a moment."));
    return () => {
      cancelled = true;
    };
  }, []);

  function start() {
    if (!items) return;
    setTrials(plan(items, readSeen()));
    setIndex(0);
  }

  function answered(caseId: string) {
    const seen = readSeen();
    seen.add(caseId);
    localStorage.setItem(SEEN_KEY, JSON.stringify([...seen]));
    setSeenCount(seen.size);
    setIndex((i) => i + 1);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  const remaining = items ? items.length - seenCount : 0;

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        eyebrow={<span className="badge badge-violet">User study</span>}
        title="Which write-up would you rather have?"
        subtitle="Two AI systems reviewed the same return request. Pick the write-up that would help you decide it better."
        actions={
          <Link href="/user-study/results" className="btn btn-secondary">
            See results
          </Link>
        }
      />
      {error ? <ErrorNotice>{error}</ErrorNotice> : null}
      {!items && !error ? <LoadingRows rows={4} label="Loading the study" /> : null}
      {items && !trials ? <Intro remaining={remaining} answered={seenCount} onStart={start} /> : null}
      {trials && index < trials.length ? (
        <TrialView key={trials[index]!.item.id} trial={trials[index]!} position={index + 1} total={trials.length} onDone={answered} />
      ) : null}
      {trials && index >= trials.length ? (
        <Finished answeredNow={trials.length} remaining={remaining} onMore={start} />
      ) : null}
    </div>
  );
}

function Intro({ remaining, answered, onStart }: { remaining: number; answered: number; onStart: () => void }) {
  const next = Math.min(SESSION_SIZE, remaining);
  return (
    <div className="card card-pad flex max-w-3xl flex-col gap-4">
      <p className="muted text-sm leading-relaxed">
        You&apos;ll see {next} return requests from an online shop, each with the customer&apos;s note, their account history
        and, where there is one, their photo. Two AI write-ups, <strong>Response A</strong> and <strong>Response B</strong>,
        each recommend what to do. Imagine you are the person who has to decide the return.
      </p>
      <ul className="muted list-disc space-y-1 pl-5 text-sm">
        <li>Pick the better response, or say they are about the same or both bad.</li>
        <li>Say which one you would trust enough to act on.</li>
        <li>Add a comment if something is missing, wrong or misleading (optional).</li>
      </ul>
      <p className="muted text-sm leading-relaxed">
        Taking part is voluntary and you can stop at any time. Answers are stored without your name and used only for our IS
        492 class project at UIUC. This page doesn&apos;t ask you to sign in: your browser keeps a random ID so your answers
        stay together, and nothing else about you is collected.
      </p>
      <p className="subtle text-xs leading-relaxed">
        The cases and customers are made up. Comments appear on the public results page with any contact details removed. It
        takes about a minute per case.
      </p>
      {remaining > 0 ? (
        <div className="flex flex-wrap items-center gap-3">
          <button type="button" className="btn btn-primary btn-lg" onClick={onStart}>
            {answered > 0 ? `Continue with ${next} more` : "Start"}
          </button>
          {answered > 0 ? <span className="subtle text-sm">You&apos;ve already compared {answered}. Thank you!</span> : null}
        </div>
      ) : (
        <p className="notice notice-success">You&apos;ve compared every case. Thank you for taking part!</p>
      )}
    </div>
  );
}

function Facts({ item }: { item: StudyItem }) {
  const f = item.facts;
  const rows: [string, string][] = [
    ["Product", `${f.product} · ${formatMoney(Math.round(f.price * 100))}`],
    ["Reason", f.reason],
    ["Delivered", `${f.days} day${f.days === 1 ? "" : "s"} ago (returns allowed up to day 30)`],
    ["Account", `${f.account_days} days old · ${f.orders} past orders · ${f.returns} returned`],
    ["Returns in last 30 days", String(f.recent)],
  ];
  return (
    <section className="card card-pad grid gap-5 md:grid-cols-[1fr_auto]" aria-label="The return request">
      <div className="flex min-w-0 flex-col gap-3">
        <p className="eyebrow">The return request</p>
        <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1.5 text-sm">
          {rows.map(([k, v]) => (
            <div key={k} className="contents">
              <dt className="subtle">{k}</dt>
              <dd className="text-zinc-900 dark:text-zinc-100">{v}</dd>
            </div>
          ))}
        </dl>
        <blockquote className="rounded-lg border-l-4 border-zinc-300 bg-zinc-50 px-4 py-2 text-sm italic dark:border-zinc-700 dark:bg-zinc-800/50">
          &ldquo;{f.note}&rdquo;
        </blockquote>
      </div>
      {item.photo ? (
        <figure className="flex flex-col gap-1.5">
          <a href={`/user-study/${item.photo}`} target="_blank" rel="noreferrer" title="Open the full-size photo">
            {/* A static file served as-is; next/image adds nothing for a single study photo. */}
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={`/user-study/${item.photo}`}
              alt="The customer's photo"
              className="h-56 w-full max-w-xs rounded-lg border border-zinc-200 object-cover md:w-64 dark:border-zinc-700"
            />
          </a>
          <figcaption className="subtle text-xs">Customer&apos;s photo · click to enlarge</figcaption>
        </figure>
      ) : null}
    </section>
  );
}

const ACTION_TONE: Record<string, string> = {
  Approve: "badge-success",
  Deny: "badge-danger",
  "Send to a person": "badge-warning",
};

function Response({ label, w }: { label: "A" | "B"; w: WriteUp }) {
  return (
    <article className="card flex flex-col" aria-label={`Response ${label}`}>
      <div className="card-header">
        <span className="font-semibold">Response {label}</span>
        <span className={`badge ${ACTION_TONE[w.action] ?? "badge-neutral"}`}>{w.action}</span>
      </div>
      <div className="flex flex-1 flex-col gap-4 p-5 text-sm leading-relaxed">
        <div>
          <p className="eyebrow mb-1">Recommendation</p>
          <p>{w.reasoning}</p>
        </div>
        {w.photo ? (
          <div>
            <p className="eyebrow mb-1">Photo check</p>
            <p className="muted">{w.photo}</p>
          </div>
        ) : null}
      </div>
    </article>
  );
}

function Choice<T extends string>({
  legend,
  options,
  value,
  onChange,
}: {
  legend: string;
  options: [T, string][];
  value: T | null;
  onChange: (v: T) => void;
}) {
  return (
    <fieldset className="flex flex-col gap-2">
      <legend className="label mb-2">{legend}</legend>
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
        {options.map(([v, text]) => (
          <button
            key={v}
            type="button"
            aria-pressed={value === v}
            onClick={() => onChange(v)}
            className={`btn ${value === v ? "btn-primary" : "btn-secondary"}`}
          >
            {text}
          </button>
        ))}
      </div>
    </fieldset>
  );
}

function TrialView({
  trial,
  position,
  total,
  onDone,
}: {
  trial: Trial;
  position: number;
  total: number;
  onDone: (caseId: string) => void;
}) {
  const [better, setBetter] = useState<Better | null>(null);
  const [trust, setTrust] = useState<Trust | null>(null);
  const [comment, setComment] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const shownAt = useRef(0);

  useEffect(() => {
    shownAt.current = performance.now();
  }, []);

  const a = trial.item.responses[trial.a]!;
  const b = trial.item.responses[trial.b]!;

  async function submit() {
    if (!better || !trust) return;
    setSending(true);
    setError(null);
    try {
      const { error: apiError, response } = await api.POST("/api/user-study/votes", {
        body: {
          participant_id: participantId(),
          case_id: trial.item.id,
          system_a: trial.a,
          system_b: trial.b,
          better,
          trust,
          comment: comment.trim() || null,
          elapsed_ms: Math.round(performance.now() - shownAt.current),
        },
      });
      if (response.ok) onDone(trial.item.id);
      else setError(errorMessage(apiError, "Your answer wasn't saved. Please try again."));
    } catch {
      setError("Can't reach the server. Please try again.");
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex items-center gap-3">
        <span className="subtle text-sm whitespace-nowrap">
          Case {position} of {total}
        </span>
        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-zinc-200 dark:bg-zinc-800" aria-hidden>
          <div className="h-full rounded-full bg-indigo-500 transition-all" style={{ width: `${((position - 1) / total) * 100}%` }} />
        </div>
      </div>

      <Facts item={trial.item} />

      <div className="grid gap-4 md:grid-cols-2">
        <Response label="A" w={a} />
        <Response label="B" w={b} />
      </div>

      <section className="card card-pad flex flex-col gap-5" aria-label="Your answer">
        <Choice<Better>
          legend="Which response is better?"
          value={better}
          onChange={setBetter}
          options={[
            ["a", "A is better"],
            ["b", "B is better"],
            ["tie", "About the same"],
            ["both_bad", "Both are bad"],
          ]}
        />
        <Choice<Trust>
          legend="Which would you trust enough to act on?"
          value={trust}
          onChange={setTrust}
          options={[
            ["a", "A"],
            ["b", "B"],
            ["tie", "Both equally"],
            ["neither", "Neither"],
          ]}
        />
        <div className="field">
          <label htmlFor="comment" className="label">
            Anything missing, wrong or misleading? <span className="subtle font-normal">(optional)</span>
          </label>
          <textarea
            id="comment"
            className="input min-h-20"
            maxLength={1000}
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="e.g. A explained the photo, B just asserted it was fine."
          />
        </div>
        {error ? <ErrorNotice>{error}</ErrorNotice> : null}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <span className="hint">{!better || !trust ? "Answer both questions to continue." : " "}</span>
          <button type="button" className="btn btn-primary" disabled={!better || !trust || sending} onClick={submit}>
            {sending ? "Saving…" : position === total ? "Submit and finish" : "Submit and next"}
          </button>
        </div>
      </section>
    </div>
  );
}

function Finished({ answeredNow, remaining, onMore }: { answeredNow: number; remaining: number; onMore: () => void }) {
  return (
    <div className="card card-pad flex max-w-2xl flex-col gap-4">
      <p className="text-lg font-semibold">Thank you! Your {answeredNow} answers are saved.</p>
      <p className="muted text-sm">
        Which response was which system stays hidden while you answer. The results page shows how each system is doing so
        far.
      </p>
      <div className="flex flex-wrap gap-3">
        <Link href="/user-study/results" className="btn btn-primary">
          See the results
        </Link>
        {remaining > 0 ? (
          <button type="button" className="btn btn-secondary" onClick={onMore}>
            Compare {Math.min(SESSION_SIZE, remaining)} more
          </button>
        ) : null}
      </div>
    </div>
  );
}
