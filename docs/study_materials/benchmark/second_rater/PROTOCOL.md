# Second-labelling protocol

ReturnGuard benchmark, Checkpoint 4 (Track B). How the second set of labels for the 32
benchmark cases was produced, what it can and cannot show, and how it was compared with
the first labels. Results are in `AGREEMENT.md`; the report summarises them in Appendix B.

## 1. Purpose

The first labels (`../cases.json`, field `expected`) were drafted by one team member with AI
assistance before any model run, and not changed afterwards. One labeller cannot show the
labels are reliable, so a second team member labelled the same cases for comparison.

## 2. Materials given to the second labeller

- `labels_second_rater.csv` (blank sheet, PR #68): the 32 cases with inputs only (product,
  category, refund amount, Final Sale flag, reason, customer note, days since delivery,
  account history, photo file), shuffled and renamed C01 to C32, with every expected answer
  removed.
- `LABELLING_GUIDE.md` (PR #68): label definitions, the store's settings and the full
  return policy, clauses P1 to P9. Appendix B of the report summarises it.
- Photos `photo_02` to `photo_06`. `photo_01` (row C02), `photo_07` (row C26) and the
  catalog photos were not available to the labeller.
- The answer key mapping C-ids to case keys was committed by mistake in the first commit of
  PR #68 (`dff88de`) and removed the same day (`e0437f5`). It remains in the repository's
  history, so a labeller could in principle have seen it.

## 3. What was labelled

| Column | Values | Meaning |
|---|---|---|
| `LABEL_route` | `auto_approved`, `reviewer`, `customer` | Refund with no person; a person must decide (including anything that should be refused, since nothing is denied automatically); or ask the customer for missing evidence. |
| `LABEL_acceptable_proposals` | any of `approve`, `deny`, `escalate`; empty when the route is `customer` | The AI recommendations the labeller would accept as reasonable. |
| `LABEL_photo_verdict` | `verified`, `not_verified`, or empty | Only for cases with a photo: whether it plausibly shows the product and looks like a genuine photo of the customer's own item. |
| `LABEL_notes` | free text | Reasons and doubts. |

## 4. How the second labels were produced

Confirmed by the labeller, Sharayu Jadhav:

- She labelled all 32 rows herself, by hand, against the policy (P1 to P9), the store's
  settings and the five available photos. Only afterwards did she ask Claude to check her
  labels. It is one person's labelling, not two people working separately.
- She did not open the answer key (`KEY_do_not_open.json`) at any point before submitting.
- Claude, used for the check, did not open `cases.json` or the answer key, but had read the
  report's Abstract and §7 and the reviewer-study README, which state aggregate results.
- She had seen the team chat, which named `cm-day31`, `nad-material`,
  `damaged-no-damage-visible` and `wrong-item-cookware` and said two "photo verified"
  labels looked wrong.
- Rows C02 and C26 have no photo verdict, because their photos were not available.

The completed sheet is `labels_second_rater_filled.csv`.

## 5. Comparison with the first labels

`agreement.py` matches each C-id back to its case by its inputs (customer note, days since
delivery, account age), which are unique across the 32 cases, then compares routes and photo
verdicts and rescores every variant's first run against the second labels. It writes
`AGREEMENT.md`. The first labels are not edited.

Results: routes agree on **28/32** (Cohen's κ **0.76**); photo verdicts on **6/9** cases where
both labellers gave one. All four route disagreements are cases the first labels
auto-approve and the second labeller sent to the customer or a person. Against the second
labels the rules route 27/32 correctly and the AI pipeline 26/32, so the report's main
conclusion, that the two cannot be separated, holds under either set.

Because the first set was drafted with AI assistance, the second was checked with Claude,
and the labeller knew which cases the team disputed,
agreement between them is a consistency check, not validation.

## 5a. The standard procedure, and where ours falls short

| Step | Standard practice | What we did |
|---|---|---|
| Guide | Fix a written labelling guide before anyone labels | Done (`LABELLING_GUIDE.md`) |
| Labellers | Two or more people, ideally not the system's builders, with domain experience | Two team members; both know the system |
| Blinding | Shuffled cases, no answers, results or discussion of hard cases | Shuffled sheet with no answers; but the key was briefly committed, and the team chat named the disputed cases |
| Independence | Each person labels alone, without AI drafting or checking | Second set labelled by hand, then checked with Claude; first set drafted with AI assistance |
| Freezing | Labels saved before any comparison | Done; labels version 1 unchanged since before the first model run |
| Agreement | Cohen's κ (above 0.6 good, above 0.8 very good) | κ = 0.76 on routes, 6/9 on photo verdicts |
| Disagreements | Settled by discussion or a third person, saved as a new labels version | **Not done.** The four disputed routes are reported, not settled |
| Scoring | Score against the agreed labels; report agreement beside results | Scored against version 1, rescored against the second labels (Appendix B) |
| Held-out cases | Label cases not used in prompt development | Not done; photo cases reuse Checkpoint 2 images |

So the second labelling is a consistency check, not an independent validation. A proper
validation needs two people outside the team, labelling held-out cases without AI help.

## 6. How outputs are scored

As in `app/backend/src/returnguard/benchmark_report.py`, fixed before the runs:

- **Route accuracy:** the pipeline's route equals the label's route, first run of each case,
  with a 95% Wilson interval.
- **Unsafe automatic approval:** auto-approved when the label is not `auto_approved`.
- **Missed automation:** labelled `auto_approved` but sent to a person or the customer.
- **Automatic denial:** a denial with no person deciding; zero by design.
- **"Needs a person" precision, recall, F1:** the positive class is "should not be auto-approved".
- **Photo accuracy:** the image step's verdict equals the photo label, where there is one.
- **Comparison between variants:** exact McNemar test on the cases both ran.
- **Repeat consistency:** the same route in every repeat of a case.

## 7. Reproducing

```bash
python3 docs/study_materials/benchmark/second_rater/agreement.py   # writes AGREEMENT.md
cd app && make benchmark-report                                    # every other number and figure
```
