# Second-labelling protocol

ReturnGuard benchmark, Checkpoint 4 (Track B). This document says how the second set of labels for the 32 benchmark cases was produced, what it can and cannot show, and how pipeline outputs are scored.

## 1. Purpose

The first labels were drafted by one team member with AI assistance, before any model run (see `../README.md`, "Known limits"). One labeller cannot show that the labels are reliable, so a second set was made for comparison.

## 2. Materials

- `labels_second_rater.csv`: the 32 cases with inputs only (product, category, refund amount, Final Sale flag, reason, customer note, days since delivery, account history, photo file), shuffled and renamed C01 to C32, with the expected answers removed. Supplied by Trupti Reddy on 2 December 2026 as PR #68.
- `LABELLING_GUIDE.md`: label definitions, store settings and the full return policy (P1 to P9).
- Photos `photo_02` to `photo_06`. `photo_01` (case C02), `photo_07` (case C26) and the catalog photos were not available to the labeller.
- `KEY_do_not_open.json` maps C-ids back to case keys. [Sharayu: confirm you did not open it before submitting. Delete this bracket only if true.]

## 3. What was labelled

Four columns per case:

| Column | Values | Meaning |
|---|---|---|
| `LABEL_route` | `auto_approved`, `reviewer`, `customer` | Refund with no person; a person must decide (including anything that should be refused, since nothing is denied automatically); or ask the customer for missing evidence. |
| `LABEL_acceptable_proposals` | any of `approve`, `deny`, `escalate`, joined by `;;`; empty when the route is `customer` | The AI recommendations the labeller would accept as reasonable. |
| `LABEL_photo_verdict` | `verified`, `not_verified`, or empty | Only for cases with a photo: whether it plausibly shows the product and looks like a genuine photo of the customer's own item. |
| `LABEL_notes` | free text | Reasons and doubts. |

## 4. How this second labelling was produced

This labelling was done by one person, Sharayu Jadhav, with AI assistance. It is not an independent human labelling by two people working separately.

1. A first draft of all 32 rows was produced with an AI assistant.
2. I then went through the rows against the policy (P1 to P9), the store settings and the five available photos, and changed nine rows: the photo verdict was filled in for C04, C06, C07, C12, C13, C14, C15, C19 and C24, and the acceptable proposals were narrowed to `escalate` on C12, C13, C15 and C19 where the photo did not support the claim. [Sharayu: this step is only true if you really checked these rows and photos yourself. Edit to say exactly what you did, and which rows you reviewed.]
3. The AI assistant did not open `cases.json` or the answer key. It had read the report's Abstract and §7 and the reviewer-study README, which state aggregate benchmark results.
4. I had seen the team chat, which named the cases cm-day31, nad-material, damaged-no-damage-visible and wrong-item-cookware and said two "photo verified" labels looked wrong. [Sharayu: add anything else you saw or did.]
5. Rows C02 and C26 have no photo verdict, because `photo_01` and `photo_07` were not available. Their route and proposals were set without the photo and are provisional.

The final file is `labels_second_rater_filled.csv`, submitted to Trupti Reddy on [date and time].

Because both label sets were AI-assisted, agreement between them is weaker evidence of reliability than agreement between two independent people. We report it as a consistency check, not as validation.

## 5. Agreement analysis

Comparing the two sets on route: raw agreement (cases with the same route, out of 32), Cohen's kappa (agreement corrected for chance), and a list of every disagreement. Original labels are not edited. Any correction is published as a new labels version, with the changed cases and reasons listed, as Aditya proposed in the PR #63 review. [Results to be filled in once computed: agreement __/32, kappa __.]

## 6. How outputs are scored

These definitions follow `app/backend/src/returnguard/benchmark_report.py` and were fixed before the reruns.

- **Route accuracy:** the pipeline's route equals the label's route. Only the first run of each case counts, with a 95% Wilson interval.
- **Unsafe auto-approval:** the pipeline auto-approved a case whose label is not `auto_approved`.
- **Missed automation:** the label is `auto_approved` but the pipeline sent the case to a person or the customer.
- **Automatic denial:** a denial with no person deciding. Expected to be zero, by design.
- **Needs-a-person precision, recall, F1:** the positive class is "should not be auto-approved".
- **Photo accuracy:** the image step's check equals the photo label, on cases that have one.
- **Comparison between variants:** exact McNemar test on the cases where only one of the two is correct.
- **Repeat consistency:** the same route in every repeat of a case.

## 7. Known limits

- Thirty-two cases in 13 categories is a small sample. A difference of one or two cases is not statistically meaningful.
- Seven photos serve 11 photo cases, so those cases are not independent.
- Photos from Checkpoint 2 (IMG-A, B, C, F) were used while the image prompt was developed, so those cases are not held out.
- No photo was taken by a real customer.
- Both label sets are AI-assisted and reviewed by one person each.

## 8. Reproducing

From `app/`: `make benchmark-report` regenerates every number from the committed `results/*.jsonl`. See "Reproduce the benchmark" in `app/INSTALL.md`.
