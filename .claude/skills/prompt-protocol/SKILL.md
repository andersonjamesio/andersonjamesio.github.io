---
name: prompt-protocol
description: Renders and operates the six-stage AI Studio prompt sequence (S0 Constitution -> S1 Design System -> S2 Structure -> S3 Content -> S4 Responsive -> S5 Conversion -> S6 Remediation) plus the operator console. Use when preparing a client build for the human operator, when authoring S6 remediation findings from QA output, or when the user says "generate the prompts", "prepare the operator console", "write the fix list for AI Studio".
---

# prompt-protocol

AI Studio executes well and reasons poorly, so all reasoning happens upstream: every prompt is a deterministic render of `site.json` (see `docs/AI-STUDIO-PROMPT-PROTOCOL.md` for the design rationale). The operator pastes stages in order and checks acceptance between each. It never decides anything.

## Generating

`python3 system/bin/sitegen.py prompts system/clients/{slug}` writes `05-render/prompts/S0..S6.txt` and `PROTOCOL.md` (the operator console: per-stage prompt + acceptance check + checklist + escalation rule).

The stage prompts embed the rule library (`system/prompt-rules/`) at the point each rule becomes actionable. Do not hand-edit generated prompts; fix the source (`site.json`, rule library, or sitegen) and re-render, or the next job regresses.

## Authoring S6 findings (the one model-judged step)

After the operator publishes a stage-complete page:
1. Screenshot it at 390/768/1440 (see demo-qa skill).
2. Run findings through `impeccable` + the `design-review` agent + `system/bin/qa_gates.py`.
3. Convert each finding into one numbered line: `n. SECTION: what is wrong. Fix: imperative instruction with a literal value.`
   - Good: `2. HERO: headline wraps to 4 lines at 390. Fix: reduce mobile headline size to 30px.`
   - Bad: `2. Hero looks cramped.` (not actionable, invites redesign)
4. Paste into the S6 template. The closing line "Do not redesign. Do not adjust anything I did not list." is load-bearing — never remove it.
5. Max two S6 rounds; a third failure escalates to the design team.

## Rule library maintenance

`system/prompt-rules/00..07` — distilled from the 38 design skills. The distillation rule: **every line must be checkable from a screenshot.** "Use good hierarchy" is unusable; "body text minimum 16px" is enforceable. When a new failure mode shows up in production, add the ban to `07-antipatterns.md` and it flows into every future S6.
