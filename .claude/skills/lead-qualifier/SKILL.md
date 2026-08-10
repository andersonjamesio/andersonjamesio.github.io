---
name: lead-qualifier
description: A1 Qualifier — scores a claimed row on need x value x reachability BEFORE any expensive pipeline work, resolving owner contact via owner-contact-tracer. Parks unreachable or no-need rows so they are never built. Trigger on "qualify this lead", "qualify the claimed rows", or whenever a job folder has 00-intake/row.json but no qualification.json.
---

# lead-qualifier

Killing a bad row here saves the entire downstream pipeline cost (~40% of rows in a typical scraped sheet). Building a beautiful demo for a business we cannot email is the v1 failure this stage exists to prevent.

Input: `00-intake/row.json`. Output: `00-intake/qualification.json` per `system/schemas/qualification.schema.json`.

## Scoring

**need_score (0-5)** — look at their current web presence:
- 5 no site at all · 4 site broken/unusable on mobile · 3 dated (5+ yrs, no SSL, builder-default) · 2 mediocre but functional · 1 decent · 0 recently rebuilt, professional
**value_score (0-5)** — category ticket size x volume proxy (review count as demand signal). Emergency trades with 50+ reviews: 4-5. Hobby-tier businesses: 0-2.
**reach** — run `owner-contact-tracer` on the business. Its deterministic scorer sets `confidence`. Copy owner name/email/phone + sources into `reach`.

## Verdict

- `park` if reach confidence is `none`, or need <= 1, or need+value <= 3. Record `verdict_reason`. Parked rows are re-eligible only when the sheet row changes (new row_hash).
- `needs_input` if the row lacks business_name/category/city (dispatch flags this already).
- `build` otherwise. Update state: `python3 system/bin/dispatch.py release {slug} building` — actually keep state `claimed`; the job continues in-session. Use `release {slug} parked` for parks.

Never park solely for a decent existing site if notes say the owner asked for a rebuild — the sheet notes outrank the heuristic.
