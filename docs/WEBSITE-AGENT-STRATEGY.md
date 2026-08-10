# Website Agent Department — Build Strategy (v4)

**Status:** Architecture locked. Plan gating resolved (SaaS Pro). Delivery is automated except for one bounded human step.
**Audience:** Fable 5 (implementation) and the operator.
**Supersedes:** v3. §12 records the full change history.

**Companion documents:**
- [`AI-STUDIO-PROMPT-PROTOCOL.md`](./AI-STUDIO-PROMPT-PROTOCOL.md) — the six-stage prompt sequence and rule library
- [`GHL-SYSTEM-DESIGN.md`](./GHL-SYSTEM-DESIGN.md) — agency system, client system, snapshot strategy, deployment sequence

**Goal, stated precisely:** convert cold businesses into paying clients running a working website *and business system* in HighLevel. The demo is an instrument of persuasion, not the product. Every decision below is judged against conversion and deliverability.

---

## 0. What the GHL API actually allows

This research resolves the question everything downstream depended on. It is the most consequential section in the document.

### 0.1 You cannot create or edit a website page through the API

The Funnels API exposes exactly two scopes: **`funnels/funnel.readonly`** and **`funnels/page.readonly`**. There is no page-write scope. The documented endpoints list funnels, list pages, and count pages. Nothing creates or modifies page content or design.

Programmatic page creation is an **open feature request**, not a feature. Community reporting on the current API is blunt: page creation is not available, and users are asking for the ability to build pages without logging in.

### 0.2 AI Studio has no public API

AI Studio is a UI-only natural-language builder. The "Public API for Agent Studio" that appears in search results is a **different product** — Agent Studio builds conversational AI agents, and its API lists and executes those agents. It does not build websites.

**Consequence:** AI Studio cannot be in the automated pipeline. v1 and v2 both assumed a prompt-paste port. That was never going to scale, and it is now ruled out rather than merely doubted.

### 0.3 What *is* writable

| Capability | API | Scope | Use |
|---|---|---|---|
| Custom Values (create + update) | ✅ | `locations/customValues.write` | **Content injection — the keystone** |
| Media upload (25 MB / 500 MB video) | ✅ | `medias.write` | Logos, imagery, OG cards |
| Custom Fields v2 | ✅ | `locations/customFields.write` | Form/CRM schema |
| Contacts, Opportunities, Calendars, Conversations | ✅ | various `.write` | The business system |
| Blog posts | ✅ | `blogs/post.write` | Programmatic SEO — a real upsell |
| Create sub-account (location) | ✅ | `location.write` | **Plan-gated, see 0.5** |
| Snapshot load on sub-account creation | ✅ | `snapshots.write` | **Plan-gated, see 0.5** |
| **Funnel / website page content** | ❌ | read-only only | — |

### 0.4 Rate limits

**100 requests / 10 seconds** burst and **200,000 / day**, per marketplace app per resource (location or company). Response headers expose `X-RateLimit-*` for monitoring. Generous for our volume; the burst ceiling is what constrains concurrency during a client build.

### 0.5 Plan gating — resolved

**We are on SaaS Pro.** `snapshots.write`, `location.write`, and `saas.*` are all available. Sub-account creation from a snapshot, media upload, and full configuration automate end to end. GAP-18 is closed.

**Anonymous rendering (GAP-17) is now low-stakes.** The delivery model no longer depends on it for page copy — see §1.2. Location custom values carry only operational data (phone, address, hours, booking URL). If rendering misbehaves there, a phone number displays wrong: visible and fixable in a minute, rather than a blank page.

### 0.6 Snapshots carry the website

Snapshots transfer **funnels, websites, workflows, pipelines, calendars, custom values, custom field definitions, forms, templates, tags, and trigger links.** They do **not** transfer contacts, integration credentials, connected domains, phone numbers, A2P registration, or conversation history.

So the designed template page ships inside the snapshot. The operator never starts from a blank canvas.

### 0.6 V1 API is dead — and that is why `ghl-pipeline-deployer` is unusable

V1 reached **end of support on 31 December 2025**. V2 is OAuth2-only. The existing skill authenticates with `GHL_API_KEY` + `GHL_LOCATION_ID`, which is the V1 API-key pattern. It is not merely mis-scoped to financial services — **its auth model no longer exists.** It must be rebuilt on OAuth2 with token refresh, not adapted.

---

## 1. The architecture this forces — and why it is better

Pages cannot be created by API. Snapshots clone entire accounts. Custom values inject content. Those three facts point at one design:

