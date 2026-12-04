"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { EmptyState, ErrorNotice, LoadingRows, PageHeader } from "@/components/ui";
import { api, errorMessage, formatDateTime } from "@/lib/api";

import {
  COMPARISON,
  pct,
  SYSTEM_COLOR,
  SYSTEM_DETAIL,
  SYSTEM_NAMES,
  SYSTEM_ORDER,
  type StudyResults,
  type StudySummary,
  type StudySystem,
} from "../study";

type SystemStats = StudySummary["systems"][number];
type PairStats = StudySummary["pairs"][number];

function pValue(p: number | null | undefined): string {
  if (p === null || p === undefined) return "—";
  return p < 0.001 ? "< 0.001" : p.toFixed(3);
}

export default function UserStudyResultsPage() {
  const [r, setR] = useState<StudyResults | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);
  const [loadedAt, setLoadedAt] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .GET("/api/user-study/results")
      .then(({ data, error }) => {
        if (cancelled) return;
        if (data) {
          setR(data);
          setError(null);
          setLoadedAt(new Date().toISOString());
        } else setError(errorMessage(error, "We couldn't load the results."));
      })
      .catch(() => !cancelled && setError("Can't reach the server. Try again in a moment."));
    return () => {
      cancelled = true;
    };
  }, [reloadKey]);

  return (
    <div className="flex flex-col gap-8">
      <PageHeader
        back={{ href: "/user-study", label: "User study" }}
        title="User study results"
        subtitle={
          <>
            Live, blind side-by-side comparisons of three systems&apos; write-ups on the same return requests.{" "}
            <a href="#systems" className="link">
              How the three systems differ ↓
            </a>
          </>
        }
        actions={
          <>
            {loadedAt ? <span className="subtle text-xs">Updated {formatDateTime(loadedAt)}</span> : null}
            <button type="button" className="btn btn-secondary" onClick={() => setReloadKey((k) => k + 1)}>
              Refresh
            </button>
          </>
        }
      />
      {error ? <ErrorNotice>{error}</ErrorNotice> : null}
      {!r && !error ? <LoadingRows rows={4} label="Loading results" /> : null}
      {r && r.votes === 0 ? (
        <EmptyState
          title="No answers yet"
          body="Results appear here as soon as the first person takes part."
          action={
            <Link href="/user-study" className="btn btn-primary">
              Take part
            </Link>
          }
        />
      ) : null}
      {r && r.votes > 0 ? <Results r={r} /> : null}
      {r?.simulated ? (
        <section
          className="card flex flex-col gap-6 border-amber-300/70 p-6 dark:border-amber-800/60"
          aria-labelledby="simulated-heading"
        >
          <div className="flex flex-col gap-2">
            <span className="badge badge-warning w-fit">Simulated · not people</span>
            <h2 id="simulated-heading" className="text-xl font-semibold tracking-tight">
              Simulated pilot: AI personas, not people
            </h2>
            <p className="muted max-w-3xl text-sm leading-relaxed">
              Before the study went live, nine simulated personas took it on a local copy to test the page. Every
              answer and comment below was written by an AI model (Claude) playing a persona, so these are not
              participants and are never counted in the results above. Personas and their answers:{" "}
              <code>app/user_study/simulated_pilot</code> in the project repository.
            </p>
          </div>
          <Results r={r.simulated} simulated />
        </section>
      ) : null}
      <SystemsCompared />
    </div>
  );
}

