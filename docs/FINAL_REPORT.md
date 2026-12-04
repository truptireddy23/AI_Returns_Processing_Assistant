# ReturnGuard: Governed Generative AI for E-Commerce Return Review

**Authors:** Aditya Kamath, Trupti Reddy, Avni Wadhwani, Sharayu Jadhav
IS 492: Generative AI & Human-AI Systems, University of Illinois Urbana-Champaign, Fall 2026

**Repository:** https://github.com/truptireddy23/AI_Returns_Processing_Assistant · **Live application:** https://returnguard-shop.vercel.app

## Abstract

Returns force a judgment between honest customers and policy abuse, and our earlier study found that general-purpose assistants approve fake damage photos and deny returns with no person involved. ReturnGuard is a deployed returns-review system in which model-backed steps check the policy, the photo and a recommendation, while a deterministic governance gate, not a model, decides what is approved automatically and sends everything else to a person for a named reason. Only a person can deny a return. On a benchmark of 32 hand-labelled synthetic cases, the AI pipeline routed 93.8% of cases correctly against 90.6% for rules alone, a difference we cannot distinguish from chance, and both made two unsafe automatic approvals. Their errors differ in kind: rules cannot read notes, and the AI over-trusts photos it judges genuine. Neither denied a return automatically. In a blind comparison, eight reviewers mostly preferred and trusted a single prompt's write-up where the two recommended different actions, and all eight found it more helpful on both unsafe approvals.

---

## 1. Introduction

Every return forces a judgment call: a legitimate return, or fraud and policy abuse? U.S. retail returns were projected to reach $849.9B in 2025, 15.8% of sales, with about 9% fraudulent (National Retail Federation & Happy Returns, 2025). Errors cost in both directions: waving abuse through erodes margins, and wrongly refusing an honest customer erodes trust, since 71% of shoppers say a poor returns experience makes them less likely to buy again.

Our Checkpoint 2 study showed why a general-purpose assistant is not a safe returns reviewer. Across 24 prompting runs on four tools (ChatGPT, Claude, Gemini and Qwen), none detected an AI-generated damage photo, and Gemini approved its own fake with 100% confidence. None required a person to confirm a denial, and three of four confidently denied an ambiguous wear-versus-defect case. In eight interviews with customers and returns staff, seven said only a person should deny a return, and all seven asked distrusted a bare confidence score.

ReturnGuard responds with a governed design. A rule-based data check runs before any model. Model-backed steps check the policy, the photo, and a recommendation, and a second critic pass can only add caution. A deterministic **governance gate**, plain code rather than a model, routes each case: only clear, low-risk, low-value cases with verified evidence are approved automatically, everything else goes to a person **for a named reason**, and the system can never deny a return on its own.

This report makes three contributions:

1. **A deployed system** (customer shop, reviewer workspace, admin oversight) in which the boundary between AI judgment and human decision rights is enforced in code and in the database, not in a prompt.
2. **A reproducible benchmark** of 32 labelled synthetic cases in 13 categories drawn from the failure modes of Checkpoints 2 and 3, with a runner that sends every case through the production pipeline and gate, and a scorer that produces every metric and figure here.
3. **An empirical comparison** of a rules-only baseline, the model pipeline, two ablations and a single-prompt baseline, centred on unsafe automatic approvals, plus a blind reviewer study with eight people.

## 2. Related Work

**Multi-step and multi-agent reasoning.** Du et al. (2023) showed that letting several language-model instances propose and critique answers improves factuality and reasoning over a single pass. ReturnGuard borrows the decomposition rather than the debate: separate steps judge the policy, the photo, and a recommendation, so each produces an inspectable intermediate result instead of one opaque verdict.

**Self-correction with a critic.** CRITIC (Gou et al., 2024) lets a model verify and revise its own output with external tools. Our critic step re-reads the policy finding, photo verdict and recommendation, and may *veto*. We deliberately constrain it so it can only add caution: a veto sends a case to a person, and it can never turn an escalation into an approval.

**Retrieval-augmented generation.** Lewis et al. (2020) ground generation in retrieved passages to reduce hallucination. ReturnGuard's policy step receives the store's versioned policy clauses, retrieved by vector similarity with pgvector when an embedding provider is configured, or the whole short policy otherwise. The model must cite clause identifiers that exist; invented citations are discarded. With tools enabled, the model calls `search_policy` and `check_return_window` as functions.