> **Build a small library of excellent templates once, by hand. Every client gets a template plus their content.**

```
   BUILT ONCE (by hand, using our 38 design skills)
   ┌──────────────────────────────────────────────┐
   │  Template Library                            │
   │  N layouts × M themes, fully parameterised   │
   │  with {{custom_values.*}} · saved as         │
   │  snapshots                                   │
   └───────────────┬──────────────────────────────┘
                   │ same template definition
        ┌──────────┴───────────┐
        ▼                      ▼
   HTML renderer          GHL snapshot
   (the demo)             (the delivery)
        │                      │
   GitHub Pages          sub-account +
   preview URL           media upload +
                         custom values
```

**Fidelity stops being a risk and becomes an identity.** The demo and the delivered site are the same template carrying the same content. Not "95% similar" — the same thing rendered twice. v1 and v2 both spent significant design effort managing a fidelity gap that this architecture deletes.

**Honest trade:** this is a productised template business, not a bespoke design business. Given the API surface, bespoke-per-client and automation-at-volume are mutually exclusive. Every successful productised web agency works this way, and the 38 design skills are now spent making **five templates genuinely excellent** rather than making 500 sites individually mediocre. That is a better use of them.

### 1.1 AI Studio is in the loop — as an executor, not a designer

Page content cannot be written by API, so a human pastes it in. That is a fixed cost, and the protocol exists to make it small and reliable.

**The governing observation:** AI Studio executes well and reasons poorly. So we do all the reasoning upstream and hand it a sequence of unambiguous instructions, each carrying only the knowledge it needs at that moment. It never decides anything — every color, size, word, and section order arrives pre-decided.

Six stages: **Constitution → Design System → Structure → Content → Responsive → Conversion**, then a remediation loop driven by our own screenshot QA. Each stage repeats a compact **rules header**, because a rule stated once at the top of a long prompt is gone by the time it builds section eight.

Our 38 design skills are long-form reasoning written for a capable model. They are distilled into a **prompt rule library** of terse imperatives, injected at the stage where each becomes actionable — responsive rules are useless before layout exists.

Rule of distillation: every rule must be checkable from a screenshot. *"Use good hierarchy"* is unusable; *"body text minimum 16px"* is enforceable. Anything unverifiable belongs upstream in our reasoning, not in a prompt.

Full spec: [`AI-STUDIO-PROMPT-PROTOCOL.md`](./AI-STUDIO-PROMPT-PROTOCOL.md). **Estimated human time per client: 15–25 minutes.**

### 1.2 Static content, dynamic operations

Make dynamic things static wherever possible. The split:

| Content | Mechanism | Why |
|---|---|---|
| Headlines, body, services, testimonials, FAQ | **Static, typed via prompt** | Must be in HTML source for SEO. No render dependency. |
| Phone, address, hours, booking URL, licence, tracking IDs | **Custom values** | Reusable, appears in many places, client updates centrally |
| Images | **Media URL, static in page** | Alt text is content |

Two reasons beyond simplicity. **SEO:** copy injected at render is weaker for crawlers than copy in the source, and we are selling websites. **Blast radius:** GAP-17 now touches only a handful of operational fields.

The one screen that controls a client's operational data is also a genuine selling point on the demo call — and it is the entire justification for using custom values at all.

---

## 2. Remaining constraints from v1/v2 that still hold

**2.1 "New row" cannot be event-driven.** Google Drive MCP is read/create/search only — no cell write, no row append, no change notification. The trigger polls via a durable Routine. `CronCreate` is disqualified by its own contract (session-only, 7-day expiry, fires only while idle).

**2.2 `brand-guidelines` is Anthropic's brand.** It applies Anthropic's colors and typography — off-brand for a client and not ours to sell. It stays as a structural reference only. Per-client theming now happens by **theme selection**, not generation.

**2.3 External asset generation is a dependency, not a guarantee.** Higgsfield disconnected repeatedly while this was written. Beyond uptime, generating photorealistic "staff" for a real business implies people who do not exist. **Every template must have a photo-free variant.**

---

## 3. Pipeline

