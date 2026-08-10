---
name: deep-research
description: Two-mode research engine for the website agent pipeline. Use mode "business" to research one business from a row.json (services, reviews, differentiators, asset inventory) and write a source-tagged brief.json. Use mode "category" to research a business category (buying trigger, top objection, search intent, trust signals, commodity claims) and write or update a reusable playbooks/{category}.json. Trigger whenever a pipeline job needs 01-research populated, or when the user says "research this business", "build the category playbook", or "update the plumbing playbook".
---

# deep-research

Every claim gets a source URL and a confidence tag. Low-confidence claims are barred from appearing in copy as fact — the factual QA gate enforces this downstream, so cutting corners here fails the job later.

## Mode: business (per row, cheap)

Input: `clients/{slug}/00-intake/row.json`. Output: `01-research/brief.json` + `sources.json` conforming to `system/schemas/brief.schema.json`.

1. **Existing web presence.** Their site (if any), Google Business Profile, Yelp, Facebook. Extract: services, service area, years in business, owner name, credentials. Critique the existing site in two sentences (this feeds the outreach hook).
2. **Reviews.** Capture the 3 strongest quotes VERBATIM with author, source URL, rating. Never trim or fix grammar — the factual gate diffs them byte-for-byte. Record a rating summary only if the numbers are on the page you cite.
3. **Asset inventory.** Logo (URL + quality verdict), usable photos, brand colors visible in existing materials, licensing status. A4 selects direction against this — capture it before any design happens.
4. Every fact into `sources[]` with `confidence`: `high` (on their own site/GBP), `medium` (third-party listing), `low` (inference).

## Mode: category (cached, compounding)

Input: a category name. Output: `system/playbooks/{category}.json`. Check freshness first — if the playbook exists and is under 90 days old, reuse it; ~90% of category research is reusable across businesses.

Research: what customers search when they need this category (emergency vs. planned), the buying trigger, the top objection, trust signals that matter (license, bond, response time), what every competitor's site says (these become `commodity_claims` — copy must AVOID them), seasonality, and typical ticket size.

Write: `buying_trigger`, `top_objection`, `search_intent[]`, `trust_signals[]`, `commodity_claims[]`, `direction_presets[]` (template + theme recommendations), `quiz_questions[]`, `researched_at`.

## Rules

- WebSearch + WebFetch only; no paywalled scraping.
- Never invent a review, credential, or number. An empty proof section is a valid output; the template hides the testimonial section.
- Write `asset_inventory.licensing: "unknown"` unless ownership is explicit — the pipeline treats unknown as unusable for the demo.