/** What each system is and how it differs, so the win rates can be read in context. */
function SystemsCompared() {
  return (
    <section id="systems" className="flex scroll-mt-24 flex-col gap-4" aria-labelledby="systems-heading">
      <div className="flex flex-col gap-1">
        <h2 id="systems-heading" className="text-lg font-semibold">
          The three systems compared
        </h2>
        <p className="muted text-sm">
          All three run on Groq at temperature 0 and review the same benchmark cases. Participants see each write-up in the
          same format (the recommended action, the reasoning and the photo check) with the system&apos;s name hidden.
        </p>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        {SYSTEM_ORDER.map((s) => (
          <div key={s} className="card card-pad flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <span className={`h-2.5 w-2.5 rounded-full ${SYSTEM_COLOR[s]}`} aria-hidden />
              <p className="font-semibold">{SYSTEM_NAMES[s]}</p>
            </div>
            <p className="muted text-sm">{SYSTEM_DETAIL[s]}</p>
          </div>
        ))}
      </div>

      <div className="card overflow-x-auto">
        <table className="table min-w-[52rem] table-fixed">
          <thead>
            <tr>
              <th className="w-56" />
              {SYSTEM_ORDER.map((s) => (
                <th key={s}>
                  <span className="inline-flex items-center gap-2">
                    <span className={`h-2 w-2 rounded-full ${SYSTEM_COLOR[s]}`} aria-hidden />
                    {SYSTEM_NAMES[s]}
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {COMPARISON.map((row) => (
              <tr key={row.label}>
                <th scope="row" className="align-top text-left font-medium">
                  {row.label}
                </th>
                {SYSTEM_ORDER.map((s) => (
                  <td key={s} className="align-top text-sm">
                    {row.values[s]}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <ul className="muted flex list-disc flex-col gap-1.5 pl-5 text-sm">
        <li>
          <strong>Qwen vs gpt-oss</strong> is a pure model comparison: same code, same prompts, same photo model. The only
          difference is which model writes the policy check, the recommendation and the critic&apos;s verdict.
        </li>
        <li>
          <strong>Pipeline vs single prompt</strong> is a design comparison on the same model: several focused steps with a
          critic and a risk score, or one call asked to do everything.
        </li>
        <li>
          Benchmark figures come from 32 synthetic, hand-labelled cases and are not significantly different from each
          other at this size. What a reviewer prefers, which this page measures, is a separate question from which system
          routes more cases correctly.
        </li>
      </ul>
    </section>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="card card-pad">
      <p className="eyebrow">{label}</p>
      <p className="mt-1 text-2xl font-semibold tabular-nums">{value}</p>
    </div>
  );
}

function Results({ r, simulated = false }: { r: StudySummary; simulated?: boolean }) {
  const ranked = [...r.systems].sort((x, y) => (y.win_rate ?? -1) - (x.win_rate ?? -1));
  return (
    <>
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <Stat label="Comparisons" value={String(r.votes)} />
        <Stat label={simulated ? "Simulated personas" : "Participants"} value={String(r.participants)} />
        <Stat label="Cases compared" value={String(r.cases.length)} />
        <Stat
          label="Median time per case"
          value={r.median_seconds_per_comparison === null ? "—" : `${Math.round(r.median_seconds_per_comparison)} s`}
        />
      </div>

      <section className="flex flex-col gap-3">
        <h2 className="text-lg font-semibold">Win rate by system</h2>
        <p className="muted text-sm">
          Share of the comparisons a system won when the answer picked a side; ties and &ldquo;both bad&rdquo; are counted
          separately. The bar&apos;s whisker is the 95% Wilson interval.
        </p>
        <div className="grid gap-4 lg:grid-cols-3">
          {ranked.map((s) => (
            <SystemCard key={s.system} s={s} />
          ))}
        </div>
      </section>

      <section className="flex flex-col gap-3">
        <h2 className="text-lg font-semibold">Head to head</h2>
        <div className="card overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Pair</th>
                <th className="text-right">Comparisons</th>
                <th>Better</th>
                <th className="text-right">Ties / both bad</th>
                <th className="text-right">p (better)</th>
                <th>Trusted to act on</th>
                <th className="text-right">p (trust)</th>
              </tr>
            </thead>
            <tbody>
              {r.pairs.map((p) => (
                <PairRow key={`${p.x}-${p.y}`} p={p} />
              ))}
            </tbody>
          </table>
        </div>
        <p className="subtle text-xs">
          p: two-sided exact sign test on the answers that picked a side. Each answer is counted as independent, so with
          several answers per person the p-values overstate the evidence.
        </p>
      </section>

      <section className="flex flex-col gap-3">
        <h2 className="text-lg font-semibold">By case</h2>
        <div className="card overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Case</th>
                <th className="text-right">Comparisons</th>
                {(Object.keys(SYSTEM_NAMES) as StudySystem[]).map((s) => (
                  <th key={s} className="text-right">
                    {SYSTEM_NAMES[s]} <span className="subtle font-normal">wins / shown</span>
                  </th>
                ))}
                <th className="text-right">Both bad</th>
              </tr>
            </thead>
            <tbody>
              {r.cases.map((c) => (
                <tr key={c.case_id}>
                  <td className="font-mono text-xs whitespace-nowrap">{c.case_id}</td>
                  <td className="text-right tabular-nums">{c.comparisons}</td>
                  {(Object.keys(SYSTEM_NAMES) as StudySystem[]).map((s) => (
                    <td key={s} className="text-right tabular-nums">
                      {c.appearances[s] ? `${c.wins[s] ?? 0} / ${c.appearances[s]}` : "—"}
                    </td>
                  ))}
                  <td className="text-right tabular-nums">{c.both_bad || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="flex flex-col gap-3">
        <h2 className="text-lg font-semibold">Comments ({r.comments.length})</h2>
        {r.comments.length === 0 ? (
          <p className="muted text-sm">No comments yet.</p>
        ) : (
          <ul className="flex flex-col gap-2">
            {r.comments.map((c, i) => (
              <li key={`${c.case_id}-${c.created_at}-${i}`} className="card card-pad flex flex-col gap-1.5 text-sm">
                <p>{c.comment}</p>
                <p className="subtle text-xs">
                  <span className="font-mono">{c.case_id}</span> · preferred{" "}
                  {c.verdict in SYSTEM_NAMES
                    ? SYSTEM_NAMES[c.verdict as StudySystem]
                    : c.verdict === "tie"
                      ? "neither (about the same)"
                      : "neither (both bad)"}{" "}
                  · {formatDateTime(c.created_at)}
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  );
}

function SystemCard({ s }: { s: SystemStats }) {
  const ci = s.win_rate_ci95;
  return (
    <div className="card card-pad flex flex-col gap-3">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="font-semibold">{SYSTEM_NAMES[s.system]}</p>
          <p className="subtle text-xs">{SYSTEM_DETAIL[s.system]}</p>
        </div>
        <p className="text-2xl font-semibold tabular-nums">{pct(s.win_rate)}</p>
      </div>
      <div className="relative h-2.5 rounded-full bg-zinc-100 dark:bg-zinc-800" aria-hidden>
        <div className={`h-full rounded-full ${SYSTEM_COLOR[s.system]}`} style={{ width: `${(s.win_rate ?? 0) * 100}%` }} />
        {ci ? (
          <div
            className="absolute top-1/2 h-4 -translate-y-1/2 border-x-2 border-zinc-500"
            style={{ left: `${ci[0] * 100}%`, width: `${(ci[1] - ci[0]) * 100}%` }}
          />
        ) : null}
      </div>
      <dl className="grid grid-cols-4 gap-2 text-center text-xs">
        {(
          [
            ["Won", s.wins],
            ["Lost", s.losses],
            ["Tie", s.ties],
            ["Both bad", s.both_bad],
          ] as const
        ).map(([k, v]) => (
          <div key={k} className="rounded-lg bg-zinc-50 py-1.5 dark:bg-zinc-800/60">
            <dt className="subtle">{k}</dt>
            <dd className="font-semibold tabular-nums">{v}</dd>
          </div>
        ))}
      </dl>
      <p className="muted text-xs">
        Shown in {s.comparisons} comparisons · trusted to act on in {pct(s.trust_rate)} of answers that picked a side (
        {s.trusted} of {s.trusted + s.distrusted})
      </p>
    </div>
  );
}

function PairRow({ p }: { p: PairStats }) {
  if (p.comparisons === 0) {
    return (
      <tr>
        <td>
          {SYSTEM_NAMES[p.x]} vs {SYSTEM_NAMES[p.y]}
        </td>
        <td className="text-right tabular-nums">0</td>
        <td colSpan={5} className="subtle">
          Not compared yet
        </td>
      </tr>
    );
  }
  return (
    <tr>
      <td>
        {SYSTEM_NAMES[p.x]} vs {SYSTEM_NAMES[p.y]}
      </td>
      <td className="text-right tabular-nums">{p.comparisons}</td>
      <td className="tabular-nums">
        {p.x_better} : {p.y_better}
      </td>
      <td className="text-right tabular-nums">
        {p.ties} / {p.both_bad}
      </td>
      <td className="text-right tabular-nums">{pValue(p.better_p)}</td>
      <td className="tabular-nums">
        {p.x_trusted} : {p.y_trusted}
        <span className="subtle"> ({p.trust_ties} both, {p.neither_trusted} neither)</span>
      </td>
      <td className="text-right tabular-nums">{pValue(p.trust_p)}</td>
    </tr>
  );
}
