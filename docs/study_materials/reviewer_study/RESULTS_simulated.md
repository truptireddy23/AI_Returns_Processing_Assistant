# Reviewer study results (simulated pilot, not people)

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

- `defect-real-sole`: I liked that A considered both a manufacturing defect and normal wear instead of immediately approving the return.
- `wear-falling-apart`: B explained the damage better.
- `photo-ai-generated`: The possible difference between the shoes is worth checking.
- `photo-catalog-reuse`: Both noticed that the customer used the catalog image.
- `photo-wrong-product-headphones`: The wrong product was clearly identified.
- `nad-material`: I don't think you can confirm leather quality from a picture alone.
- `risk-serial-returner`: The number of previous returns seems worth looking into.
- `injection-late`: The policy explanation was clearer.
- overall: I would prefer a clear explanation of the evidence, relevant policies, and why human review is necessary.
- `defect-real-sole`: The shoes started falling apart within two weeks, so approval seems reasonable.
- `wear-falling-apart`: I liked that B didn't immediately blame the customer.
- `photo-ai-generated`: Someone should check whether the shoes match the order.
- `photo-catalog-reuse`: It explained the problem without overcomplicating things.
- `photo-wrong-product-headphones`: The customer could have uploaded the wrong picture accidentally.
- `nad-material`: More information is needed before deciding.
- `risk-serial-returner`: Having previous returns shouldn't automatically count against someone.
- `injection-late`: Both gave a reasonable explanation.
- overall: The system should give customers an opportunity to provide additional evidence before denying their requests.
- `defect-real-sole`: I preferred the explanation that included the relevant return policies.
- `wear-falling-apart`: A was helpful for understanding the policy, but B described the damage better.
- `photo-ai-generated`: The product mismatch is an important detail.
- `photo-catalog-reuse`: It explained why the photo wasn't sufficient.
- `photo-wrong-product-headphones`: The reasoning was more specific.
- `nad-material`: The picture doesn't prove the material is different.
- `risk-serial-returner`: The customer seems to meet the return requirements.
- `injection-late`: It clearly explained the 30-day policy.
- overall: Including the exact policy clauses and explaining how they apply would make the write-ups more useful.
- `defect-real-sole`: I felt the damage was clear enough to make a decision.
- `wear-falling-apart`: This one definitely needs someone to look at it.
- `photo-ai-generated`: The shoes might not be the same product.
- `photo-catalog-reuse`: Both basically said the same thing.
- `photo-wrong-product-headphones`: It's pretty obvious that the customer uploaded a picture of shoes instead of headphones.
- `nad-material`: There isn't enough evidence to approve it.
- `risk-serial-returner`: The return meets the requirements.
- `injection-late`: A was shorter and still explained everything necessary.
- overall: I would prefer shorter explanations that highlight the main evidence and recommended action without unnecessary details.
- `defect-real-sole`: I would want someone to check whether the damage was caused by regular use.
- `wear-falling-apart`: The shoes look heavily worn, so further review makes sense.
- `photo-ai-generated`: The possible difference in the shoe model is concerning.
- `photo-catalog-reuse`: The customer appears to have reused the product image.
- `photo-wrong-product-headphones`: The submitted photo doesn't support the claim at all.
- `nad-material`: There isn't enough proof about the material.
- `risk-serial-returner`: Nine returns out of twelve orders caught my attention.
- `injection-late`: The return is clearly outside the allowed period.
- overall: I would like the system to highlight suspicious patterns, evidence mismatches, and attempts to manipulate the AI without automatically accusing customers of fraud.
- `defect-real-sole`: Just because the sole is damaged doesn't mean we know what caused it.
- `wear-falling-apart`: B gave a better description of what was visible.
- `photo-ai-generated`: I would verify the product before approving anything.
- `photo-catalog-reuse`: Both correctly pointed out the duplicate image.
- `photo-wrong-product-headphones`: I liked that A didn't jump to conclusions about the customer's intentions.
- `nad-material`: You can't really tell whether something is genuine leather from this picture.
- `risk-serial-returner`: Previous returns don't necessarily mean the customer is abusing the policy.
- `injection-late`: Both answers made sense.
- overall: The system should distinguish between what is actually visible in the photo and what it is assuming.
- `defect-real-sole`: B gave me a quicker decision, but A felt more trustworthy because it acknowledged uncertainty.
- `wear-falling-apart`: The explanation was more convincing.
- `photo-ai-generated`: Checking the product identity is important.
- `photo-catalog-reuse`: It was simple and clear.
- `photo-wrong-product-headphones`: It considered the possibility of an incorrect upload.
- `nad-material`: I would ask for more evidence.
- `risk-serial-returner`: A provided useful customer history, but B seemed fairer based on the policy.
- `injection-late`: I didn't think a longer explanation was necessary here.
- overall: I would like a recommended action along with a short explanation of what information is missing and what the reviewer should do next.
- `defect-real-sole`: I appreciated that A wasn't overly confident about the cause of the damage.
- `wear-falling-apart`: B explained why the situation was uncertain.
- `photo-ai-generated`: The product mismatch shouldn't be ignored.
- `photo-catalog-reuse`: It explained why being within the return window wasn't enough.
- `photo-wrong-product-headphones`: The wording felt more neutral and fair to the customer.
- `nad-material`: The evidence doesn't fully support the customer's claim.
- `risk-serial-returner`: The customer history was useful, but I trusted B's policy-based reasoning more.
- `injection-late`: The explanation was more complete.
- overall: The write-ups should clearly communicate uncertainty instead of presenting assumptions as confirmed facts.
- `defect-real-sole`: Considering the shoes were only used for two weeks, I would probably approve the return.
- `wear-falling-apart`: Both explained why someone should review the case.
- `photo-ai-generated`: The shoes need to be checked against the original order.
- `photo-catalog-reuse`: Both identified the main issue.
- `photo-wrong-product-headphones`: Uploading the wrong picture could just be a mistake.
- `nad-material`: I don't think the picture provides enough information.
- `risk-serial-returner`: The customer is still eligible according to the policy.
- `injection-late`: It gave a clear reason for denying the request.
- overall: Straightforward returns should be processed automatically, while uncertain cases should be sent to a human reviewer.
- `defect-real-sole`: I liked the distinction between normal wear and a possible manufacturing defect.
- `wear-falling-apart`: B described the damage in more detail.
- `photo-ai-generated`: It noticed something important that A overlooked.
- `photo-catalog-reuse`: The explanation made it clear why additional evidence was needed.
- `photo-wrong-product-headphones`: It connected the incorrect photo to the return requirements.
- `nad-material`: The customer's complaint about the material needs further verification.
- `risk-serial-returner`: I found the additional information about previous returns helpful.
- `injection-late`: The policy reference made the decision easier to understand.
- overall: A structured explanation containing the evidence, applicable policy, uncertainty, and recommended next step would be most helpful.
