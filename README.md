# ReturnGuard - AI Returns Processing Assistant
A governed, human-centered Generative AI system that reviews e-commerce returns: the AI handles clear-cut cases, and a person owns every denial and every judgment call.

---

## Table of Contents

- [Team Members & Roles](#team-members--roles)
- [Problem Statement & Motivation](#problem-statement--motivation)
- [Target Users & Core Tasks](#target-users--core-tasks)
- [Competitive Landscape](#competitive-landscape)
- [Initial Concept & Value Proposition](#initial-concept--value-proposition)
- [Checkpoint 2: Prompt-Based Validation](#checkpoint-2-prompt-based-validation)
- [Checkpoint 3: Working Implementation & Demo](#checkpoint-3-working-implementation--demo)
- [Checkpoint 4: Evaluation & Final Report](#checkpoint-4-evaluation--final-report)
- [Milestones Roadmap](#milestones-roadmap)
- [Repository Structure](#repository-structure)

---

## Team Members & Roles

| Name | Domain Responsibility | Contact |
|---|---|---|
| Aditya Kamath | Systems & AI Architecture — Pipeline design, code governance gate, infrastructure | kamath6@illinois.edu |
| Trupti Reddy | Frontend — Next.js shop interface and reviewer dashboard | tdreddy2@illinois.edu |
| Avni Wadhwani | ML/Data — risk model, image matching, and policy RAG | avniw2@illinois.edu |
| Sharayu Jadhav | Literature Review, Evaluation & QA — research synthesis, testing, and evaluation | sjadhav5@illinois.edu |


---

## Problem Statement & Motivation

Every return an online retailer receives forces a judgment call: is this a legitimate return, or fraud and policy abuse? Getting that call wrong is costly in both directions — wave abuse through and it erodes margins; wrongly deny a legitimate customer and it erodes trust and loyalty. Both sides of that tension are documented in the industry's own numbers.

**Scale and cost**
- Total U.S. retail returns are projected to reach **$849.9B in 2025** — **15.8%** of total annual sales — up from $309B in 2019, as returns have shifted from a back-office cost to a central driver of retail profitability.
- Online orders return at a much higher rate than the overall average: **19.3%** of e-commerce sales are expected to be returned in 2025.

**Fraud and abuse**
- **9%** of all returns are estimated to be outright fraudulent (excluding bracketing and wardrobing) — nearly 1 in every 10.
- **62%** of consumers admit to at least one return behavior that is costly to retailers or abuses their policies (bracketing, wardrobing, decoy returns, empty-box claims), and **45%** say it's acceptable to "bend the rules" when returning items — rising to 66% among Gen Z.
- Fraud is also getting more sophisticated: retailers rank overstated return quantities, decoy/counterfeit items, empty-box ("box of rocks") returns, and label/tracking-ID tampering among the most prevalent tactics they track.

**The customer-trust side of the same coin**
- **57%** of shoppers say they will stop shopping with a retailer after being charged for a return — up sharply from 40% in 2024.
- **71%** say a poor returns experience makes them less likely to shop with that retailer again (up from 67%), and 80% tell friends and family about a bad returns experience.
- **72%** of merchants now charge for at least one return method to manage cost and fraud (up from 66% in 2024) — but of those, 47% report an increase in customer complaints and 37% report losing customers over it.

**Where current tools fall short**
- **85%** of merchants already use AI/ML somewhere in their returns process to detect fraud — but only **45%** consider it truly effective on its own, and 40% call the results mixed. Automated fraud tooling is already widespread; it is not yet solving the problem.

*Source: National Retail Federation (NRF) & Happy Returns, a UPS Company, [2025 Retail Returns Landscape](https://nrf.com/research/2025-retail-returns-landscape) (fielded Aug–Sep 2025; n=2,006 consumers, n=358 merchant professionals at $500M+ revenue companies).*

Today, this judgment call is handled one of two ways, and both fail: **manual review** doesn't scale and is inconsistent across reviewers, while **rule-based policy engines** are too rigid to weigh nuanced evidence (photos, free-text reasons, order history) and end up punishing honest edge cases. Neither approach produces a record that holds up when a customer disputes a decision.

This matters *now* because the data shows both sides of the tension worsening at once: return volume, fraud sophistication, and consumers' own tolerance for "bending the rules" are all rising — while customer sensitivity to being wrongly charged or denied is rising even faster (57% walk away after a return fee, up from 40% in just one year). Retailers are not ignoring this: 85% already use AI somewhere in their fraud process. The gap is that those tools aren't explainable, aren't governed, and aren't reliably effective (only 45% rate them so). That's precisely the gap ReturnGuard is built to close — a system that reasons over the same nuanced evidence a skilled reviewer would, but does so consistently, explainably, and with a human still accountable for every denial.

---

## Target Users & Core Tasks

**Primary personas:**

1. **Trust & Safety Reviewer** — the internal analyst who triages flagged returns. Needs to move fast, but needs a clear, evidence-based explanation to act on rather than an opaque score.
2. **Customer** — the person submitting the return. Wants a quick, fair decision, and a guarantee that a real person reviews it if they're denied.
3. **Risk / Platform Team** — owns the return policy and compliance posture. Needs every automated decision to be policy-compliant, consistent, and auditable after the fact.

**Top tasks these users accomplish with ReturnGuard:**

1. **Submit and track a return** — a customer submits item, reason, and photo evidence, and gets a fast, explained decision.
2. **Review and resolve a flagged case** — a Trust & Safety reviewer opens a case the system routed to them (any denial), sees the full evidence trail and AI-generated rationale, and confirms or overturns it.
3. **Audit a past decision** — a risk/platform team member traces exactly which policy, evidence, and reasoning produced a given decision, end to end.

---

## Competitive Landscape

| Approach | How it works | Shortcomings |
|---|---|---|
| **Manual review queues** | Human agents eyeball flagged returns using judgment and a policy document. | Slow, doesn't scale with volume spikes (e.g. holidays); inconsistent across reviewers; no structured audit trail. |
| **Rule-based policy engines** | Hard-coded thresholds — e.g. "deny if return window > 30 days." | Can't weigh photo or behavioral evidence; rigid and punishes honest edge cases; produces no reasoning a customer can appeal to. |
| **Black-box fraud-scoring SaaS** | A vendor-supplied ML risk score gates the approve/deny decision. | Opaque — no human-readable rationale; typically no human-in-the-loop on denials; bias/fairness risk goes unchecked. |

None of these combine (a) reasoning over multi-modal, unstructured evidence, (b) an explainable, appealable rationale, and (c) a hard governance guarantee that a human confirms every denial. That combination is ReturnGuard's gap to fill — see `/literature/` for the supporting research and full citations.

---

## Initial Concept & Value Proposition

**ReturnGuard** is a governed multi-agent system that reviews e-commerce returns for fraud and policy violations using retrieval-grounded policy checks, image and behavioral analysis, and a human-in-the-loop safeguard on every denial — with full auditability built in.

**How a return moves through the system:**

A submitted return queues a Postgres job. A Python worker runs a data-quality check,
policy checks grounded in stored clauses, photo analysis when needed, behavior risk,
recommendation and critic steps. With `CHAT_API_KEY` configured, the judgment steps call
a real OpenAI-compatible model provider such as Groq. A deterministic governance gate
allows only eligible approvals and routes every proposed denial or uncertain case to a
person. The policy model can invoke read-only `search_policy` and `check_return_window` tools.
Python owns their retrieval/arithmetic and the final gate. The reviewer trace streams
step progress while provider responses assemble for validation.

**Why this needs GenAI, not a rules engine:**

- It reasons over unstructured evidence — photos, free-text reasons, order notes — that rule sets can't parse.
- It weighs several weak, sometimes-conflicting signals (policy fit, image match, behavioral risk) into a single judgment call.
- It produces a natural-language rationale for every decision, making it explainable and appealable rather than a bare score.

**Governance and auditability, by design:**

The implemented controls live in `pipeline/gate.py` and database constraints. An
append-only Postgres audit log, step traces (`agent_runs` / `agent_run_events`), structured
logs and the admin dashboard make decisions inspectable. OPA, ContextForge, Langfuse,
Prometheus/Grafana and a hash chain were proposal ideas and are not implemented. See
[architecture](docs/architecture.md), [observability](docs/observability.md), and
[installation](app/INSTALL.md) for the current system.

---

## Checkpoint 2: Prompt-Based Validation

We tested where today's AI tools can and cannot be trusted with return decisions, read the
failures through the human–AI complementarity framework of Gonzalez et al. (2026), and used
that evidence to refine the design.

**What we did**
- **Prompting study:** 5 theory-tagged scenarios (typical, edge, failure) run on ChatGPT,
  Claude, Gemini, and Qwen with identical prompts and photos — 24 scored runs.
- **Speed-dating interviews:** 8 interviews — 4 customers and 4 retail, support, or returns
  staff — shown the storyboard, the prototype, and real AI failures.
- **Analysis and design:** a gap matrix, a complementarity theory lens, prioritised features,
  design spec v1, and a clickthrough prototype.

**What we found**
- **0 of 4** AI tools detected an AI-generated damage photo — Gemini approved its own fake at 100%.
- **0 of 4** said a person must confirm a denial; two told a new employee to send it without approval.
- **3 of 4** confidently denied an ambiguous wear-vs-defect case; only open-weight Qwen escalated it.
- **7 of 8** interviewees said a person must make denials, and **7 of 7** asked distrusted a bare confidence score.

**What changed in the design (v0 → v1)**
- Evidence strength computed from the checks replaces the model's self-rated confidence.
- A separate photo authenticity check; unverified photos are never auto-approved.
- A rule-based data check runs before any AI and asks the customer for missing evidence.
- Ambiguous calls and every denial always go to a person, for a named reason.
- Customers can request a review; reviewers see where to look and can disagree in one click.

**Where to find it**

| Deliverable | File |
|---|---|
| Prompting protocol | [`validation/PROMPTING_PROTOCOL.md`](validation/PROMPTING_PROTOCOL.md) |
| Transcripts, scoring, screenshots | [`validation/transcripts/`](validation/transcripts/) |
| Gap analysis | [`validation/GAP_ANALYSIS.md`](validation/GAP_ANALYSIS.md) |
| Theory lens | [`validation/THEORY_LENS.md`](validation/THEORY_LENS.md) |
| Opportunity framing | [`validation/OPPORTUNITY_FRAMING.md`](validation/OPPORTUNITY_FRAMING.md) |
| Design specification (v1) | [`DESIGN_SPEC.md`](DESIGN_SPEC.md) |
| Clickthrough prototype | [`prototype/`](prototype/) — run `python3 -m http.server 8765` from the repo root, then open `http://localhost:8765/prototype/index.html` |
| Individual reflections | [`validation/reflections/`](validation/reflections/) |
| Slides | [`validation/ReturnGuard_Checkpoint2_Slides.pptx`](validation/ReturnGuard_Checkpoint2_Slides.pptx) |

---

## Checkpoint 3: Working Implementation & Demo

ReturnGuard now runs end to end with real model inference: a customer shops, checks out
with a test card, and submits a return; a Python worker runs the review pipeline; a
reviewer decides flagged cases; an admin tunes settings and reads the audit log.

**What is implemented**
- **Shop and returns (Next.js + FastAPI):** sign-up/sign-in with roles, catalog with real
  product photos, cart and test-card checkout, return submission with photo upload, live
  status page, and requests for another review.
- **Review pipeline:** rule-based data check → policy check grounded in stored clauses
  (optional pgvector retrieval) with `search_policy` / `check_return_window` tool calls →
  photo analysis → behavior risk → recommendation → independent critic → deterministic
  governance gate. Missing evidence returns `needs_info`; denials and uncertain cases always
  go to a person.
- **Reviewer workspace:** queue with claiming, case page with evidence, named escalation
  reason, streamed pipeline trace (latency, tokens, cost estimate, prompt version, tool calls),
  AI re-run, approve/deny with a cited clause, and AI-assisted chat with the customer.
- **Admin:** automation settings, dashboard metrics and an append-only audit log.
- **Safety:** PII masking before model calls, per-IP and per-account rate limits, upload
  limits, retries with escalation on provider errors, and a behavior-risk group audit.

Models: any OpenAI-compatible provider; the default is Qwen 3.8 27B on Groq. Without a
`CHAT_API_KEY` the app still runs on conservative rule-based steps. Hosting: Neon
(Postgres + Object Storage) and Vercel, or entirely local with Docker Compose.

**Run it**

```bash
cd app
make env       # creates app/.env from .env.example; add CHAT_API_KEY
make up        # db, api, worker, web
make migrate
make seed
```

Open http://localhost:3000. Seed accounts are in [`app/seed/users.json`](app/seed/users.json).
Full instructions: [`app/INSTALL.md`](app/INSTALL.md). `make check` runs lint, type checks
and the 309 backend tests.

**Where to find it**

| Deliverable | File |
|---|---|
| Source code | [`app/`](app/) — [`backend/`](app/backend/), [`frontend/`](app/frontend/) |
| Setup and config template | [`app/INSTALL.md`](app/INSTALL.md), [`app/.env.example`](app/.env.example) |
| Prompts, schemas, model settings | [`app/prompts/`](app/prompts/) |
| Run scripts | [`app/Makefile`](app/Makefile), [`app/docker-compose.yml`](app/docker-compose.yml), [`app/backend/requirements.txt`](app/backend/requirements.txt), [`app/frontend/package.json`](app/frontend/package.json) |
| Architecture and dataflow | [`docs/architecture.md`](docs/architecture.md), [`docs/diagrams/architecture.png`](docs/diagrams/architecture.png) |
| Use cases and test mapping | [`docs/use-cases.md`](docs/use-cases.md) |
| Observability | [`docs/observability.md`](docs/observability.md) |
| Safety and privacy | [`docs/safety_privacy.md`](docs/safety_privacy.md) |
| Tests | [`tests/`](tests/) |
| Verification record and bias audit | [`docs/evaluation/`](docs/evaluation/) |
| Demo runbook and forum post | [`docs/demo.md`](docs/demo.md), [`docs/forum-post.md`](docs/forum-post.md) |

---

## Checkpoint 4: Evaluation & Final Report

Both evaluation tracks, focused on the reviewer role as suggested at Checkpoint 3:

- **Track B (algorithmic):** a 32-case labelled benchmark of the deployed review pipeline
  against a rules-only baseline and a single-prompt baseline, with ablations of the critic,
  the policy tools (RAG) and the text model (Qwen 3.8 27B vs. gpt-oss-120b), plus error
  analysis of every failure.
- **Track A (user evaluation):** a blind side-by-side study in which eight people compared
  the pipeline's and the single prompt's write-ups, a live three-system study page, and a
  clearly labelled simulated study (nine personas, two LLM judges).

**Live application:** https://returnguard-shop.vercel.app (demo accounts are in
[`app/seed/users.json`](app/seed/users.json)). User study:
[`/user-study`](https://returnguard-shop.vercel.app/user-study), live results:
[`/user-study/results`](https://returnguard-shop.vercel.app/user-study/results).

**Headline results** (full detail in the [final report](docs/FINAL_REPORT.md))
- **Accuracy is a statistical tie.** The AI pipeline routed 30 of 32 cases correctly
  (93.8%), rules alone 29 (90.6%); exact McNemar *p* = 1.0. Both made 2 unsafe automatic
  approvals, and no run ever denied a return automatically.
- **Ablations:** removing the critic changed no outcome; removing the policy tools fixed one
  unsafe approval and added none.
- **The fixes, measured:** after two fixes from the error analysis, the pipeline on Qwen
  routed 31 of 32 with 1 unsafe approval (`photo-ai-generated`, still open).
- **Model choice:** the same code with gpt-oss-120b on the text steps routed 29 of 32 with 3
  unsafe approvals; it twice called worn items "unused". Every configuration accepted the
  AI-generated damage photo.
- **Reviewers:** where the two systems recommended different actions, eight people found the
  single prompt's write-up more helpful (25 to 7) and trusted it more (27 to 5). All eight
  found it more helpful on both of the pipeline's unsafe approvals.
- **Simulated study (not people):** two LLM judges preferred the Qwen pipeline's write-ups
  to the gpt-oss pipeline's 38 to 13, and the single prompt's to the Qwen pipeline's 14 to 5.

**Where to find it**

| Deliverable | File |
|---|---|
| Final report (3,500–4,500 words) | [`docs/FINAL_REPORT.md`](docs/FINAL_REPORT.md) |
| Benchmark dataset, runner, results and figures | [`docs/study_materials/benchmark/`](docs/study_materials/benchmark/), [`docs/figures/`](docs/figures/) |
| Prompts used in the benchmark | [`app/prompts/`](app/prompts/), summarized in Appendix A of the final report |
| Slides | [`docs/ReturnGuard_Checkpoint4_Slides.pdf`](docs/ReturnGuard_Checkpoint4_Slides.pdf) ([editable `.pptx`](docs/ReturnGuard_Checkpoint4_Slides.pptx)) |
| Reproduce the benchmark | [`app/INSTALL.md` § Reproduce the benchmark](app/INSTALL.md#reproduce-the-benchmark); `make benchmark-report` regenerates every number and figure |
| Second labelling and agreement | [`docs/study_materials/benchmark/second_rater/`](docs/study_materials/benchmark/second_rater/): 28/32 routes agree (κ = 0.76); Appendix B of the final report |
| Reviewer study (8 people) | [`docs/study_materials/reviewer_study/`](docs/study_materials/reviewer_study/): materials, answers, analysis script; questionnaire in Appendix B |
| Live three-system study and simulated judges | [`app/user_study/`](app/user_study/): protocol, item builder, simulated personas and LLM-judge runs |

## Milestones Roadmap

| Checkpoint | Target | Key Deliverables |
|---|---|---|
| **Checkpoint 1** | Project kickoff | Problem definition, literature review (8+ papers), formal proposal, GitHub repo structure, slide deck |
| **Checkpoint 2** | Prompt-based validation | Prompting study across 4 AI tools (24 runs), speed-dating interviews, gap analysis, complementarity theory lens (Gonzalez et al., 2026), prioritised features, design spec v1, clickthrough prototype |
| **Checkpoint 3** | Working implementation & live demo | Shop, returns, model-backed pipeline (data check → policy RAG with tools → image → behavior → recommendation → critic → governance gate), reviewer and admin UI, observability, safety docs, tests |
| **Checkpoint 4** (this deliverable) | Evaluation & final delivery | Track B benchmark (rules vs. pipeline vs. single prompt; critic, RAG and model ablations), Track A reviewer and live user studies, final report, live deployment |

---

## Repository Structure

```
├── README.md                  # This file — project landing page
├── LICENSE                    # MIT
├── DESIGN_SPEC.md             # Checkpoint 2 — personas, journeys, wireframes, traceability (v1)
├── /literature/               # Research papers & citation bibliography
│   ├── BIBLIOGRAPHY.md
│   └── papers/
├── /reflections/              # Checkpoint 1 individual reflections (1 file per student)
├── /proposal/                 # Formal project proposal document
│   ├── PROPOSAL.md
│   ├── ReturnGuard.pptx       # Checkpoint 1 slide deck
│   └── storyboard.png         # Storyboard of a return moving through the system
├── /validation/               # Checkpoint 2 — prompt-based validation
│   ├── PROMPTING_PROTOCOL.md  # Theory-tagged scenarios and prompts
│   ├── /transcripts/          # Outputs from ChatGPT, Claude, Gemini, Qwen (+ images, screenshots)
│   ├── /reflections/          # Individual validation notes, interviews, and storyboards
│   ├── GAP_ANALYSIS.md        # Empirical gaps + theoretical reading
│   ├── THEORY_LENS.md         # Complementarity discussion
│   ├── OPPORTUNITY_FRAMING.md # Prioritised requirements
│   └── ReturnGuard_Checkpoint2_Slides.pptx # Checkpoint 2 presentation
├── /prototype/                # Checkpoint 2 — clickthrough prototype (open prototype/index.html)
├── /app/                      # Checkpoint 3 — the working application (setup: app/INSTALL.md)
│   ├── /backend/              # FastAPI API + pipeline worker (Python, uv, Alembic)
│   ├── /frontend/             # Next.js shop, reviewer, and admin UI
│   ├── /prompts/              # Versioned prompts, output schemas, model settings
│   ├── /seed/                 # Synthetic demo data: products, policy, customers, demo orders,
│   │                          #   and the script that draws the product images
│   ├── /user_study/           # Checkpoint 4 — live three-system study, simulated personas and judges
│   ├── docker-compose.yml     # db (Postgres + pgvector), api, worker, web
│   ├── Makefile               # One command per operation (`make help`)
│   ├── INSTALL.md             # Local setup
│   └── .env.example           # Configuration template (no secrets)
├── /docs/                     # Checkpoint 3 documentation
│   ├── architecture.md        # System and dataflow (diagram in /diagrams/)
│   ├── use-cases.md           # User-flow walkthroughs mapped to tests
│   ├── observability.md       # Logging, traces, latency, token cost, errors
│   ├── safety_privacy.md      # PII masking, rate limits, guardrails, fallbacks
│   ├── demo.md                # Live-demo runbook
│   ├── forum-post.md          # Forum submission draft
│   ├── /evaluation/           # Verification record and behavior-risk audit
│   ├── FINAL_REPORT.md        # Checkpoint 4 — final report
│   ├── /figures/              # Checkpoint 4 — benchmark charts (SVG, with PNG copies)
│   ├── ReturnGuard_Checkpoint4_Slides.pdf  # Checkpoint 4 presentation (editable .pptx alongside it)
│   └── /study_materials/      # Checkpoint 4 — benchmark and reviewer-study materials
├── neon.ts                    # Neon services: Postgres + `return-photos` and `product-photos` buckets
├── /Photos/                   # (git-ignored) catalog photos to upload with `make product-photos`
├── /tests/                    # Backend unit + integration tests (pytest, 356 tests)
├── .github/workflows/ci.yml   # Lint, type check, tests, builds on every push and PR
└── (GitHub Projects & Issues) # Task assignment & milestone tracking
```
