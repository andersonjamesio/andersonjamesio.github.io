# GHL System Design

**Plan:** SaaS Pro — `snapshots.write`, `location.write`, and `saas.*` all available. Sub-account creation, snapshot loading, and full configuration automate end to end.

**Two systems, deliberately separate.** v3 conflated them, which would have produced a client snapshot polluted with our sales pipeline.

| | Agency System | Client System |
|---|---|---|
| Lives in | Our own sub-account | The snapshot we deploy |
| Tracks | Businesses through outreach → close | Their customers through enquiry → job |
| Built | Once | Once as a snapshot, cloned per client |
| Owner | Us | Them |

---

## Part 1 — Agency System

Our own sub-account. Runs the outreach department.

### Pipeline: Outreach

| Stage | Enters when | Exits when |
|---|---|---|
| Qualified | A1 passes need × value × reach | Demo build starts |
| Demo Building | Job dispatched | QA gates pass |
| Demo Ready | Preview URL live | Outreach released |
| Sent | Human approves send | Open detected |
| Opened | Email/SMS open | Demo click |
| Demo Viewed | Preview URL hit | Reply received |
| Replied | Any inbound | Call booked |
| Call Booked | Calendar booking | Call held |
| Proposal Sent | Proposal delivered | Decision |
| **Won** | Payment or signed agreement | → triggers client build |
| Lost | Explicit no, or 60 days silent | — |

`Demo Viewed` is the stage that matters. It separates "they saw our work" from "they got an email," and it is the only reliable signal that the demo is doing its job. Conversion from `Demo Viewed` → `Replied` is the metric that tells us whether the templates and hooks are any good.

### Contact custom fields — agency

| Field | Type | Source |
|---|---|---|
| `category` | text | Sheet |
| `need_score` | number | A1 |
| `value_score` | number | A1 |
| `reach_confidence` | dropdown | A1 / `owner-contact-tracer` |
| `demo_url` | text | A8 |
| `demo_expires` | date | A8 |
| `template_id` | text | A4 |
| `theme_id` | text | A4 |
| `hook_used` | text | A3 |
| `existing_site` | text | A2 |
| `existing_site_verdict` | dropdown | A2 (none / poor / dated / fine) |
| `research_brief_url` | text | A2 |
| `job_slug` | text | A0 |

`hook_used` and `template_id` are the learning loop (GAP-16). Once enough deals close, we can ask which hooks and which templates actually convert, by category — and stop guessing.

### Agency workflows

1. **Demo ready → notify** — alerts the operator that a demo needs approval before send.
2. **No open after 3 days** — queue a second-touch hook (a different triple from `hooks.json`, not a repeat).
3. **Demo viewed, no reply after 2 days** — nudge referencing the demo specifically.
4. **Demo expiry warning** — 5 days before the preview URL expires, either extend or let it lapse.
5. **Won → trigger client build** — fires the A10 deployment.
6. **Lost → suppression list** — never re-contact without an explicit reset. This is the compliance backbone (GAP-11).

### Agency calendar
Discovery call, 20 minutes, with buffers, routed to the closer.

---

## Part 2 — Client System (the snapshot)

What the client actually buys. The site is the visible part; this is the part that makes them money and makes us hard to replace.

### Pipeline: Leads

| Stage | Purpose |
|---|---|
| New Enquiry | Form, call, or chat submission lands |
| Contacted | First human or automated touch made |
| Quoted | Estimate delivered |
| Scheduled | Job on the calendar |
| In Progress | Work underway |
| Complete | Job finished |
| Review Requested | Review ask sent |
| Repeat / Referral | Reactivation pool |

Stage names stay generic across verticals; only the workflows behind them vary. That keeps one snapshot serving many categories, with per-vertical overlays.

### Contact custom fields — client

| Field | Type | Why |
|---|---|---|
| `service_needed` | dropdown | Routes the workflow |
| `urgency` | dropdown (emergency / this week / planning) | Drives response SLA |
| `property_type` | dropdown | Qualifies the job |
| `budget_range` | dropdown | Qualifies the lead |
| `referral_source` | text | Attribution |
| `preferred_contact` | dropdown | Respects their preference |
| `job_address` | text | Dispatch |
| `quote_amount` | number | Reporting |
| `review_left` | checkbox | Prevents duplicate asks |

### Custom values — client

These are the operational data the site reads. **Everything here is deliberately not baked into page copy**, because it changes and must change in one place.

```
business_name        phone_primary       phone_display
address_full         address_city        address_state
hours_weekday        hours_weekend       service_area
booking_url          review_link         emergency_phone
license_number       years_in_business   owner_name
social_facebook      social_instagram    ga_measurement_id
```

