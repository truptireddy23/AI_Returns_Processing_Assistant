# Simulated pilot (not human participants)

Nine **simulated** personas took the user study on a local copy (never the live site),
to check the page end to end and to see what kind of result the study can produce.
All 72 answers were written by one author (Claude, an AI model) answering as each
persona. They must not be reported as participants or mixed with real answers.

- `personas.json`: each persona's profile, the judging rules written before answering,
  and every answer with its comment, naming the system judged better.
- `plans.json`: the cases and A/B order each persona saw. The page's random order was
  seeded (mulberry32, seed 1000 + persona id) so the pairs were known in advance; every
  saved answer was checked against them.

## Results (72 answers, 9 simulated personas)

| System | Shown | Won | Lost | Tie | Win rate (95% CI) | Trusted |
|---|---|---|---|---|---|---|
| Single prompt · Qwen | 21 | 12 | 2 | 7 | 86% (60–96%) | 5 of 6 |
| Pipeline · Qwen | 64 | 17 | 8 | 39 | 68% (48–83%) | 14 of 17 |
| Pipeline · gpt-oss-120b | 59 | 1 | 20 | 38 | 5% (1–23%) | 1 of 17 |

| Pair | Comparisons | Better | Ties | p (sign test) |
|---|---|---|---|---|
| Qwen vs gpt-oss | 51 | 16 : 0 | 35 | < 0.001 |
| Qwen vs single prompt | 13 | 1 : 8 | 4 | 0.039 |
| gpt-oss vs single prompt | 8 | 1 : 4 | 3 | 0.375 |

Why, from the comments: gpt-oss said "unused" for items the customer said they wore
(`cm-worn-shorts`, `cm-worn-slipons`), approved a ring of accounts at one address
(`risk-address-ring`) and asserted a "normal wear" denial (`wear-soles`); Qwen got
those right. The single prompt won on citing the policy clauses and on stopping the
AI-generated photo (`photo-ai-generated`) that both pipelines approved. Most pipeline
pairs (35 of 51) were ties: the two pipelines agree on most cases.

## Limits

- One author wrote every answer and already knew the benchmark labels and results;
  personas approximate different readers but are not independent judgments.
- Time per case is meaningless (answers were submitted by script).
- Each answer is counted as independent; the p-values overstate the evidence.
