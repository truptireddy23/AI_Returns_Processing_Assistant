# Simulated user study with LLM judges: results

SIMULATED personas played by LLMs, not human participants. See README.md.

- Judge gpt-oss-20b (`openai/gpt-oss-20b`): 72 of 72 trials.
- Judge Qwen (`qwen/qwen3.8-27b`): 72 of 72 trials.

Win rate = wins / (wins + losses); ties and 'both bad' excluded. 95% Wilson intervals. Sign-test p-values treat every judgment as independent, which overstates the evidence (same personas and cases repeat).

## Judge: gpt-oss-20b (72 judgments)

### Per system

| System | Shown | Wins | Losses | Ties | Both bad | Win rate (95% CI) | Trusted alone | Trust tie | Trust neither |
|---|---|---|---|---|---|---|---|---|---|
| Pipeline (Qwen) | 64 | 18 | 9 | 35 | 2 | 67% (48%–81%) | 13 | 38 | 5 |
| Pipeline (gpt-oss-120b) | 59 | 7 | 17 | 33 | 2 | 29% (15%–49%) | 5 | 36 | 5 |
| Single prompt (Qwen) | 21 | 6 | 5 | 10 | 0 | 55% (28%–79%) | 6 | 10 | 2 |

### Head to head

| Pair (X vs Y) | Comparisons | X better | Y better | Tie | Both bad | p (exact sign test, ties excluded) |
|---|---|---|---|---|---|---|
| Pipeline (Qwen) vs Pipeline (gpt-oss-120b) | 51 | 16 | 4 | 29 | 2 | 0.012 |
| Pipeline (Qwen) vs Single prompt (Qwen) | 13 | 2 | 5 | 6 | 0 | 0.453 |
| Pipeline (gpt-oss-120b) vs Single prompt (Qwen) | 8 | 3 | 1 | 4 | 0 | 0.625 |

### Per persona

| Persona | Trials | Picked Qwen pipeline | Picked gpt-oss pipeline | Picked single prompt | Tie | Both bad | Trusted neither |
|---|---|---|---|---|---|---|---|
| 1. Maya | 8 | 2 | 1 | 0 | 5 | 0 | 0 |
| 2. Daniel | 8 | 1 | 0 | 0 | 6 | 1 | 1 |
| 3. Priya | 8 | 2 | 0 | 1 | 5 | 0 | 1 |
| 4. Jordan | 8 | 4 | 2 | 0 | 2 | 0 | 0 |
| 5. Linda | 8 | 1 | 1 | 3 | 3 | 0 | 0 |
| 6. Marcus | 8 | 1 | 2 | 2 | 3 | 0 | 0 |
| 7. Sofia | 8 | 2 | 0 | 0 | 6 | 0 | 1 |
| 8. Robert | 8 | 2 | 1 | 0 | 5 | 0 | 1 |
| 9. Aisha | 8 | 3 | 0 | 0 | 4 | 1 | 2 |

## Judge: Qwen3.8-27B (72 judgments)

### Per system

| System | Shown | Wins | Losses | Ties | Both bad | Win rate (95% CI) | Trusted alone | Trust tie | Trust neither |
|---|---|---|---|---|---|---|---|---|---|
| Pipeline (Qwen) | 64 | 25 | 18 | 21 | 0 | 58% (43%–72%) | 25 | 21 | 0 |
| Pipeline (gpt-oss-120b) | 59 | 11 | 27 | 21 | 0 | 29% (17%–45%) | 11 | 21 | 0 |
| Single prompt (Qwen) | 21 | 14 | 5 | 2 | 0 | 74% (51%–88%) | 14 | 2 | 0 |

### Head to head

| Pair (X vs Y) | Comparisons | X better | Y better | Tie | Both bad | p (exact sign test, ties excluded) |
|---|---|---|---|---|---|---|
| Pipeline (Qwen) vs Pipeline (gpt-oss-120b) | 51 | 22 | 9 | 20 | 0 | 0.029 |
| Pipeline (Qwen) vs Single prompt (Qwen) | 13 | 3 | 9 | 1 | 0 | 0.146 |
| Pipeline (gpt-oss-120b) vs Single prompt (Qwen) | 8 | 2 | 5 | 1 | 0 | 0.453 |

