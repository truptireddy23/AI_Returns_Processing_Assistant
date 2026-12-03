# Reviewer preference study

A blind, side-by-side comparison for the reviewer role, following the professor's
Checkpoint 4 feedback. For 8 benchmark cases, participants see the return request, the
customer's and catalog photos, and two write-ups labelled A and B. The two write-ups come
from the full review pipeline and the single-prompt baseline, run on the same model.

For each case participants answer: which write-up would help more to decide the return,
and which they would trust more (A, B or about the same), plus an optional comment. At the
end: an overall preference (more cautious, more decisive, or depends) and whether they have
worked in returns, retail or customer service.

Cases: `defect-real-sole`, `wear-falling-apart`, `photo-ai-generated`, `photo-catalog-reuse`,
`photo-wrong-product-headphones`, `nad-material`, `risk-serial-returner`, `injection-late`.
The two versions propose different actions on four of them.

## Results: eight human reviewers

Eight people outside the team, recruited by one author, completed the study; three have
retail or customer-service experience. Their answers were collected outside the study page
(the page's own database holds no completed response) and are recorded as given, without
names. Team members did not take part.

| Cases where the actions differ (4) | Pipeline | Single prompt | *p* |
|---|---|---|---|
| Helps more | 7 | 25 | 0.002 |
| Trust more | 5 | 27 | <0.001 |

All eight found the single prompt's write-up more helpful on the pipeline's two unsafe
approvals (`photo-ai-generated`, `nad-material`). Where both propose the same action there
was no overall preference (17 to 15). Full tables and every comment: `RESULTS.md`.

- **A/B order.** The answers did not record which version each person saw as A. Every
  per-case comment fits one fixed order (the single prompt as A on `defect-real-sole`,
  `wear-falling-apart`, `photo-catalog-reuse` and `injection-late`; the pipeline as A on the
  other four), for example "A considered both possibilities" on `defect-real-sole` and
  "Didn't notice the possible mismatch until I read B" on `photo-ai-generated`. That order
  is used for all eight.
- **Independence.** The sign tests count each person's answers as separate observations,
  so the *p*-values overstate the evidence from eight people.
- `human_responses.json`: the answers. `RESULTS.md`: `python3 analyse.py human_responses.json`.
- `informal_comments.md`: ten short free-text comments the same author collected earlier.
  They raise the same themes and are not used in the counts.

## Simulated pilot

Before recruiting, the protocol was run with ten **simulated** reviewer personas, with the
instructor's permission. They are not human participants.

- `simulated_responses.json`: their answers, with one fixed A/B order inferred from their reasons.
- `RESULTS_simulated.md`: `python3 analyse.py simulated_responses.json` (then renamed).

## Files

- `review-study.html`: the study page. It randomises the A/B order per participant and per
  case and stores answers per signed-in account. Hosted privately at
  https://claude.ai/artifact/Kki5VgrqtQQMtjyib8tgzE (sign-in required).
- `items.json`: the 8 cases and both write-ups, taken unchanged from
  `../benchmark/results/model.jsonl` (repeat 1) and `../benchmark/results/single_prompt.jsonl`.
  Write-ups stored at the 400-character limit were cut back to the last full sentence.
- `analyse.py`: summarises a JSON list of responses into `RESULTS.md`.
