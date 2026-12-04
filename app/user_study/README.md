# User study: which write-up is better?

A blind, side-by-side comparison of three systems' write-ups on the same return
requests, in the style of a chatbot arena. It follows the instructor's Checkpoint 3
suggestion to focus on the reviewer and compare outputs across prompting strategies
and models, and it replaces the earlier reviewer study
(`docs/study_materials/reviewer_study/`), whose answers were collected outside the
page and whose A/B order had to be inferred. Here every answer is stored with the
order the participant actually saw.

- **Take part:** `/user-study` on the live site (no account).
- **Live results:** `/user-study/results` (public, no password).

## The three systems

| Id | System | Benchmark results file |
|---|---|---|
| `qwen` | The full review pipeline, Qwen 3.8 27B for every step | `model_current.jsonl` |
| `gpt_oss` | The same pipeline, gpt-oss-120b for the text steps; photos stay on Qwen (gpt-oss has no vision) | `model_gpt_oss_120b.jsonl` |
| `single` | The single-prompt baseline: one call replaces the policy, photo and recommendation steps | `single_prompt.jsonl` |

The two pipelines ran on the same code, so they differ only in the text model:

```sh
# from app/
make benchmark VARIANT=model ARGS="--name model_current"
CHAT_MODEL=openai/gpt-oss-120b CHAT_EXTRA_BODY='{"reasoning_effort": "low"}' \
VISION_MODEL=qwen/qwen3.8-27b VISION_EXTRA_BODY='{"reasoning_effort": "none"}' \
  make benchmark VARIANT=model ARGS="--name model_gpt_oss_120b"
```

The single-prompt baseline ran on 15 of the 32 cases, so it appears in fewer pairs.

## Protocol

Each session shows up to 8 cases the participant hasn't answered, in random order.
For each case the page picks two of the systems that have a write-up for it, at
random, and shows them as **Response A** and **Response B** in random order. The
system names are never shown during the study.

Participants see the return request (product, price, reason, the customer's note,
days since delivery, account age and history) and the customer's photo, then each
response's recommended action, its reasoning and its photo assessment. For each case
they answer:

1. **Which response is better?** A is better / B is better / About the same / Both are bad
2. **Which would you trust enough to act on?** A / B / Both equally / Neither
3. **Anything missing, wrong or misleading?** Optional free text, up to 1,000 characters.

Answers are anonymous: the browser keeps a random participant id, and nothing else
about the person is collected. One answer per participant and case; sending it again
replaces it. Comments are shown on the public results page with emails, phone
numbers, street addresses and introduced names masked.

## Analysis

`/user-study/results` computes, live from every stored answer:

- **Win rate per system:** wins / (wins + losses), with a 95% Wilson interval. Ties
  and "both bad" are reported separately, not as half-wins.
- **Head to head per pair:** better-counts, ties, both-bad, the trust counts, and a
  two-sided exact sign test on the answers that picked a side.
- **Per case:** each system's wins out of the comparisons it appeared in.
- **All comments**, newest first, with the system the participant preferred.

Each answer is counted as an independent observation; with several answers per
person the p-values overstate the evidence. The raw JSON is
`GET /api/user-study/results`.

## Where the code lives

This folder holds the study's own tooling; the deployed parts live where the app
serves them from.

| Part | Path |
|---|---|
| Builds the cases from the benchmark results | `app/user_study/build_items.py` |
| The cases and photos the page loads (generated) | `app/frontend/public/user-study/` |
| Study page and results page | `app/frontend/src/app/user-study/` |
| API: `POST /api/user-study/votes`, `GET /api/user-study/results` | `app/backend/src/returnguard/routers/user_study.py` |
| Table `user_study_votes` | `app/backend/src/returnguard/models.py`, migration `0007` |
| Tests | `tests/backend/test_user_study.py` |

## Updating the cases

After a benchmark run changes, rebuild and redeploy the frontend:

```sh
python3 app/user_study/build_items.py
```

A case is included when at least two systems produced a write-up for it (cases sent
back to the customer before any model ran have none) and its photo, if any, is in
git. Photos kept out of git, such as third-party catalog images, are never published
on the public page. Rebuilding while answers exist is fine as long as case ids stay
the same; changing a case's write-ups mid-study mixes two versions in its results.

## Deploying

1. Apply migration `0007` to the production database (`make migrate` with the
   production `DATABASE_URL_UNPOOLED`).
2. Deploy the backend, then the frontend.
3. Open `/user-study` and `/user-study/results` on the live site to check.
