# Operator Console — summit-plumbing-denver

Template `trades-v1` · theme `slate-amber` · variant `photo-free`

Work top to bottom. Paste each stage into AI Studio, run its acceptance check,
advance only on pass. A stage failing twice escalates to the design team —
do not improvise fixes.

## 0. S0-constitution

Prompt: `prompts/S0-constitution.txt`

**Accept when:** It replied that rules are understood and built nothing.

- [ ] pasted  - [ ] check passed

## 1. S1-design-system

Prompt: `prompts/S1-design-system.txt`

**Accept when:** Palette and fonts match the spec exactly. Accent appears nowhere yet. Nothing else built.

- [ ] pasted  - [ ] check passed

## 2. S2-structure

Prompt: `prompts/S2-structure.txt`

**Accept when:** Sections in the exact order listed, visible placeholder headings, no copy, no images.

- [ ] pasted  - [ ] check passed

## 3. S3-content

Prompt: `prompts/S3-content.txt`

**Accept when:** Spot-check three blocks word for word against the prompt. Zero paraphrasing. All blocks present.

- [ ] pasted  - [ ] check passed

## 4. S4-responsive

Prompt: `prompts/S4-responsive.txt`

**Accept when:** At 390px: no horizontal scroll anywhere, nav collapsed with CTA visible, headline >= 28px.

- [ ] pasted  - [ ] check passed

## 5. S5-conversion

Prompt: `prompts/S5-conversion.txt`

**Accept when:** Quiz -> form -> calendar flow works. Chat opens on mobile. Test-submit reaches the pipeline.

- [ ] pasted  - [ ] check passed

## 6. S6-remediation

Prompt: `prompts/S6-remediation.txt`

**Accept when:** Every listed finding fixed. Nothing else changed. Re-screenshot and re-run QA.

- [ ] pasted  - [ ] check passed

## After S6 passes

- [ ] Publish inside GHL
- [ ] Submit one test lead end to end (form -> pipeline -> speed-to-lead SMS)
- [ ] Confirm A2P registration status before promising SMS features
- [ ] Handover walkthrough booked
