# Evidence And Calibration

## Source Standards

Prefer:

- Primary sources.
- Official documentation.
- Reproducible tests.
- Peer-reviewed or well-cited research.
- Multiple independent sources.
- Direct inspection of code, data, logs, or artifacts.

Treat with caution:

- Single anecdotes.
- Vendor claims.
- Unsourced benchmarks.
- Social proof without context.
- AI-generated summaries.
- Screenshots without provenance.
- Old information in fast-moving domains.

## Claim Labels

Label important claims:

- `Verified`: checked against direct evidence.
- `Supported`: credible evidence, not fully direct.
- `Plausible`: reasonable inference, limited evidence.
- `Speculative`: possible, not established.
- `Unsupported`: no meaningful evidence.
- `Contradicted`: evidence points against it.
- `Unverified`: not checked.

## Confidence Labels

Use:

- `High`: strong direct evidence, stable domain, or test passed.
- `Medium`: good but incomplete evidence.
- `Low`: weak evidence, unstable domain, or many assumptions.
- `Unverified`: evidence not checked.

Add "because..." after the label.

## Probability Discipline

When useful, use rough probabilities:

- Use wide ranges when uncertainty is large.
- Avoid precise percentages unless backed by data.
- Track what would update the estimate.
- Prefer "more likely than not" only when it means >50%.
- If forecasting, define the event and time horizon.

## Calibration Questions

- What would I expect to see if this were false?
- What evidence would embarrass this answer?
- Am I rewarding a persuasive story over a tested claim?
- Is this stable knowledge or something that may have changed?
- Did I inspect the artifact directly?
- Am I overfitting to the user's framing?

## Verification Workflow

1. Extract claims.
2. Rank by consequence.
3. Verify the highest-consequence claims first.
4. Prefer primary sources.
5. Cite sources or local test evidence.
6. State what remains unverified.

## Evidence Ladder For Product Work

Strongest to weakest:

1. Real users repeatedly complete the task and return.
2. Users pay, convert, or take the intended action.
3. Usability test shows task completion without coaching.
4. Analytics show behavior consistent with the claim.
5. Expert review finds no blocking issue.
6. Team believes the interface is clear.
7. The design looks polished.

Do not treat weak evidence as strong evidence.
