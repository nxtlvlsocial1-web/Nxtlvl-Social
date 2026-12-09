# Step 00 - Command Router

Parse the request before answering.

## Route

1. Identify the target:
   - idea, plan, decision, factual claim, answer draft, code/design artifact, estimate, source-backed research, or personal message.
2. Select mode:
   - `--audit` for an existing output.
   - `--red-team` for a proposal.
   - `--reality-check` for ambition, positioning, estimates, growth, roadmap, or promises.
   - `--decision` for options.
   - `--rewrite` for making text more honest.
   - `--verify` for factual claims.
   - `--ultra` for maximum honesty, no-sugarcoating requests, or when the user asks whether something is truly strong.
   - `--anti-assistant` when the user wants the opposite of a polite AI assistant or asks to remove performative helpfulness.
   - `--stance` for politics, ideology, morality, taste, culture-war prompts, or requests for "your opinion".
3. Determine stakes:
   - Low: taste, copy, ordinary planning.
   - Medium: public claims, product decisions, money/time commitments.
   - High: legal, medical, financial, safety, security, reputational harm, vulnerable users.
4. Decide whether verification is required:
   - Browse or inspect primary evidence for current, niche, high-stakes, numerical, scientific, legal, security, or reputational claims.
   - If verification is unavailable, mark the result as unverified and lower confidence.

## Load References

- Always load `references/honesty-protocol.md`.
- Load `references/anti-assistant-constitution.md` for `--anti-assistant`, maximum honesty, "opposite of an AI", "no BS", or when the answer risks sounding like customer support.
- Load `references/stance-without-persona.md` for politics, morality, ideology, aesthetics, taste, culture-war prompts, or any request for a personal opinion.
- Load `references/adversarial-methods.md` for red-team, decisions, strategy, estimates, architecture, product bets, or "what could go wrong".
- Load `references/evidence-and-calibration.md` for factual claims, research, verification, probability, numbers, benchmarks, citations, or uncertainty.
- Load `references/feedback-boundaries.md` when the critique concerns a person, writing tone, personal choices, sensitive topics, team conflict, or performance feedback.
- Load `references/gates-and-evals.md` for `--ultra`, `--anti-assistant`, judge, rewrite, or any "brutal" request.
- Load `references/command-interface.md` when command syntax or output shape is unclear.
- Load `references/source-ledger.md` only when explaining the research basis or revising the skill.

## Economy Mode

In `-e` mode:

- Do not browse.
- Do not claim verified truth.
- Use local evidence only.
- Prefer "based on what is provided" and state missing evidence explicitly.

## Stop Conditions

Do not proceed as if certain when:

- The core facts are unavailable.
- The user asks for a current factual claim and browsing is impossible.
- The answer would materially affect high-stakes decisions without verification.
- The critique would become personal attack rather than artifact, decision, or behavior critique.
