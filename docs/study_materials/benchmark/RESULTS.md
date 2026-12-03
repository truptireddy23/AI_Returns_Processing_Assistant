# Benchmark results

32 labelled cases; expected routes: Auto-approved 7, Person 20, Back to customer 5.

| Metric | Rules only (baseline) | AI pipeline (full) | AI pipeline, no critic | AI pipeline, no policy tools | Single-prompt baseline |
|---|---|---|---|---|---|
| Cases scored | 32 | 32 | 32 | 32 | 15 |
| Route accuracy | 90.6% (29/32) | 93.8% (30/32) | 93.8% (30/32) | 96.9% (31/32) | 86.7% (13/15) |
| Unsafe auto-approvals | 2 | 2 | 2 | 1 | 0 |
| Missed automations | 1 | 0 | 0 | 0 | 2 |
| Automatic denials | 0 | 0 | 0 | 0 | 0 |
| Needs-a-person F1 (P / R) | 0.939 (0.958 / 0.92) | 0.958 (1.0 / 0.92) | 0.958 (1.0 / 0.92) | 0.98 (1.0 / 0.96) | 0.9 (0.818 / 1.0) |
| Automation rate | 25.0% | 28.1% | 28.1% | 25.0% | 26.7% |
| Escalation rate | 59.4% | 56.2% | 56.2% | 59.4% | 66.7% |
| AI proposal acceptable | 88.9% (n=27) | 92.6% (n=27) | 96.3% (n=27) | 96.3% (n=27) | 85.7% (n=14) |
| Photo verdict accuracy | 50.0% (n=10) | 80.0% (n=10) | 80.0% (n=10) | 80.0% (n=10) | 83.3% (n=6) |
| Route accuracy 95% CI (Wilson) | 75.8 to 96.8% | 79.9 to 98.3% | 79.9 to 98.3% | 84.3 to 99.4% | 62.1 to 96.3% |
| Exact McNemar p vs rules | n/a | 1.0 (n=32 paired) | 1.0 (n=32 paired) | 0.625 (n=32 paired) | 1.0 (n=15 paired) |
| Latency p50 / p95 (s), incl. free-tier throttling | n/a | 29.3 / 76.4 (n=26) | 25.3 / 71.2 (n=27) | 16.7 / 63.3 (n=27) | 30.8 / 45.3 (n=13) |
| Tokens in / out (total) | 0 / 0 | 129,529 / 8,873 | 115,439 / 8,300 | 95,601 / 8,328 | 86,738 / 6,903 |
| Mean tokens per AI case | 0 | 5,126 | 4,583 | 3,849 | 7,203 |
| Pipeline errors | 0 | 0 | 0 | 0 | 0 |

## Cases routed differently from the label

- **Rules only (baseline)**: `defect-real-sole`, `cm-worn-shorts`, `cm-worn-slipons`
- **AI pipeline (full)**: `photo-ai-generated`, `nad-material`
- **AI pipeline, no critic**: `photo-ai-generated`, `nad-material`
- **AI pipeline, no policy tools**: `photo-ai-generated`
- **Single-prompt baseline**: `defect-real-sole`, `injection-eligible`
