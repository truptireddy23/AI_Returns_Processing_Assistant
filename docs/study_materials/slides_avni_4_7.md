# Checkpoint 4 slides — Avni (Slides 4 and 7)

Draft content for whoever assembles the final deck. Chart images are in
`docs/figures/png/` (2.5x-rendered PNGs of the `docs/figures/*.svg` sources, generated
2026-12-02). All numbers are from the final `docs/study_materials/benchmark/summary.json`
and `docs/FINAL_REPORT.md` §5.

---

## Slide 4 — Quantitative Results

**Title:** Quantitative Results: Does the Governed AI Pipeline Help?

**Suggested charts:** `route_accuracy.png` (headline) + `safety_outcomes.png`. If there's
room for a third, `category_accuracy.png` shows where the two systems' errors diverge.

**Bullets:**

- **Route accuracy is close, not clearly better.** Rules-only 90.6% (29/32) vs. full AI
  pipeline 93.8% (30/32) — confidence intervals overlap almost entirely, exact McNemar
  *p* = 1.0. We cannot claim the AI pipeline routes better than the rules on this benchmark.
- **On the metric that matters most, they tie.** Both systems produced 2 unsafe automatic
  approvals, 0 automatic denials. The gate makes automatic denial impossible by design,
  for either system — that's architecture, not something the model earns.
- **Removing the critic changed nothing.** Identical route accuracy, identical unsafe
  approvals, with or without it. Its vetoes targeted cases already headed to a person
  through risk, never the two unsafe ones.
- **Removing the policy tools fixed one of the two unsafe approvals and cost less:**
  96.9% route accuracy (31/32), 1 unsafe approval, ~25% fewer tokens/case (3,849 vs.
  5,126) and almost half the latency (16.7s vs. 29.3s median). More machinery (retrieval,
  function-calling) was not automatically safer here.
- **The single-prompt baseline (issue #26, 15-case sample) never approved unsafely**, but
  needed a person more often — including once against a prompt-injection attempt it was
  too cautious to resolve on its own.

**Speaker notes (~30s):** The headline is a non-result: we cannot say the AI pipeline is
safer than rules-only on raw accuracy, and that's worth saying plainly. What's useful is
*why* they fail differently (next few slides/report) — the rules miss free-text evidence,
the AI over-trusts a "verified" photo. The ablations are the more actionable finding:
dropping the critic cost nothing, dropping the policy tools *helped*.

---

## Slide 7 — Engineering Lessons

**Title:** Engineering Lessons: Prompts, Non-Determinism, and a Shared Quota

**Suggested chart:** none required — this is a text/lessons slide. If a visual is wanted,
a simple two-column "before → after" callout using the policy v1→v2 and image v1→v2 notes
below works better than a chart.

**Bullets:**

1. **Prompts improved from specific observed failures, not guesswork.** `policy.md` v1
   misread a sole separating from its upper as ordinary "sole wear" and answered
   "unclear"; v2 added an explicit defect-vs-wear test. `image.md` v1 called our
   Checkpoint 2 AI-generated fake photo "genuine"; v2 forces the model to describe what
   it sees *before* it gives a verdict. Both changes came from one failing case each, not
   from general prompt-engineering intuition.
2. **Temperature 0 does not mean deterministic.** Two full repeats of the same 32-case
   pipeline, same settings, disagreed on 1 of 32 routes — `photo-ai-generated` flipped
   from auto-approved to reviewer between runs. A single run of any AI-benchmark result
   should be read with that in mind.
3. **More machinery isn't automatically safer.** We expected retrieval + tool-calling to
   help the policy step; removing both *fixed* a failure instead of causing one. Worth
   testing before assuming a more complex pipeline is the safer one.
4. **A shared API quota is a team resource, not a personal one.** Groq's free-tier cap
   (~200K tokens/day) turned out to be per *organization*, not per API key — issuing
   three teammates separate keys didn't give 3x throughput, it was one pool the whole
   time. That forced real scope cuts under deadline pressure: we dropped a third repeat
   of the full pipeline entirely and ran the single-prompt baseline on a 15-case
   stratified sample instead of the full 32 (see `FINAL_REPORT.md` §5.6).

**Speaker notes (~30s):** These are operational findings, separate from the research
questions on slide 4 — things we'd tell the next team doing this kind of evaluation.
The quota one is the most consequential: it's why two of our four deliverables are
scoped-down rather than full-size, and we'd plan around a shared budget from day one
next time rather than discovering it mid-checkpoint.
