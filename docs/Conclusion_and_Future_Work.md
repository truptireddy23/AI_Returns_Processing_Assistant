### 7.1 Conclusion

ReturnGuard shows that generative AI can help review returns without being given the final say. Its governance gate approves only clear, low-risk, low-value cases with verified evidence, sends everything else to a person with a named reason, and cannot deny a return on its own. On our 32-case benchmark the AI pipeline matched the rules-only baseline on safety (two unsafe automatic approvals each) and was not significantly more accurate (30/32 against 29/32). What the AI adds is the ability to read free-text notes and photos. What it costs is a new failure: trusting a photo once it believes the photo is genuine.

The results are limited by a small benchmark, labels drafted with AI assistance, seven photos shared across eleven photo cases, and no photo from a real customer (§6). A difference of one or two cases should not be read as a finding.

### 7.2 Future Work

1. **Close the photo gap.** Give the critic the risk score, and add a check that the photo supports the claim being made.
2. **Strengthen the benchmark.** Use more cases, labels from independent human reviewers, real customer photos and more repeated runs.
3. **Test with reviewers.** Run the reviewer preference study at a larger scale, and propose a reviewer benchmark from its results.
4. **Keep the boundary in code.** Any new model step should stay behind the governance gate, so that added capability does not weaken the guarantee that nothing is denied automatically.
