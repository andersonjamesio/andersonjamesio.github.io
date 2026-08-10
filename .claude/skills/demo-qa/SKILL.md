---
name: demo-qa
description: A7 QA — runs the four gates (technical, commercial, factual, slot-completeness) on a rendered demo before it ships, including screenshots at three viewports. Use after any site render, before publishing a demo, or on "run QA", "screenshot the demo", "check the gates". Fail routes back to the Composer with specific findings; maximum two repair loops then human review.
---

# demo-qa

A demo that ships with an unsourced claim or a broken mobile layout costs a real deal. The gates measure persuasion and truth, not just craft — a technically clean page that buries the offer still fails.

## Run order

```bash
cd system && python3 bin/sitegen.py validate clients/{slug}     # gate 4: slots
python3 bin/qa_gates.py clients/{slug}                          # gates 2+3 deterministic halves + craft
```

Screenshots (Playwright is preinstalled globally; never `playwright install` — Chromium lives at /opt/pw-browsers):
```bash
NODE_PATH=/opt/node22/lib/node_modules node bin/shots.js clients/{slug}
```
This uses true viewport emulation (raw headless chromium enforces a ~500px minimum window width, which silently fakes the 390 shot) and hard-fails on any horizontal overflow it measures.

## Model-judged checks (you, on the screenshots)

**Technical** — run `impeccable` on the page; spawn the `design-review` agent for ranked findings across the three screenshots.
**Commercial** — the 5-second test on the 1440 shot: is what they do, where, and the next step obvious? Is proof visible above the fold? Exactly one visual level of primary CTA?
**Factual** — qa_gates diffs testimonials and numeric claims against `brief.json`; you check the rest: every superlative ("fastest", "top-rated") must trace to a source or come out.

## Verdict

All four pass -> write `07-qa/verdict.json` `{"pass": true}` and hand to A8 Publisher.
Any fail -> findings to the Composer as concrete slot-level edits (never "make it better"). Two loops max, then `python3 bin/dispatch.py release {slug} failed` and flag for human review. Never ship a failing site; never loop forever.