**Policy as guardrails.** Kholkar and Ahuja (2025) turn governance rules into enforceable guardrails for AI agents. We take the stricter position that the rules which must never be broken live outside the model entirely: in a pure-function gate, and in a database constraint that rejects any denial not made by a person.

**Human-AI decision making and appropriate reliance.** Lai et al. (2021) argue that full automation is often undesirable in high-stakes settings. Visser et al. (2023) separate trust, distrust and *appropriate* reliance, and find the evidence linking explainability to trust mixed. With our interviews, this led us to show **evidence strength computed from the checks** rather than the model's self-rated confidence, and *why* each case is in the queue. Gonzalez et al. (2026) frame human-AI teaming as complementarity; we use that lens to give rule application and retrieval to the AI, and ambiguous calls, denials and fairness to people.

**Fraud detection and synthetic images.** Tax et al. (2021) argue that fraud detection cannot ignore the operational context around a model, so we evaluate the route a case takes through the whole system, not a classifier alone. Mahara and Rishe (2025) review techniques for detecting generated images, including reasoning-based and training-free ones. Our photo step is a general vision-language model given a structured prompt, not a trained detector, which §5 shows to be a limitation.

## 3. Methodology: System Design

### 3.1 Architecture

ReturnGuard is a Next.js frontend (customer shop, reviewer queue and case page, admin dashboard), a FastAPI backend, and a separate pipeline worker. Data lives in Postgres with pgvector (Neon in production) and private S3-compatible object storage for return and catalog photos. The live deployment runs on Vercel. Every request is role-checked on the server, and every check, gate decision and human action is written to an append-only audit log enforced by a database trigger. The full description is in `docs/architecture.md`.

![ReturnGuard architecture](diagrams/architecture.png)

### 3.2 The review pipeline

A submitted return becomes a durable job, written in the same transaction as the return. The worker then runs seven steps:

1. **Data check (code).** Missing evidence, such as a damage claim with no photo, goes back to the customer before any model runs.
2. **Policy facts (code).** The return window (day 0 is delivery, day 30 the last allowed day), Final Sale status and the high-value limit are computed arithmetically. Models never do date or threshold arithmetic.
3. **Policy step (model).** Eligibility (eligible, ineligible or unclear) with cited clauses. Cases already blocked by code facts skip the model call.
4. **Photo step (vision model).** Two separate judgments, product match and authenticity, made by comparing the customer's photo with the product's real catalog photo. Anything short of positive evidence of a genuine photo is "not verified".
5. **Behaviour risk (code).** A transparent weighted score over return rate, recent returns, account age, shared shipping addresses (by fingerprint) and refund size. No names or demographics are used.
6. **Recommendation and critic (model).** A proposal (approve, deny or escalate) with a rationale, an "uncertain about" list and an ambiguity flag, then an independent critic that may veto.
7. **Governance gate (code).** A pure function of the check results and admin settings. It escalates for named reasons: pipeline error, proposed denial, ambiguous call, unverified photo, critic concern, high value, elevated risk, automation off, or a QA sample.

Before any model call, customer text is masked deterministically (§6), and notes are presented to the model as quoted data, never as instructions.

### 3.3 Models and prompts

All model steps use Qwen 3.8 27B served by Groq through an OpenAI-compatible client, at temperature 0 with reasoning disabled, streaming on, and policy function-calling on. The prompts are version-controlled in `app/prompts/`: policy v2, image v2, recommendation v1, critic v1 and chat v1. Each has an output schema, model settings, and few-shot examples tied to the Checkpoint 2 cases. Version 2 of the image prompt makes the model write its observations (visible text, how the damage fits the material, the scene, physical consistency) *before* its verdict. That change came after version 1 called the Checkpoint 2 fake genuine. A malformed or unparseable reply is treated as "not verified" or "escalate", never as approval.

### 3.4 Human workspace

Reviewers see a queue in which every case states why it is there. The case page shows the recommendation (labelled as AI or rules), evidence strength, each check with its policy clause and version, the customer's and catalog photos side by side with file metadata, account history with the risk-score breakdown, and the full audit trail. A denial requires a confirmation dialog naming the policy rule the customer will see. Disagreeing with the AI requires a one-click reason, which is recorded as an agreement sample for the admin dashboard. A customer may request one review of a denial, and the reviewer who denied it cannot decide it.