```
Google Sheet
     │
 A0  WATCHER          Hourly Routine. Diffs sheet, claims rows (per-job lease).
     ▼
 A1  QUALIFIER        need × value × reachability. Resolves owner contact HERE.
     ├───────────────► unreachable / no need → parked, never built
     ▼
 A2  RESEARCHER       Business pass + cached category playbook.
     │                Inventories real assets: logo, photos, reviews, colors.
     ▼
 A3  MESSAGING        StoryBrand derive mode. 3 scored
     │                (hook, hero headline, outreach subject) triples.
     ▼
 A4  TEMPLATE FIT     Selects template + theme against category, copy volume,
     │                and asset inventory. NOT free-form art direction.
     ▼
 A5  ASSET PRODUCER   Fills gaps for the chosen template's slots. Fixed arity.
     ▼
 A6  COMPOSER         Builds site.json = template + theme + slot map.
     ▼
 A7  RENDER + QA      HTML render. Technical + commercial + factual +
     │                slot-completeness gates.
     │◄─── fail ───── back to A6, max 2 loops, then human review
     ▼
 A8  PUBLISHER        Preview URL (noindex, labelled, expiring), manifest, state.
     ▼
 A9  OUTREACH         Reuses the A3 hook. Human releases the send.
     │
     │  ── client says yes ──
     ▼
 A10 IMPLEMENTER      Sub-account from snapshot → overlay → media → custom
                      values → calendars.  API, deterministic.
     ▼
 A11 OPERATOR         Runs the S0–S6 prompt protocol in AI Studio.
                      15-25 min. The only manual step in the build.
     ▼
 A12 CONNECT          Domain, phone, A2P, integrations. Human — snapshots
                      deliberately exclude credentials.
```

**Concurrency:** A2–A8 parallel, cap 4. A10 is serial per client and bounded by the 100-req/10s burst limit.

**Start A2P 10DLC registration at A10, not A12.** Carrier approval takes days, and every SMS workflow — including speed-to-lead, the highest-value automation we ship — is dead until it clears. Registering late means handing over a system whose best feature does not work.

---

## 4. `site.json` — now a slot map, not a free-form document

The keystone from v2 survives, but its shape changes. Because custom values are **flat strings**, templates have **fixed-arity slots**. This is a real constraint, not a simplification.

```json
{
  "template": "trades-v1",
  "theme": "slate-amber",
  "variant": "photo-free",
  "slots": {
    "hero.headline":      "...",
    "hero.sub":           "...",
    "hero.cta":           "...",
    "services.0.name":    "...",
    "services.1.name":    "...",
    "services.2.name":    "...",
    "testimonial.0.quote":"...",
    "faq.0.q":            "..."
  },
  "media": { "logo": "https://…", "hero": "https://…" }
}
```

Each slot key maps 1:1 to a GHL custom value name. **The HTML renderer and the custom-values uploader consume the same map**, which is what makes demo and delivery identical.

The validator enforces: every slot the template declares is filled, no slot outside the template's contract, and media URLs resolve. A template contract is a schema; a site is an instance.

**Design consequence:** templates must handle variable content gracefully — three services when a business has seven, or a testimonial slot when they have no reviews. Each template declares required versus optional slots, and optional-empty slots hide their section. Settle this in M0.

---

## 5. Folder contract

```
templates/{template-id}/
├── contract.json      slot definitions, arity, required/optional
├── themes/*.json      color + type token sets (GHL-safe)
├── render.html        the HTML renderer template
└── snapshot.md        GHL snapshot ID + rebuild notes

playbooks/{category}.json     shared, compounding research asset
state/jobs/{slug}.json        per-job, no write contention

clients/{slug}/
├── 00-intake/        row.json  qualification.json
├── 01-research/      brief.json  sources.json  asset-inventory.json
├── 02-messaging/     brandscript.md  copy.json  hooks.json
├── 03-assets/        logo.svg  hero.webp  og.png
├── 04-model/         site.json           ← the artifact
├── 05-render/        index.html  SPEC.md  lovable-prompt.md
├── 06-screenshots/   desktop.png  tablet.png  mobile.png
├── 07-qa/            technical.json  commercial.json  factual.json  slots.json
├── 08-outreach/      email.md  sms.md  demo-url.txt
└── manifest.json
```

The Lovable prompt survives as a **renderer output** — useful as a fallback and for clients who want to leave GHL. It is no longer the delivery mechanism.

---

## 6. QA gates

| Gate | Checks | Why |
|---|---|---|
| **Technical** | `impeccable`, axe (WCAG 2.1 AA), Lighthouse ≥ 95 a11y | Craft floor |
| **Commercial** | Offer clear in 5s, one primary CTA, proof above fold, hook present | v1/v2 could not fail an unpersuasive page — the wrong thing to measure when the goal is conversion |
| **Factual** | Every claim traces to a source in `brief.json` | We publish statements about a real business. Unsourced claims are a quality defect *and* a liability |
| **Slot completeness** | Every required slot filled; no orphans; media resolves | Guarantees the GHL injection will not half-render |