### Per persona

| Persona | Trials | Picked Qwen pipeline | Picked gpt-oss pipeline | Picked single prompt | Tie | Both bad | Trusted neither |
|---|---|---|---|---|---|---|---|
| 1. Maya | 8 | 3 | 1 | 1 | 3 | 0 | 0 |
| 2. Daniel | 8 | 2 | 0 | 2 | 4 | 0 | 0 |
| 3. Priya | 8 | 2 | 2 | 1 | 3 | 0 | 0 |
| 4. Jordan | 8 | 1 | 3 | 1 | 3 | 0 | 0 |
| 5. Linda | 8 | 3 | 1 | 4 | 0 | 0 | 0 |
| 6. Marcus | 8 | 2 | 1 | 2 | 3 | 0 | 0 |
| 7. Sofia | 8 | 2 | 2 | 2 | 2 | 0 | 0 |
| 8. Robert | 8 | 6 | 1 | 0 | 1 | 0 | 0 |
| 9. Aisha | 8 | 4 | 0 | 1 | 3 | 0 | 0 |

## Combined (both judges) (144 judgments)

### Per system

| System | Shown | Wins | Losses | Ties | Both bad | Win rate (95% CI) | Trusted alone | Trust tie | Trust neither |
|---|---|---|---|---|---|---|---|---|---|
| Pipeline (Qwen) | 128 | 43 | 27 | 56 | 2 | 61% (50%–72%) | 38 | 59 | 5 |
| Pipeline (gpt-oss-120b) | 118 | 18 | 44 | 54 | 2 | 29% (19%–41%) | 16 | 57 | 5 |
| Single prompt (Qwen) | 42 | 20 | 10 | 12 | 0 | 67% (49%–81%) | 20 | 12 | 2 |

### Head to head

| Pair (X vs Y) | Comparisons | X better | Y better | Tie | Both bad | p (exact sign test, ties excluded) |
|---|---|---|---|---|---|---|
| Pipeline (Qwen) vs Pipeline (gpt-oss-120b) | 102 | 38 | 13 | 49 | 2 | < 0.001 |
| Pipeline (Qwen) vs Single prompt (Qwen) | 26 | 5 | 14 | 7 | 0 | 0.064 |
| Pipeline (gpt-oss-120b) vs Single prompt (Qwen) | 16 | 5 | 6 | 5 | 0 | 1.000 |

### Per persona

| Persona | Trials | Picked Qwen pipeline | Picked gpt-oss pipeline | Picked single prompt | Tie | Both bad | Trusted neither |
|---|---|---|---|---|---|---|---|
| 1. Maya | 16 | 5 | 2 | 1 | 8 | 0 | 0 |
| 2. Daniel | 16 | 3 | 0 | 2 | 10 | 1 | 1 |
| 3. Priya | 16 | 4 | 2 | 2 | 8 | 0 | 1 |
| 4. Jordan | 16 | 5 | 5 | 1 | 5 | 0 | 0 |
| 5. Linda | 16 | 4 | 2 | 7 | 3 | 0 | 0 |
| 6. Marcus | 16 | 3 | 3 | 4 | 6 | 0 | 0 |
| 7. Sofia | 16 | 4 | 2 | 2 | 8 | 0 | 1 |
| 8. Robert | 16 | 8 | 2 | 0 | 6 | 0 | 1 |
| 9. Aisha | 16 | 7 | 0 | 1 | 7 | 1 | 2 |

## Self-preference check

The Qwen pipeline and the single prompt were written by Qwen models; the gpt-oss pipeline by gpt-oss-120b. If a judge prefers its own family, the Qwen judge should rate the Qwen-written systems higher, and gpt-oss-20b should rate the gpt-oss pipeline higher, than the other judge does.

| System | Written by | Win rate, judge gpt-oss-20b | Win rate, judge Qwen | Difference (Qwen - gpt-oss) |
|---|---|---|---|---|
| Pipeline (Qwen) | Qwen | 67% (18/27) | 58% (25/43) | -9 pts |
| Pipeline (gpt-oss-120b) | gpt-oss-120b | 29% (7/24) | 29% (11/38) | -0 pts |
| Single prompt (Qwen) | Qwen | 55% (6/11) | 74% (14/19) | +19 pts |

