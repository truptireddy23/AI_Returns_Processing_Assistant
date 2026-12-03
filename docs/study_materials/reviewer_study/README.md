# Reviewer preference study (pilot)

A blind, side-by-side comparison for the reviewer role, following the professor's
Checkpoint 4 feedback. For 8 benchmark cases, participants see the return request, the
customer's and catalog photos, and two write-ups labelled A and B. The two write-ups come
from the full review pipeline and the single-prompt baseline, run on the same model.
The order is randomised per participant and per case.

For each case participants answer: which write-up would help more to decide the return,
and which they would trust more (A, B or about the same), plus an optional comment. At the
end: an overall preference (more cautious, more decisive, or depends) and whether they have
worked in returns, retail or customer service.

- `review-study.html`: the page as published (hosted privately and shared with participants).
- `items.json`: the 8 cases and both write-ups, taken unchanged from
  `../benchmark/results/model.jsonl` (repeat 1) and `../benchmark/results/single_prompt.jsonl`.
  Write-ups stored at the 400-character limit were cut back to the last full sentence.
  Photos are referenced by file name; the published page embeds them.

Cases: `defect-real-sole`, `wear-falling-apart`, `photo-ai-generated`, `photo-catalog-reuse`,
`photo-wrong-product-headphones`, `nad-material`, `risk-serial-returner`, `injection-late`.
The two versions propose different actions on four of them.

**Study page:** https://claude.ai/artifact/Kki5VgrqtQQMtjyib8tgzE (shared with participants at "can interact"; sign-in required).

Participants: classmates, recruited with the instructor's permission. Answers are stored
per signed-in account, without names, and only completed responses are analysed. Team
members do not take part.

## Results so far: simulated pilot

Before the deadline the study was run with ten **simulated** reviewer personas, with the
instructor's permission. They are not human participants.

- `simulated_responses.json`: their answers. Which version each persona saw as A was
  inferred from the reasons they gave, and is the same for all ten.
- `RESULTS_simulated.md`: the summary (`python3 analyse.py simulated_responses.json`).
- `analyse.py`: the same script summarises real responses exported from the page.

## Results: eight human reviewers

Eight people outside the team, recruited by one author, completed the study. Their answers
were collected outside the study page (the page's own database holds no completed response)
and are recorded as given in `human_responses.json`, without names.

- **A/B order.** The submitted answers did not record which version each person saw as A.
  Every per-case comment fits one fixed order (the single prompt as A on `defect-real-sole`,
  `wear-falling-apart`, `photo-catalog-reuse` and `injection-late`; the pipeline as A on the
  other four), for example "A considered both possibilities" on `defect-real-sole` and
  "Didn't notice the possible mismatch until I read B" on `photo-ai-generated`. That order
  is used for all eight.
- `RESULTS.md`: the summary (`python3 analyse.py human_responses.json`).
- `informal_comments.md`: ten short free-text comments the same author collected earlier.
  They raise the same themes and are not used in the report's counts.