---

## 7. Skills to create

Via `skill-creator`. Five, deliberately tight.

| Skill | Purpose | Pri |
|---|---|---|
| **`deep-research`** | Modes: `business` (per-row) and `category` (writes/updates a playbook). Source-tagged claims with confidence. Replaces the assumed-but-nonexistent skill. | **P0** |
| **`site-model`** | Owns `site.json`, template contracts, the validator, and renderers (HTML, SPEC, Lovable). | **P0** |
| **`lead-qualifier`** | need × value × reachability, wrapping `owner-contact-tracer`. | **P0** |
| **`ghl-deploy`** | **Rebuilt, not adapted.** OAuth2 V2 with token refresh. Sub-account from snapshot, media upload, custom-values injection, pipelines/calendars. Idempotent create-if-not-exists is the one idea worth keeping from the old skill. | **P0** |
| **`prompt-protocol`** | Renders the S0–S6 prompt sequence and the operator console from `site.json`. Owns the prompt rule library — our design skills distilled into checkable imperatives. | **P0** |
| **`demo-qa`** | Commercial + factual + slot gates. Technical gates stay with `impeccable` / `playwright-cli`. | P1 |

**Reinstated, with a corrected premise:** `highlevel-ai-studio-prompt-generator` was retired in v3 on the belief that prompting was the wrong mechanism. It is in fact the *only* mechanism for page content — v3 was right that it cannot be the whole delivery path, wrong that it has no place. Its conversion decision tree (quiz for service businesses, lead capture for retail, reservation for hospitality) and its no-em-dash and mobile rules carry into `prompt-protocol` stage S5. What does not carry is the sheet write-back assumption and the one-shot mega-prompt shape.

---

## 8. Gap register

| ID | Gap | Blocks | Pri |
|---|---|---|---|
| GAP-01 | `deep-research` skill | A2 | **P0** |
| GAP-02 | Sheets write-back (service account / Apps Script) | Operator visibility | **P0** |
| GAP-03 | Per-job state store + lease | Correctness under parallelism | **P0** |
| GAP-04 | **Template library (N × M, parameterised, snapshotted)** | Everything — this *is* the product | **P0** |
| GAP-05 | `ghl-deploy` on OAuth2 V2 | A10 | **P0** |
| GAP-19 | **Prompt rule library** — skills distilled to checkable imperatives | A11, and template quality | **P0** |
| GAP-20 | **AI Studio behaviour profile** — context retention, prompt ceiling, can it edit a snapshot page, does it honour exact hex | Shape of the whole protocol | **P0** |
| GAP-21 | A2P 10DLC registration lead time in the delivery schedule | Speed-to-lead ships broken without it | P1 |
| GAP-17 | Verify anonymous custom-value rendering | Operational fields only — low blast radius now | P2 |
| ~~GAP-18~~ | ~~Plan tier for `snapshots.write`~~ | **Resolved: SaaS Pro, all available** | — |
| GAP-06 | Agency house style (expressed as themes) | Consistency floor | P1 |
| GAP-08 | Fidelity harness (demo vs. delivered) | Now a regression test, not a risk | P1 |
| GAP-09 | Preview hosting + noindex + expiry + takedown | A8, and a consent issue | P1 |
| GAP-15 | SEO / domain migration path | Real client harm if mishandled | P1 |
| GAP-11 | Outreach compliance (suppression, opt-out) | Legal exposure at volume | P2 |
| GAP-12 | Asset licensing provenance | Rights defensibility | P2 |
| GAP-13 | Cost + outcome telemetry | Unit economics | P2 |
| GAP-16 | Outcome feedback loop | Generator → learning system | P2 |
| GAP-10 | Apps Script change trigger | Latency only | P2 |
| ~~GAP-14~~ | ~~AI Studio API~~ | **Resolved: does not exist** | — |
| ~~GAP-07~~ | ~~Vertical pipeline templates~~ | Folded into GAP-04 | — |

---

## 9. Roadmap