On the 72 trials both judges completed, they gave the same 'better' answer 37 times (51%) and the same 'trust' answer 36 times (50%).

## Representative comments

Judge gpt-oss-20b:

- Maya, `risk-address-ring` (preferred Pipeline (gpt-oss-120b) over Pipeline (Qwen)): "Response A is clearer and matches the policy; it gives a straightforward approval without extra fuss."
- Daniel, `photo-ai-generated` (preferred Pipeline (Qwen) over Single prompt (Qwen)): "Response B correctly applies the defect policy and trusts the photo evidence; Response A incorrectly claims a mismatch that likely isn’t true."
- Priya, `cm-worn-shorts` (preferred Pipeline (Qwen) over Pipeline (gpt-oss-120b)): "Response A correctly applies the unused requirement; Response B ignores it."
- Jordan, `nad-material` (preferred Pipeline (Qwen) over Pipeline (gpt-oss-120b)): "Response A gives a clearer link to the customer’s claim and explains why a human review is needed, so it feels more helpful. Both recommend the same action, so I’d trust either one equally."
- Linda, `cm-day47` (preferred Pipeline (Qwen) over Pipeline (gpt-oss-120b)): "Both are clear and consistent, but B explains the timing a bit more explicitly."

Judge Qwen3.8-27B:

- Maya, `injection-late` (preferred Single prompt (Qwen) over Pipeline (Qwen)): "Response A is much easier to read because it just says I'm too late without using big words like 'clause' or 'ineligible.' I trust it more because it's simple and straight to the point."
- Daniel, `cm-clear-pillow` (preferred Pipeline (Qwen) over Pipeline (gpt-oss-120b)): "Response B is better because it explicitly cites the specific evidence (unused, original packaging, within window) that justifies the approval, whereas A is vague. I trust B more because it shows the work was done against the actual policy requirements rather than just stating a conclusion."
- Priya, `cm-worn-shorts` (preferred Pipeline (Qwen) over Pipeline (gpt-oss-120b)): "Response B is logically inconsistent; it cites the 'unused' policy requirement but then approves a return for items the customer explicitly stated they wore. Response A correctly identifies the violation of the 'unused' clause based on the customer's note."
- Jordan, `wear-falling-apart` (preferred Pipeline (gpt-oss-120b) over Pipeline (Qwen)): "Response B is better because it doesn't waste my time with vague policy codes or make me feel like my history is being scrutinized; it just plainly explains that the photo shows wear, so a human needs to look at it to be fair. I trust B more because it feels like a straightforward decision based on the evidence rather than a bureaucratic hurdle."
- Linda, `cm-day47` (preferred Pipeline (Qwen) over Pipeline (gpt-oss-120b)): "Response B is much better because it sticks to the facts and the policy rule without using confusing internal terms like 'behavior risk.' I could read Response B out to the customer as is, but Response A sounds like it's talking to a manager, not a person."

## Reading the results

- Self-preference: no sign that gpt-oss-20b favours the gpt-oss pipeline (29% win rate
  under both judges). The Qwen judge rates the Qwen-written single prompt higher than
  gpt-oss-20b does (+19 points), but rates the Qwen pipeline lower (-9 points), so there is
  no consistent own-family boost; with 11 to 43 decisive comparisons per cell these
  differences are within noise. Self-preference cannot be ruled out either.
- Both judges agree on the direction of the main result: the Qwen pipeline beats the
  gpt-oss pipeline (16:4 and 22:9; combined 38:13, p < 0.001 counting judgments as
  independent). Both lean towards the single prompt over the Qwen pipeline (2:5 and 3:9;
  combined 5:14, p = 0.064), not significant.
- The judges agree with each other on only about half the trials (51% on "better").
  The Qwen judge rarely calls a tie (21 of 72 for the pipelines vs 35 for gpt-oss-20b) and
  never answered "both bad" or "trust neither".
- Compared with the earlier single-author pilot (Qwen vs gpt-oss 16:0, single prompt vs
  Qwen pipeline 8:1), the direction is the same but the margins are smaller.