The client edits these in one screen and the whole site updates. This is a genuine selling point on the demo call — and it is the entire justification for using custom values at all, given page copy stays static for SEO.

### Client workflows

**1. Speed to lead — the one that pays for the system**

Response time is the single largest determinant of conversion for local service businesses; the difference between a 5-minute and a 30-minute response is large and well documented in sales research. Most small businesses respond in hours.

```
Trigger: form / chat / missed call
  0 min   SMS to customer, acknowledging by name and service
  0 min   SMS + push to owner with all details
  5 min   If owner has not responded → escalate, second alert
 15 min   If still nothing → auto-reply offering the booking link
```

This alone is usually worth more than the website. Lead with it on the demo call.

**2. Missed-call text-back** — any unanswered call triggers an immediate SMS. Recovers the largest routine leak in a trades business.

**3. Appointment lifecycle** — confirmation on booking, reminder 24h and 1h before, no-show follow-up.

**4. Review request** — fires on `Complete`, gated by `review_left`. Sends to the Google review link. Reviews feed the next client's `brief.json`, and their own site's social proof.

**5. Quote follow-up** — 2 days, 7 days, 14 days after `Quoted` if no decision, then park.

**6. Reactivation** — dormant contacts after a category-appropriate interval (annual service, seasonal).

**7. Chat handoff** — captures name and email, answers from the business facts we loaded, escalates to booking or human.

### Client calendar
Appointment booking with per-service durations, buffers, availability windows, and reminders wired to workflow 3.

### Client forms
- **Quote request** — the primary conversion path, mapped to the custom fields above
- **Contact** — minimal fallback
- **Qualifying quiz** — per the conversion decision tree inherited from the retired prompt-generator skill (quiz for service businesses, lead capture for retail, reservation for hospitality)

---

## Part 3 — Snapshot strategy

**One base snapshot plus vertical overlays**, not one snapshot per vertical. Base carries everything above. Overlays adjust `service_needed` options, workflow copy, and calendar durations.

Rebuilding N full snapshots every time a workflow improves is the failure mode to avoid — it guarantees drift between verticals within a month.

```
snapshots/
├── base-v1/          pipelines, fields, values, workflows, calendars, forms
│                     + the template website
└── overlays/
    ├── trades.md     plumbing, HVAC, electrical, roofing
    ├── health.md     dental, chiro, med-spa
    ├── prof.md       legal, accounting, consulting
    └── retail.md     shops, restaurants
```

Overlays are documented deltas applied by API after the snapshot loads, not separate snapshots. The API is what keeps them from drifting.

---

## Part 4 — Deployment sequence

Executed by `ghl-deploy` on OAuth2 V2.

```
 1. Create sub-account from base snapshot          API   ← SaaS Pro
 2. Apply vertical overlay (fields, workflow copy) API
 3. Upload media (logo, hero, OG)                  API
 4. Set custom values from site.json               API
 5. Configure calendar durations + availability    API
 6. Run S0–S6 prompt protocol                      HUMAN ← 15-25 min
 7. Verify: submit test lead end to end            HUMAN
 8. Connect domain, phone, A2P, integrations       HUMAN ← snapshots exclude these
 9. Import existing contacts if any                API
10. Handover walkthrough                           HUMAN
```

Steps 1–5 and 9 are fully automated. Step 8 is unavoidable — snapshots deliberately exclude credentials, domains, and phone registration. **A2P 10DLC registration is the long pole**: carrier approval takes days, and SMS workflows are dead until it clears. Start it at step 1, not step 8, or the speed-to-lead workflow ships broken.

**Idempotency:** every step checks existence before creating and logs the returned ID to `config.json`. Re-running a partial deployment must never duplicate a pipeline. This is the one idea worth carrying over from `ghl-pipeline-deployer` — everything else in that skill is built on V1 auth that no longer exists.

**Rate limits:** 100 requests / 10 seconds. A full deployment is a few hundred calls; batch with backoff and it completes comfortably inside one burst window per resource.

---

## Part 5 — What makes this world-class rather than adequate

Most agencies deliver a website. The differentiators here, in order of client-visible value:

1. **Speed to lead in under 60 seconds, automatically.** Usually worth more than the site.
2. **Missed-call text-back.** Recovers revenue that currently evaporates.
3. **Review engine.** Compounds — reviews improve ranking, ranking improves leads.
4. **One screen controls the site's operational data.** Real ownership, not dependency.
5. **A pipeline they can actually see.** Most small businesses have no idea where their leads die.
6. **The chatbot knows their business** because we loaded it from real research, not a generic script.

Points 1, 2, and 3 are demonstrable on the sales call in about ninety seconds, and none of them are things a template shop can match. **Lead the pitch with the system and let the site be the proof that we can execute** — not the other way round.
