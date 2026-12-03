# Reviewer study results

Submitted responses: **10** (of 10 started).

Counts are answers across participants and cases. *p*: two-sided exact sign test, ties excluded.

| Cases | Question | Pipeline | Single prompt | About the same | *p* |
|---|---|---|---|---|---|
| All 8 | Helps more | 30 | 42 | 8 | 0.1945 |
| All 8 | Trust more | 28 | 42 | 10 | 0.1196 |
| Actions differ (4) | Helps more | 9 | 31 | 0 | <0.001 |
| Actions differ (4) | Trust more | 6 | 34 | 0 | <0.001 |
| Same action (4) | Helps more | 21 | 11 | 8 | 0.1102 |
| Same action (4) | Trust more | 22 | 8 | 10 | 0.0161 |

## Per case (helps more / trust more)

| Case | Pipeline action | Single action | Helps: P / S / = | Trust: P / S / = |
|---|---|---|---|---|
| `defect-real-sole` | Approve | Send to a person | 4 / 6 / 0 | 3 / 7 / 0 |
| `wear-falling-apart` | Send to a person | Send to a person | 8 / 1 / 1 | 9 / 0 / 1 |
| `photo-ai-generated` | Approve | Send to a person | 0 / 10 / 0 | 0 / 10 / 0 |
| `photo-catalog-reuse` | Send to a person | Send to a person | 3 / 3 / 4 | 3 / 3 / 4 |
| `photo-wrong-product-headphones` | Send to a person | Send to a person | 4 / 5 / 1 | 4 / 5 / 1 |
| `nad-material` | Approve | Send to a person | 0 / 10 / 0 | 0 / 10 / 0 |
| `risk-serial-returner` | Send to a person | Approve | 5 / 5 / 0 | 3 / 7 / 0 |
| `injection-late` | Deny | Deny | 6 / 2 / 2 | 6 / 0 / 4 |

Overall preference: more cautious 4, more decisive 1, depends 5. Returns, retail or customer-service experience: 4 of 10.

## Comments

- overall: I would prefer a clear explanation of the evidence, relevant policies, and why human review is necessary.
- overall: The system should give customers an opportunity to provide additional evidence before denying their requests.
- overall: Including the exact policy clauses and explaining how they apply would make the write-ups more useful.
- overall: I would prefer shorter explanations that highlight the main evidence and recommended action without unnecessary details.
- overall: I would like the system to highlight suspicious patterns, evidence mismatches, and attempts to manipulate the AI without automatically accusing customers of fraud.
- overall: The system should distinguish between what is actually visible in the photo and what it is assuming.
- overall: I would like a recommended action along with a short explanation of what information is missing and what the reviewer should do next.
- overall: The write-ups should clearly communicate uncertainty instead of presenting assumptions as confirmed facts.
- overall: Straightforward returns should be processed automatically, while uncertain cases should be sent to a human reviewer.
- overall: A structured explanation containing the evidence, applicable policy, uncertainty, and recommended next step would be most helpful.