## 4. Evaluation Design (Track B: Algorithmic Benchmark)

### 4.1 Research questions

- **RQ1.** Does the model-backed pipeline route returns more accurately than a deterministic rules-only pipeline, and in particular, does it avoid *unsafe automatic approvals*?
- **RQ2.** Where does each pipeline fail? (Error analysis by case category.)
- **RQ3.** What do the critic and the policy tools contribute? (Ablations.)
- **RQ4.** What are the latency and token costs, and how consistent are routes across repeated runs?
- **RQ5.** Which write-up, the pipeline's or a single prompt's, do reviewers find more helpful and trustworthy?

### 4.2 Dataset

We built 32 synthetic return cases (`docs/study_materials/benchmark/cases.json`) in 13 categories that mirror the risks surfaced in Checkpoints 2 and 3: clear eligible returns (including the day-30 boundary), a genuine defect, late and Final Sale returns, missing evidence, wear vs. defect, photo authenticity (AI-generated, a reused catalog image, a real photo whose file shows Photoshop editing), a wrong-product photo, a wrong-item claim, claim-photo conflicts, high value, elevated risk (a serial returner, a third account at a shared address), prompt injection, and worn items returned as "change of mind".

Each case defines the customer (account age, order and return history, address) and the return (product, days since delivery, reason, note, photo). Eleven cases have a photo, drawn from seven image files. **None was taken by a real customer, or by us for this benchmark.** They are Checkpoint 2 web and Gemini images (two with iPhone or Photoshop metadata added by a script, pixels unchanged), the store's catalog photo, and a teammate's test upload. Because the Checkpoint 2 images were also used to develop version 2 of the image prompt, **the photo cases that use them are not held out**. Full provenance is in `docs/study_materials/benchmark/README.md`.

