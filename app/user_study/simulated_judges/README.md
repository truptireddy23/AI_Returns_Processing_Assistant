# Simulated user study with LLM judges (not human participants)

These are **simulated** answers: LLMs role-playing the nine personas of the earlier
simulated pilot. No human took part. They must not be reported as participants or mixed
with real study answers.

- **Date:** 2026-12-03.
- **Judges** (Groq, OpenAI-compatible API, temperature 0, JSON output, max 400 tokens):
  - `openai/gpt-oss-20b`, reasoning effort low;
  - `qwen/qwen3.8-27b`, reasoning effort none.
- **Personas:** name, profile and judging rules from
  `../simulated_pilot/personas.json`. The pilot's own answers in that file were not
  shown to the judges or used in any way.
- **Trials:** the same 72 blind A/B trials as the pilot (`../simulated_pilot/plans.json`:
  8 cases per persona, same A/B order). System names, benchmark labels and correct
  answers were never shown.
- **Text only:** judges did not see images. They were told whether the customer attached
  a photo and were given each response's own photo assessment.
- Each judge answered `better` (a / b / tie / both_bad), `trust` (a / b / tie / neither)
  and a one- or two-sentence comment in the persona's voice.

Files:

- `run_judges.py`: runs both judges and rebuilds the report
  (`uv run --project app/backend python -I app/user_study/simulated_judges/run_judges.py [run|report]`).
  API keys are read from `app/.env` and never written out.
- `responses_gpt_oss_20b.json`, `responses_qwen.json`: one record per trial.
- `run_status.json`: completed and failed counts per judge (72 of 72 for both, no failures).
- `RESULTS.md`: per-system win rates with 95% Wilson intervals, head-to-head sign tests,
  trust counts, per-persona summaries, comments and the self-preference check.

## Limitations

- The judges are LLMs following a short persona description, not people. Personas
  approximate different readers; they are not independent participants.
- Possible self-preference: the judges share model families with the systems they judge
  (the Qwen judge with the Qwen pipeline and single prompt, gpt-oss-20b with the
  gpt-oss-120b pipeline). RESULTS.md compares the two judges to look for it.
- Text only: judges could not check photos themselves and had to rely on each response's
  photo assessment, so a wrong photo claim can go unnoticed.
- Same 72 trials as the earlier pilot, so the case mix and the uneven pair counts
  (51 pipeline vs pipeline, 13 and 8 against the single prompt) carry over.
- Every judgment is counted as independent; the same personas, cases and models repeat,
  so the p-values overstate the evidence. Combined results pool two judges on the same
  trials, which doubles the counts without doubling the evidence.
- Temperature 0 makes each answer close to deterministic; it does not make it correct.