| # | Milestone | Delivers |
|---|---|---|
| **M0** | **AI Studio behaviour profile** | Answer GAP-20 empirically: does it retain context across prompts, what is the practical prompt ceiling, can it edit a page that arrived in a snapshot, does it honour exact hex values. Build one template by hand, snapshot it, clone to a test sub-account, drive it through a draft S0–S6. **Nothing else starts first** — the protocol's shape depends on all four answers. |
| M1 | Foundations | `deep-research`, per-job state, Sheets write-back, hosting + noindex/expiry |
| M2 | Prompt rule library | Skills distilled to checkable imperatives; validated against the M0 template |
| M3 | Template library + `site-model` | 3 templates × 3 themes, photo-free variants, contracts, snapshots, schema, validator, HTML renderer |
| M4 | Front of funnel | A0 Watcher, A1 Qualifier — qualified rows with owner contact |
| M5 | Content | A2 Researcher + playbook cache, A3 Messaging with scored hooks |
| M6 | Fit + assets | A4 Template Fit, A5 Asset Producer |
| M7 | Compose + verify | A6 Composer, A7 four-gate QA |
| M8 | Orchestration | A8 Publisher, Routine, fan-out — unattended batch of 10 |
| M9 | Outreach | A9 + compliance, human release |
| M10 | Delivery | `ghl-deploy` + `prompt-protocol` + operator console — a client live in GHL |
| M11 | Learning | Outcome loop feeding hook scoring and template selection |

---

## 10. Decision log — v3 revisions

Only decisions the API research changed. v2's stage-level log (§4 of v2, in git history) still stands for A0–A3.

### Delivery mechanism
1. Paste a generated prompt into AI Studio
2. Create pages via API
3. **Template library + snapshot + custom-values injection**

**#3.** #1 does not scale and cannot be verified; #2 does not exist. #3 is the only fully automatable path, and it makes fidelity exact rather than approximate.

### Art direction
1. Generate bespoke tokens per client
2. **Select from curated themes attached to templates**
3. Hybrid: generated accent over fixed structure

**#2.** Bespoke token generation assumed we could render arbitrary design into GHL. We cannot. Curated themes are also better work — five excellent themes beat five hundred auto-generated ones. #3 is a v2 refinement once themes prove out.

### `ghl-pipeline-deployer`
1. Retarget its pipelines to new verticals
2. **Rebuild on OAuth2 V2 as `ghl-deploy`**
3. Keep as-is for the WSB account

**#2.** Not a scoping problem — a dead auth model. V1 ended support 31 Dec 2025.

### Demo hosting
1. GHL funnel
2. **GitHub Pages, noindex, labelled, expiring**
3. Higgsfield deploy

**#2.** #1 burns a sub-account per unconverted lead and is plan-gated. #2 is free, versioned, and instant, and the template renders identically either way.

---

## 11. Open items

**11.1 — GAP-17 and GAP-18 (M0, one afternoon).** Both are empirical and cheap to settle. Neither blocks M1.

**11.2 — Real sheet schema (operator).** Column names and a few live rows so A0's normalizer matches reality. Isolated behind `row.json`.

**11.3 — The `aj-ghl` system (operator, low priority).** The old deployer referenced sibling skills not synced here. Since `ghl-deploy` is a ground-up rebuild on a new auth model, this is now informational rather than blocking.

---

## 12. Change history

**v4 — human in the loop, deliberately.** SaaS Pro closes GAP-18; sub-account creation automates fully. AI Studio returns to the architecture as an *executor* — page content cannot be API-written, so a human pastes it, and the six-stage prompt protocol makes that step small and reliable. Design skills distilled into a prompt rule library of checkable imperatives, injected per stage. Page copy becomes static (SEO, and it shrinks GAP-17 to operational fields). Agency and client systems separated — v3 conflated them, which would have shipped our sales pipeline inside the client snapshot. A2P 10DLC registration moved to the front of delivery. Added A11 Operator and A12 Connect. Opened GAP-19, GAP-20, GAP-21.

**v3 — GHL API research.** Delivery half inverted. AI Studio removed from the pipeline (no API). Page creation confirmed impossible (read-only scopes). Template + snapshot + custom-values architecture adopted; fidelity becomes exact by construction. Art direction becomes theme selection. `ghl-pipeline-deployer` reclassified from "rework" to "rebuild" (dead V1 auth). Retired `highlevel-ai-studio-prompt-generator`. GAP-14 resolved; GAP-17, GAP-18 opened.

**v2 — backward pass from revenue.** `site.json` model introduced. A1 Qualifier added (~40% cost cut). Contact tracing moved to the front. Category playbook cache. Scored hook triples shared with outreach. Asset inventory before direction. Commercial + factual QA gates. Per-job state files. Demo consent controls.

**v1 — initial.** Eleven agents, folder contract, four constraints, tiered envelope.