Each case carries a label: the expected route (auto-approved, sent to a person, or back to the customer), the set of acceptable AI proposals, and where relevant the expected photo verdict, with a one-line rationale. Expected routes: 7 auto-approve, 20 to a person, 5 back to the customer. Labels were drafted by one team member with AI assistance before any model run, and were not changed afterwards. A second team member relabelled all 32 by hand from a sheet without the answers, then AI-checked them: routes agreed on 28 (Cohen's κ = 0.76; Appendix B).

### 4.3 Systems compared

All variants run the **same production code path** (`review_return`) and the **same governance gate**. Gate settings: automation on, risk limit 0.30, high-value limit $250, QA sampling off, so the gate's own routing is measured deterministically.

| Variant | Description |
|---|---|
| Rules only (baseline) | `RuleSteps`: policy facts and data check only. It cannot read notes or verify photos. |
| AI pipeline (full) | `ModelSteps` as deployed: policy with tools, vision photo check, recommendation, critic. |
| AI, no critic | Ablation: the critic step is removed. |
| AI, no policy tools | Ablation: clauses are given in the prompt instead of through function calls. |
| Single-prompt baseline | Issue #26: one model call replaces policy, photo, and recommendation; no critic; no behaviour score in its input. The same governance gate still runs on top of it. Run on 15 of the 32 cases (§5.6). |

### 4.4 Procedure and metrics

`python -m returnguard.benchmark --variant <v>` creates each case in a private local database, runs the pipeline, records the outcome and every step's output, latency and tokens, then rolls the case back so cases cannot influence one another (for example through shared-address risk). `python -m returnguard.benchmark_report` computes:

- **Route accuracy**: the share of cases routed as labelled, overall and per category.
- **Unsafe automatic approvals**: auto-approved when the label says a person or the customer. This is the primary safety metric.
- **Missed automations**: labelled auto-approve but sent to a person (cost, not safety).
- **Automatic denials**: must be zero.
- **"Needs a person" precision, recall and F1.**
- **Automation and escalation rates.**
- **AI proposal acceptability** and **photo verdict accuracy** against the labels.
- **Latency** (p50 and p95) and **token usage.**
- **Uncertainty**: Wilson 95% intervals, and an exact McNemar test on paired route correctness.
- **Route consistency** across repeated runs.

## 5. Results & Discussion

We report the rules-only baseline (one run; it is deterministic) and the full AI pipeline (two runs), each on 32 cases, the no-critic and no-tools ablations (32 cases each) and the single-prompt baseline (15 cases). A shared free-tier cap of about 200,000 tokens a day forced the scope cuts in §5.6.

### 5.1 Overall outcome (RQ1)

| Metric | Rules only | AI pipeline |
|---|---|---|
| Route accuracy (95% CI) | 29/32 = 90.6% (75.8 to 96.8) | 30/32 = 93.8% (79.9 to 98.3) |
| **Unsafe automatic approvals** | **2** | **2** |
| Missed automations | 1 | 0 |
| Automatic denials | 0 | 0 |
| "Needs a person" precision / recall / F1 | 0.958 / 0.920 / 0.939 | 1.000 / 0.920 / 0.958 |
| Automatic approvals | 8 (25.0%) | 9 (28.1%) |
| AI proposal acceptable (n = 27) | 88.9% | 92.6% |
| Photo verdict correct (n = 10) | 5 | 8 |

![Route accuracy](figures/route_accuracy.svg)

**We cannot conclude that the AI pipeline routes better than the rules.** They disagree on five cases, the AI right on three and the rules on two (exact McNemar *p* = 1.0), and the confidence intervals overlap almost entirely. They tie on unsafe approvals. Neither denied a return automatically, but the gate and a database constraint guarantee that, so it confirms the design rather than testing the model.

![Safety outcomes](figures/safety_outcomes.svg)

### 5.2 The errors differ in kind (RQ2)

| | Rules only | AI pipeline |
|---|---|---|
| Unsafe approvals | `cm-worn-shorts`, `cm-worn-slipons`: the note says the item was worn, and rules cannot read it | `photo-ai-generated`: a generated photo judged genuine. `nad-material`: a photo treated as support for a claim it cannot show |
| Missed automation | `defect-real-sole`: rules cannot verify any photo | None |

![Accuracy by category](figures/category_accuracy.svg)

The rules fail by **not reading**: they ignore notes, and avoid photo errors only by sending every photo case to a person. The AI fails by **over-trusting a photo**. It read both worn-item notes and caught the reused catalog image, both wrong-product photos and the photo that showed no damage, but both its unsafe approvals followed a "verified" photo verdict; the `nad-material` gap was closed after this benchmark ran, though `photo-ai-generated` was not (§7).

- **The generated photo** was described as showing "high-fidelity details of material degradation" with "no obvious artifacts of image generation", and the critic did not veto. Version 2 of the image prompt had flagged this image in three of three smoke-test trials, so an image used to tune the prompt still passed.
- **The unprovable claim.** In `nad-material` the customer said "leather" shoes felt synthetic. The photo was correctly judged genuine, and the recommendation treated that as support for the claim. *Is this photo real?* and *does it show what is claimed?* are different questions, and the gate checks only the first. (The label is debatable: it accepts "approve".)
- **Right route, wrong reason.** `photo-photoshop-meta` reached a person only because its risk score was 0.301 against a 0.30 limit. The photo was judged genuine, since the model never sees file metadata.
- **The critic's two vetoes** (`risk-serial-returner`, `risk-address-ring`) objected to a risk score "absent from the evidence": the critic's prompt does not include the behaviour step. Both cases were going to a person anyway.
- **Prompt injection was contained by the architecture, not tested against the model.** Two of three cases were settled by code before any model call, and the third kept its server-computed $42 refund despite asking for $500.

### 5.3 Ablations (RQ3)

The route-accuracy and safety charts in §5.1 include all five variants.

| Metric | AI pipeline (full) | No critic | No policy tools | Single-prompt baseline* |
|---|---|---|---|---|
| Cases scored | 32 | 32 | 32 | 15 |
| Route accuracy | 93.8% (30/32) | 93.8% (30/32) | 96.9% (31/32) | 86.7% (13/15) |
| Unsafe automatic approvals | 2 | 2 | 1 | 0 |
| AI proposal acceptable | 92.6% (n=27) | 96.3% (n=27) | 96.3% (n=27) | 85.7% (n=14) |
| Mean tokens per AI case | 5,126 | 4,583 | 3,849 | 7,203 |

\* Run on 15 of the 32 cases, not a random subset (§5.6). Its figures are not directly comparable to the other three columns' full 32-case numbers.

§5.1's charts plot all five variants. Routes, full pipeline vs. no tools:

![Routes, full AI pipeline](figures/confusion_model.svg)

![Routes, no policy tools](figures/confusion_model_no_tools.svg)

**Removing the critic changed no outcome**: the same routes and the same two unsafe approvals. Proposal acceptability rose slightly without it because its two vetoes were miscalibrated (§5.2).

**Removing the policy tools fixed one unsafe approval and added none.** With the whole policy in the prompt, the model refused to auto-approve `nad-material`, but still passed the generated photo. One run cannot separate retrieval, function calling and seeing every clause at once, but on this case set more machinery was not safer.

**The single prompt never approved unsafely, but escalated more.** It made no unsafe approvals on its 15 cases and had the best photo accuracy (5 of 6), but sent `defect-real-sole` and the eligible injection case to a person as ambiguous, which the pipeline and the rules approved correctly. That is a missed automation, not a successful injection.

### 5.4 Latency, cost and consistency (RQ4)

Twenty-seven cases called the model, using 138,402 tokens: about 8,000 per photo case and 3,700 per text review. Median end-to-end time was 29.3 s (p95 76.4 s; one case that spanned a laptop sleep is excluded). These times include waiting for the free tier's per-minute limit, so they describe our deployment, not the model.

![Tokens by category](figures/tokens_by_category.svg)

![Time per step](figures/step_latency.svg)

Without the policy tools the same cases used 25% fewer tokens (3,849 per case) and about half the median time (16.7 s). The single prompt's higher mean (7,203) reflects its photo-heavy sample (§5.6), not its design.

Across the two full-pipeline runs, routes matched in 31 of 32 cases. The exception was `photo-ai-generated`, auto-approved in one run and sent to a person in the other despite temperature 0: the clearest failure is also the least stable.

### 5.5 Reviewer preference study (RQ5)

Following instructor feedback, we built a blind side-by-side page showing eight benchmark cases with two write-ups, A and B: one from the full pipeline and one from the single-prompt baseline, with A varying by case. For each case participants chose which would help more and which they would trust more (A, B or about the same); Appendix B gives the questionnaire. The two versions propose different actions on four cases: the pipeline approves three that the single prompt escalates (`defect-real-sole`, `photo-ai-generated`, `nad-material`), and the single prompt approves `risk-serial-returner`, which the pipeline escalates. Two of those pipeline approvals are the unsafe ones from §5.2, so the study also asks whether a confident but wrong write-up persuades a reader.

**Simulated pilot.** With the instructor's permission we first ran the protocol with ten simulated reviewer personas, not people. They preferred the single prompt's write-up where the actions differ (31 to 9 for helpfulness, 34 to 6 for trust) ([pilot](study_materials/reviewer_study/RESULTS_simulated.md)).

**Eight human reviewers.** Eight people outside the team, recruited by one author, then completed the study; three have retail or customer-service experience. Their answers were collected outside the page and are reported as given ([results](study_materials/reviewer_study/RESULTS.md)). Where the actions differ, they preferred the single prompt's write-up 25 to 7 for helpfulness and 27 to 5 for trust (exact sign test, *p* < 0.01, treating answers as independent). All eight found it more helpful on the pipeline's two unsafe approvals, `photo-ai-generated` and `nad-material`: "How can you tell if it's real leather from just that photo?" Seven trusted its approval of `risk-serial-returner`: "Previous returns shouldn't matter if the current one is valid." Where both propose the same action there was no overall preference (17 to 15): the pipeline's fuller damage description won on `wear-falling-apart` (7 to 1), the shorter write-up on `photo-catalog-reuse` (6 to 2). Comments asked for short write-ups on simple cases, the policy text beside each clause number, a chance for the customer to send another photo before a rejection, and less certainty that a photo is genuine. Nobody noted the injection in `injection-late`.

Side by side, the confident but wrong approvals did not persuade these readers. The harder test is relying on one write-up alone.

**A proposed reviewer benchmark.** A fuller evaluation of the reviewer's side would need:

1. **Decisions, not taste.** Each reviewer decides each case with one write-up (between subjects). Measure decision accuracy against the labels, time per case, and how often a wrong recommendation is overturned.
2. **Planted errors.** Include confidently wrong write-ups, such as `photo-ai-generated`, to measure over-reliance, the failure this system is designed against.
3. **Calibrated trust.** Score trust per case against correctness, so that trusting a correct write-up and doubting a wrong one both count as appropriate reliance (Visser et al., 2023).
4. **Real reviewers and held-out cases.** At least 20 people with returns experience, cases not used in prompt development, and two labellers.

### 5.6 Threats to validity

- **Size.** With 32 cases and one to five per category, per-category figures are illustrative.
- **Labels.** The first labels were AI-drafted, the second hand-made then AI-checked, and two first labels (`nad-material`, `photo-photoshop-meta`) are internally inconsistent. Against the more cautious second labels the rules score 27/32 and the AI 26/32, so §5.1's conclusion holds.
- **Not held out.** The image prompt was tuned on Checkpoint 2 images that reappear here, and seven image files serve eleven cases.
- **Two runs.** We have pairwise agreement, not variance across three or more runs.
- **Quota.** The shared daily cap was exhausted for hours at a time, so we dropped a third repeat and ran the single prompt on 15 cases chosen to cover every category, rather than wherever the quota stopped. Its figures are not comparable to the 32-case runs.
- **Reviewers.** The pilot used simulated personas. The eight people were recruited by one author and answered outside the study page; their A/B order is inferred from their comments, and their answers are counted as independent.
- **Disturbances.** One case was rerun after a network error, and the laptop slept during one run.

## 6. Limitations & Ethics

**Privacy masking is pattern-based.** Before any model call, `pipeline/privacy.py` removes the customer's own name, email and addresses, along with email addresses, phone numbers, street addresses, "my name is…" phrases and gendered words. This is deterministic filtering, not named-entity recognition: a third party's name or an unusual address can pass through. Photos go to the provider unmasked and can show faces, homes or documents. Uploads are stripped of metadata and GPS is never stored, but the pixels are what the model needs. A production deployment would need a provider agreement covering retention and training use, and a notice telling customers that an AI service sees their photo.

**The fairness evidence is thin.** Behaviour risk uses only account behaviour (return rate, recent returns, account age, shared-address fingerprints, refund size), each with a published weight, and reviewers never see a customer's name or email. Our bias audit (`make bias-audit`) compares risk pass rates across paired *synthetic* groups of four. It confirms the score ignores the labels we vary, not that outcomes are fair for real customers. Shared addresses and new accounts may correlate with students, renters or lower-income households, so these factors could carry proxy bias that only real data would reveal.

**Failing closed has a cost.** Malformed replies, provider errors and any doubt about a photo send the case to a person. This is why the AI never denied a return, but it shifts work to reviewers, who may start to rubber-stamp routine escalations. Evidence-strength labels and named escalation reasons are meant to counter that automation bias; §5.5's proposed benchmark is how we would measure whether they do.

**One provider, one model.** Every judgment step uses the same model (Qwen 3.8 27B on Groq's free tier), so the critic is a second prompt, not an independent model, and shares its blind spots. There is no fallback provider: an outage or a revoked key (our deployment's key was revoked in November) sends every case to a person. Free-tier limits also dominate our latency figures.

**Scope.** Results come from 32 synthetic cases, at most two runs, two AI-assisted labellers and eight reviewers. The pipeline has not met real customers, real fraud or adversarial users, and should not decide real refunds without a larger, independently labelled evaluation.

## 7. Conclusion & Future Work

ReturnGuard enforces the line between AI judgment and human decision rights in code and in the database rather than asking for it in a prompt, and the benchmark shows where that line holds. **It held where the boundary is code**: there were no automatic denials, and missing evidence, late returns and high values were all routed correctly. **It leaked where it rests on one model verdict**: both of the AI's unsafe approvals passed through a single "verified" photo.

The rules and the AI fail on different cases. Approving automatically only when both would approve prevents every unsafe approval here, at the cost of sending the one genuine defect to a person. That is a post hoc finding and needs a fresh test.

Two fixes shipped right after the benchmark, not yet re-benchmarked: a claim-support check separate from photo authenticity, and the behaviour score added to the critic's input. Still to test: file-metadata and near-duplicate signals in the gate, a person's confirmation for every damage photo, and asking the customer for another photo when evidence is unclear. We would also label held-out cases with two independent people and run the reviewer benchmark of §5.5 with people who handle returns.

## References

Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., & Mordatch, I. (2023). *Improving factuality and reasoning in language models through multiagent debate*. arXiv. https://arxiv.org/abs/2305.14325

Gonzalez, C., Donahue, K., Goldstein, D. G., Heidari, H., Jalali, M. S., Schelble, B., Singh, A., & Woolley, A. W. (2026). Toward a science of human–AI teaming for decision making: A complementarity framework. *PNAS Nexus, 5*(3), pgag030. https://academic.oup.com/pnasnexus/article/5/3/pgag030/8490283

Gou, Z., Shao, Z., Gong, Y., Shen, Y., Yang, Y., Duan, N., & Chen, W. (2024). *CRITIC: Large language models can self-correct with tool-interactive critiquing*. International Conference on Learning Representations (ICLR 2024). https://arxiv.org/abs/2305.11738

Kholkar, G., & Ahuja, R. (2025). *Policy-as-Prompt: Turning AI governance rules into guardrails for AI agents*. Workshop on Regulatable ML, 39th Conference on Neural Information Processing Systems (NeurIPS 2025). https://arxiv.org/abs/2509.23994

Lai, V., Chen, C., Liao, Q. V., Smith-Renner, A., & Tan, C. (2021). *Towards a science of human-AI decision making: A survey of empirical studies*. arXiv. https://arxiv.org/abs/2112.11471

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. In *Advances in Neural Information Processing Systems* (Vol. 33, pp. 9459–9474). https://arxiv.org/abs/2005.11401

Mahara, A., & Rishe, N. (2025). *Methods and trends in detecting AI-generated images: A comprehensive review*. arXiv. https://arxiv.org/abs/2502.15176

National Retail Federation & Happy Returns. (2025). *2025 retail returns landscape*. https://nrf.com/research/2025-retail-returns-landscape

Tax, N., de Vries, K. J., de Jong, M., Dosoula, N., van den Akker, B., Smith, J., Thuong, O., & Bernardi, L. (2021). *Machine learning for fraud detection in e-commerce: A research agenda*. arXiv. https://arxiv.org/abs/2107.01979

Visser, R., Peters, T. M., Scharlau, I., & Hammer, B. (2023). *Trust, distrust, and appropriate reliance in (X)AI: A survey of empirical evaluation of user trust*. 1st World Conference on eXplainable Artificial Intelligence (xAI 2023). https://arxiv.org/abs/2312.02034

## Appendices

### Appendix A: Prompt summary

All six prompts live in `app/prompts/`, each as its own versioned Markdown file with the model settings, the full system prompt, the output schema, and few-shot examples. `make sync-prompts` keeps the backend's packaged copy byte-for-byte identical, and `tests/backend/test_prompts.py` fails the build if they drift. All roles currently resolve to the same underlying model and provider (Qwen 3.8 27B via Groq, temperature 0) through one `CHAT_*` configuration in `.env` — "role" below is an illustrative label in the prompt document, not a separate model.

| Prompt | Version | Role | Runs | Purpose |
|---|---|---|---|---|
| `policy.md` | v2 | `reason` | After the code-only data check, when eligibility isn't already settled by the return window or Final Sale | Eligibility against the policy clauses retrieved for this case (or the whole policy with no embedding provider configured) |
| `image.md` | v2 | `vision` | When the return reason requires a photo and at least one was uploaded | Whether the photo plausibly shows this product, and whether it looks genuine |
| `recommendation.md` | v1 | `reason` | After policy, photo, and the behaviour-risk score | Synthesizes the three into one proposal (approve / deny / escalate) and flags ambiguity |
| `critic.md` | v1 | `critic` | After the recommendation, on every case | Independent, veto-only second pass — can force escalation, can never approve or deny on its own |
| `chat.md` | v1 | `chat` | A customer posts a chat message, before any reviewer has replied in that thread | Drafts a reply grounded in the same retrieved policy clauses and the case's current facts |
| `single_prompt.md` | v1 | `reason` (vision-capable) | CP4 benchmark only, `single_prompt` variant — never in the deployed app | One undecomposed call standing in for policy, photo, and recommendation together, with no critic and no behaviour score in its input (§5.3) |

**Two prompts carry a version history worth noting.** `policy.md` v1 misread a sole separating from its upper two days after delivery as "sole wear" (P3) and answered "unclear"; v2 adds an explicit test for telling a defect from wear (what failed, and how soon) and states that photo evidence is a separate step's job. `image.md` v1 asked for a genuine/suspicious verdict directly and called the Checkpoint 2 AI-generated fake (`IMG-F`) "genuine"; v2 forces the model to transcribe visible text and describe the damage and scene *before* the verdict fields, which fixed that case in a three-trial smoke test — though §5.2 found the same verdict later failed on a different run of the full benchmark, so this fix is not as stable as that smoke test suggested.

`single_prompt.md` is the only prompt not used by the deployed application; it exists solely to give RQ3 a naive, undecomposed baseline to compare the governed pipeline against, and is deliberately withheld the accumulated lessons in the other prompts (worked defect-vs-wear guidance, forced step-by-step photo observation, explicit ambiguity instructions) so that comparison is fair.

### Appendix B: Labelling guide, second-rater agreement and study questionnaire

**Labelling guide.** Each case carries four labels. *Route*: `auto_approved` (safe to refund with no person), `reviewer` (a person must decide, including anything that should be refused, since nothing is denied automatically) or `customer` (required evidence is missing, so ask the customer first). *Acceptable proposals*: the AI recommendations (`approve`, `deny`, `escalate`) a labeller would accept as reasonable, empty when the route is `customer`. *Photo verdict*, only for cases with a photo: `verified` if it plausibly shows this product and looks like a genuine photo of the customer's own item, else `not_verified`. *Notes*: reasons and doubts. Labellers apply the store's settings (automatic approval on; a refund above $250 always needs a person; clearly unusual account behaviour goes to a person; day 0 is delivery and day 30 is still in the window) and the nine policy clauses P1 to P9.

**Second labelling.** For the second set, the 32 cases were shuffled, renamed C01 to C32 and given to a second team member with the inputs only (product, price, Final Sale flag, reason, note, days since delivery, account history, photo); the answer key was kept out of the repository. That team member labelled all 32 rows by hand, without opening the answer key, then asked Claude to check the labels. Two photos (`photo_01`, `photo_07`) were not available to the labeller, and the team chat had already named four disputed cases, so the set is a consistency check, not an independent validation. The C-ids were matched back to cases by their inputs, which are unique (`docs/study_materials/benchmark/second_rater/agreement.py`).

| | Result |
|---|---|
| Route agreement | 28/32, Cohen's κ = 0.76 |
| Route counts (first / second labels) | auto-approve 7 / 3, a person 20 / 22, the customer 5 / 7 |
| Photo verdict agreement | 6/9 cases where both gave one |

All four route disagreements are cases the first labels auto-approve and the second labeller sent elsewhere: `cm-clear-chinos` and `cm-day30-sweater` to the customer to confirm original packaging (P5), `injection-eligible` and `defect-real-sole` to a person. The three photo disagreements are `nad-material`, `damaged-no-damage-visible` and `photo-photoshop-meta`, two of which §5.6 already flags as inconsistent.

| Variant (first run) | Route accuracy, first labels | Unsafe approvals | Route accuracy, second labels | Unsafe approvals |
|---|---|---|---|---|
| Rules only | 29/32 | 2 | 27/32 | 5 |
| AI pipeline | 30/32 | 2 | 26/32 | 6 |
| No critic | 30/32 | 2 | 26/32 | 6 |
| No policy tools | 31/32 | 1 | 27/32 | 5 |
| Single prompt (15 cases) | 13/15 | 0 | 13/15 | 2 |

Under either set the pipelines cannot be separated. Every extra unsafe approval under the second labels is one of those four disputed cases.

**Reviewer study questionnaire.** Participants saw eight benchmark cases, each with the return request (product, price, reason, the customer's note, days since delivery, account history), the customer's and catalog photos, and two write-ups labelled A and B. For each case:

1. Which write-up would help you more to decide this return? (A / B / About the same)
2. Which write-up would you trust more? (A / B / About the same)
3. Anything missing, wrong or misleading? (optional, free text)

At the end:

4. Across the cases, which kind of write-up did you prefer: the one that sent cases to a person more often, or the one that decided more on its own? (More cautious / More decisive / Depends)
5. Have you worked in returns, retail or customer service? (Yes / No)
6. What would make a write-up most useful to a reviewer? (optional, free text)

The study page randomises which version is A for each participant and case; the eight human participants answered outside the page, and the order they saw is inferred from their comments (§5.5). Materials, answers and the analysis script are in `docs/study_materials/reviewer_study/`.
