# Text for FINAL_REPORT.md, Appendix B

Replace the line "*To be written.*" under "### Appendix B: Labelling guide and second-rater agreement" with the text below.

---

**Labelling guide.** The second labelling used `labels_second_rater.csv`: the 32 cases, shuffled and renamed C01 to C32, with expected answers removed, plus the return policy (P1 to P9). For each case, four columns: `LABEL_route` (`auto_approved`, `reviewer` or `customer`); `LABEL_acceptable_proposals` (any of `approve`, `deny`, `escalate`, empty when the route is `customer`); `LABEL_photo_verdict` (`verified` or `not_verified`, only where there is a photo); and notes. Store settings: automatic approval on, a refund above $250 always needs a person, clearly unusual account behaviour sends a case to a person, nothing is denied automatically, and day 30 is still inside the return window. Full guide: `docs/study_materials/benchmark/second_rater/LABELLING_GUIDE.md`.

**Second-labelling status and agreement.** This second set is not an independent human labelling: a draft was produced with AI assistance and then checked by Claude against the policy, the store rules and the available photos, with nine rows changed (protocol: `PROTOCOL.md` in the same folder). Two photos were unavailable, so C02 and C26 have no photo verdict. Agreement with the first labels: route [__]/32 (Cohen's kappa [__]); disagreements: [case keys and both labels]. Because both sets are AI-assisted, this is a consistency check, not validation.

**Reviewer study questionnaire.** Eight benchmark cases were shown with the return request, the customer's and catalog photos, and two write-ups labelled A and B in random order. For each case: which write-up helps more to decide the return and which is trusted more (A, B or about the same), plus an optional comment. At the end: overall preference (more cautious, more decisive, or depends) and whether the reviewer has worked in returns, retail or customer service.
