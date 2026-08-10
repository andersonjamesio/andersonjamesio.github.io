# Website Agent Department — Build Strategy (v2)

**Status:** Architecture locked. Three information gaps remain open (§11) — all isolated behind interfaces, none blocking the first two milestones.
**Audience:** Fable 5 (implementation) and the operator.
**Supersedes:** v1. §10 records what changed and why.

**Goal, stated precisely:** convert cold businesses into paying clients who run a working website *and business system* in HighLevel. The demo site is an instrument of persuasion, not the product. Every architectural decision below is judged against conversion and deliverability, not against craft in isolation.

---

## 0. Five constraints that shape everything

Verified against the actual tools in this environment.

### 0.1 "New row" cannot be event-driven
Google Drive MCP is read/create/search only — **no cell write, no row append, no change notification.** The trigger polls: a durable Routine diffs the sheet against local state. `CronCreate` is disqualified by its own contract (session-only, in-memory, 7-day expiry, fires only while idle). Apps Script → webhook is the eventual fix (GAP-10).

### 0.2 `brand-guidelines` is Anthropic's brand
It applies **Anthropic's** colors and typography. On a client site that is off-brand for them and not ours to sell. "Consistent look" is two separate things: an **agency house style** (our quality floor — GAP-06) and a **per-client brand** derived per job. The skill stays as a structural reference; its values never ship.

### 0.3 The demo's ceiling is what GHL can rebuild
Demo something AI Studio cannot reproduce and the first delivery call becomes a downgrade conversation. **In v2 this is enforced by the type system, not by discipline** — see §3.

### 0.4 "Recreate exactly from a prompt" doesn't work
Prose into a generative builder is not deterministic. Exactness comes from removing the model's freedom: literal tokens, verbatim copy, real asset URLs, a structural spec. **In v2 the prompt is a rendering of a typed model, not a description of a rendered page.**

### 0.5 External asset generation is a dependency, not a guarantee
Higgsfield is an MCP that can be unavailable (it disconnected mid-session while this was being written). Beyond uptime: **generating photorealistic "staff" for a real business is a trust liability** — it implies people who don't exist. The design system must therefore be able to produce excellent work with **zero photography**, and asset inventory must be known *before* art direction is chosen.

---

## 1. The keystone: one model, many renderers

v1 treated HTML as the artifact and reverse-engineered prompts from it. That is backwards, and it is precisely where fidelity leaks.

```
brief + copy + tokens
        │
        ▼
    site.json  ◄── source of truth: typed, ordered, validated sections
        │
   ┌────┼──────────┬─────────────┬──────────┐
   ▼    ▼          ▼             ▼          ▼
 HTML  GHL      Lovable       SPEC.md   fidelity
 render prompt   prompt       render     harness
```

Every renderer is **deterministic code**, not model interpretation.

| Property | v1 | v2 |
|---|---|---|
| Fidelity between demo and GHL build | Hoped for, tested after | **Structural** — same model renders both |
| Envelope enforcement | A guideline in a doc | **Schema enum** — out-of-envelope is unrepresentable |
| Cost of a new target (Webflow, WordPress) | New prompt-engineering effort | A new render function |
| Site Builder's job | Write HTML with Opus | **Compose `site.json`**; rendering is free |
| Recreation package | Lossy description | **Serialization** |

This one change eliminates the fidelity risk by construction, removes the largest model-cost line, and makes the envelope unbreakable.

---

## 2. Pipeline

Renumbered from v1 — qualification is now its own stage, and contact resolution moved to the front.

```
Google Sheet
     │
     ▼
 A0  WATCHER          Routine, hourly. Diffs sheet, claims rows (per-job lease).
     │
     ▼
 A1  QUALIFIER        need × value × reachability. Kills or defers bad rows
     │                BEFORE any expensive work. Resolves owner contact here.
     ├──────────────► deferred / unreachable → parked, never built
     ▼
 A2  RESEARCHER       Business pass + category playbook (cached, reused).
     │                Also inventories REAL assets: logo, photos, reviews.
     ▼
 A3  MESSAGING        StoryBrand derive mode. Emits 3 scored
     │                (hook, hero headline, outreach subject) triples.
     ▼
 A4  ART DIRECTOR     Direction chosen to FIT the asset inventory.
     │                Emits GHL-safe tokens only.
     ▼
 A5  ASSET PRODUCER   Fills gaps against the chosen direction. Fallback ladder.
     │
     ▼
 A6  COMPOSER         Builds site.json. Creative work. No HTML written.
     │
     ▼
 A7  RENDER + QA      Renders all targets. Technical + commercial +
     │                factual + render-parity gates.
     │◄─── fail ──── back to A6, max 2 loops, then human review
     ▼
 A8  PUBLISHER        Manifest, preview URL, state, sheet write-back.
     │
     ▼
 A9  OUTREACH         Reuses the scored hook. Human releases the send.
     │
     │  ── business says yes ──
     ▼
 A10 IMPLEMENTER      GHL renderer + vertical template → live client system.
```

**Concurrency:** A2–A8 are per-business and parallel. Cap 4 in v1.

---

## 3. The envelope as a type system

v1's four-tier table was a guideline. v2 makes it a schema.

`site.json` sections are a **closed enum**. Each section type carries a `tier` and a `ghl` capability flag. The validator rejects any document containing a section above the configured tier ceiling.

```
SectionType = Hero | LogoStrip | Problem | Guide | PlanSteps
            | ServiceGrid | Testimonials | Stats | FAQ
            | LiveBooking | LiveChat | TransitionStory
            | Success | Stakes | FinalCTA | Footer
```

| Tier | Meaning | Port method | v1 ceiling |
|---|---|---|---|
| **1 Core** | AI Studio rebuilds from prose alone | Prompt | ✅ |
| **2 Enhanced** | Needs a custom CSS block | Prompt + CSS | ✅ |
| **3 Signature** | Needs custom HTML/JS embed | Prompt + embed | ✗ (v2, max 1) |
| **0 Banned** | Cannot survive the port | — | never |

Because the ceiling is a config value checked by a validator, **raising it later is a config change, not a rewrite** — and no agent can accidentally exceed it.

**Two section types are the commercial differentiator.** `LiveBooking` and `LiveChat` are what turn "a nice page" into "a system." A static demo competes on price with every template shop. A demo whose chatbot answers questions about *their* business and whose calendar actually books is a different sale. `TransitionStory` answers the unasked objection — *how much work is this for me?* — which v1 addressed nowhere.

**Still empirical:** which real AI Studio components back each type is unvalidated. **M0 exists to fill in this table before anything is built on it.**

---

## 4. Decision log — three options per stage

The reasoning the architecture rests on. Chosen option in **bold**.

### A0 Watcher
1. Shared `state/processed.json`
2. **Per-job state file + claim lease with TTL**
3. Sheet-as-state

**#2.** Parallel jobs committing one shared file collide — a correctness bug in v1, not a preference. Per-job files never conflict; the lease auto-releases a crashed job.

### A1 Qualifier *(new stage)*
1. No qualification — build everything
2. **Score need × value × reachability; park failures**
3. Qualify manually

**#2.** The only change that moves *economics* rather than mechanics: killing ~40% of rows before research saves ~40% of total pipeline cost. Critically, **reachability belongs here** — v1 resolved owner contact at A9, meaning we could build a complete site for someone we cannot email. Contact tracing is cheap; building is not.

### A2 Researcher
1. Per-business `deep-research` only
2. **Business pass + cached category playbook**
3. Add competitor-set analysis

**#2.** Category research is expensive and ~90% reusable — fifty plumbers need one category playbook plus fifty cheap business passes. It also compounds: playbooks are curated and improve over time instead of being re-derived noisily. #3 folds in as a playbook field (commodity claims to avoid). **Asset inventory is captured here** so A4 can direct against reality.

### A3 Messaging
1. Derive mode, single output
2. **Derive mode + 3 scored (hook, hero, subject) triples**
3. Add grunt-test gate

**#2, with #3 free.** Backward pass says hook is the highest-leverage artifact. Generating them as *triples* keeps outreach subject, hero headline, and hook coherent — v1 generated outreach seven stages later via a different agent with no shared voice, which was a real coherence kink.

### A4 Art Director
1. Generate 3 directions and score
2. **Category direction presets** (extends the playbook asset)
3. **GHL-safe token schema enforcement**

**#3 mandatory, #2 adopted, #1 rejected.** #3 prevents a defect class: a beautiful direction using a font GHL cannot load fails four stages later. Variant generation is better spent on hooks than directions. **Direction is chosen against the asset inventory from A2** — v1 chose direction blind to whether assets could be produced.

### A5 Asset Producer
1. Fallback ladder: real → generated raster → SVG → typographic
2. **Photo-optional directions as the default**
3. Provenance tracking

**#2, backed by #1 and #3.** Three reasons: external image MCPs go down; fabricated "staff" photos for a real business are a trust liability; and most trades businesses have no usable photography, where a strong typographic direction reads *more* premium than bad stock. The pattern library must carry photo-free variants of every section.

### A6 Composer
1. Opus writes HTML against a library
2. **Compose `site.json`; deterministic renderers**
3. Assemble HTML partials

**#2 — the keystone.** Subsumes #3. Rendering becomes free, instant, reproducible, diffable, and the model does only the part that needs judgment.

### A7 Render + QA
1. Technical gates (impeccable, axe, Lighthouse)
2. **Technical + commercial + factual + render-parity**
3. Visual regression baseline

**#2.** v1's gate measured craft but could not fail an unpersuasive page — the wrong thing to measure when the goal is conversion. Two additions matter most:
- **Commercial gate:** offer clear in 5s, one primary CTA, proof above fold, hook present.
- **Factual gate:** every claim must trace to a source in `brief.json`. We are publishing statements about a real business; unsourced claims are both a quality defect and a liability. v1 scored confidence but never enforced it.

### A8 Publisher
1. Commit + preview URL
2. **+ noindex, demo labelling, expiry, takedown path**
3. + analytics

**#2.** We host a page carrying a real business's name and marks without their consent. It must be `noindex`, visibly marked a demo/concept, expiring, and removable on request. #3 arrives with GAP-13.

### A9 Outreach
1. Generate message here
2. **Reuse the A3 scored hook; human release; compliance**
3. Multi-touch sequence

**#2.** #3 is v2 scope. The "what switching involves" answer lives in the demo as `TransitionStory`, not as a separate artifact.

### A10 Implementer
1. Generalize the deployer with vertical templates
2. **Consume `site.json` via the GHL renderer + vertical templates**
3. Manual build

**#2 + #1.** Blocked on an information gap — see §11.

---

## 5. Folder contract

```
playbooks/{category}.json        ← shared, compounding asset
state/jobs/{slug}.json           ← per-job, no write contention

clients/{slug}/
├── 00-intake/        row.json  qualification.json
├── 01-research/      brief.json  sources.json  asset-inventory.json
├── 02-messaging/     brandscript.md  copy.json  hooks.json
├── 03-brand/         tokens.json  direction.md
├── 04-assets/        logo.svg  hero.webp  og.png  icons/
├── 05-model/         site.json          ← the artifact
├── 06-render/        html/  ghl-prompt.txt  lovable-prompt.md  SPEC.md
├── 07-screenshots/   desktop.png  tablet.png  mobile.png  full.png
├── 08-qa/            technical.json  commercial.json  factual.json  parity.json
├── 09-outreach/      email.md  sms.md  demo-url.txt
└── manifest.json
```

---

## 6. Data contracts

| File | By | Carries |
|---|---|---|
| `row.json` | A0 | slug, row hash, business, category, city, contact, notes, needs |
| `qualification.json` | A1 | need/value/reach scores, verdict, owner contact + confidence |
| `playbooks/{cat}.json` | A2 | buying trigger, top objection, search intent, trust signals, commodity claims to avoid, direction presets |
| `brief.json` | A2 | business facts, proof (verbatim reviews), sources with per-claim confidence |
| `asset-inventory.json` | A2 | real logo, usable photos, brand colors found, licensing status |
| `copy.json` | A3 | every word, keyed by section |
| `hooks.json` | A3 | 3 scored (hook, hero headline, outreach subject) triples |
| `tokens.json` | A4 | color, font, space, radius, shadow, motion — GHL-safe enums only |
| `site.json` | A6 | **ordered typed sections + props + tier. The artifact.** |

Generate JSON Schema for each and validate at every handoff. A malformed handoff fails loudly at the boundary rather than quietly producing a worse site three stages later.

---

## 7. Skills to create

Using `skill-creator`. Deliberately tight — five, not fifteen.

| Skill | Purpose | Priority |
|---|---|---|
| **`deep-research`** | Two modes: `business` (per-row) and `category` (writes/updates a playbook). Source-tagged claims with confidence. Replaces the assumed-but-nonexistent skill. | **P0** |
| **`site-model`** | The keystone. Owns the `site.json` schema, the section-type enum with tier/GHL flags, the validator, and all renderers (HTML, GHL, Lovable, SPEC). | **P0** |
| **`lead-qualifier`** | need × value × reachability scoring, wrapping `owner-contact-tracer`. | **P0** |
| **`demo-qa`** | Commercial + factual gates. Technical gates stay with `impeccable` / `playwright-cli`. | **P1** |
| **`ghl-deploy`** | Generalized from `ghl-pipeline-deployer`: keeps the idempotent create-if-not-exists architecture, templates content per vertical. | **P1** |

**Reworked, not rebuilt:** `highlevel-ai-studio-prompt-generator` becomes `site-model`'s GHL renderer. Its conversion decision tree, chatbot/calendar requirements, and no-em-dash rules are good and carry over; its sheet write-back assumption and prose-describes-design approach do not.

---

## 8. Gap register

| ID | Gap | Blocks | Pri |
|---|---|---|---|
| GAP-01 | `deep-research` skill | A2 entirely | **P0** |
| GAP-02 | Sheets write-back (service account / Apps Script) | Operator visibility | **P0** |
| GAP-03 | Per-job state store + lease | Correctness under parallelism | **P0** |
| GAP-04 | **GHL capability matrix (empirical)** | The section-type enum inherits it | **P0** |
| GAP-05 | Pattern library incl. photo-free variants | A6 has no vocabulary | **P0** |
| GAP-06 | Agency house style | Consistency floor | P1 |
| GAP-07 | Vertical GHL templates | A10 | P1 |
| GAP-08 | Fidelity harness + round-trip test | Verification | P1 |
| GAP-09 | Preview hosting, noindex, expiry, takedown | A8, and it is a consent issue | P1 |
| GAP-10 | Apps Script change trigger | Latency only | P2 |
| GAP-11 | Outreach compliance (suppression, opt-out) | Legal exposure at volume | P2 |
| GAP-12 | Asset licensing provenance | Rights defensibility | P2 |
| GAP-13 | Cost + outcome telemetry | Unit economics, and the learning loop | P2 |
| GAP-14 | **GHL AI Studio API access** | Manual vs. automated port | **P0 — investigate in M0** |
| GAP-15 | **SEO/domain migration path** | Real client harm if mishandled | P1 |
| GAP-16 | Outcome feedback loop | System never learns which demos convert | P2 |

GAP-15 is new in v2 and matters: moving a business with existing rankings onto a new GHL site can tank their traffic. `TransitionStory` must be honest about it, and A10 needs a redirect/migration checklist.

GAP-16 is the compounding one. Once outcomes (opened → clicked → replied → closed) land back in state, direction presets and hook scoring can be tuned on evidence instead of taste.

---

## 9. Roadmap

| # | Milestone | Delivers |
|---|---|---|
| **M0** | **Calibration** | Hand-build 3 sites, port each to AI Studio manually. Produces the validated section-type enum (GAP-04) and resolves GAP-14. **Nothing else starts first** — everything downstream inherits this table. |
| M1 | Foundations | `deep-research`, per-job state, Sheets write-back, hosting + noindex/expiry |
| M2 | `site-model` | Schema, validator, HTML + GHL renderers, round-trip test |
| M3 | Front of funnel | A0 Watcher, A1 Qualifier — qualified rows with owner contact |
| M4 | Content | A2 Researcher + playbook cache, A3 Messaging with scored hooks |
| M5 | Design | A4 Art Director (GHL-safe tokens), A5 Assets (photo-optional) |
| M6 | Compose + verify | A6 Composer, A7 four-gate QA |
| M7 | Orchestration | A8 Publisher, Routine, fan-out — unattended batch of 10 |
| M8 | Outreach | A9 + compliance, human release |
| M9 | Delivery | A10 + vertical templates — a client live in GHL |
| M10 | Learning | GAP-16 outcome loop feeding hook scoring and presets |

---

## 10. What changed from v1

| # | v1 | v2 | Why |
|---|---|---|---|
| 1 | HTML is the artifact | **`site.json` is the artifact** | Fidelity becomes structural, not aspirational |
| 2 | Envelope is a guideline | **Envelope is a schema enum** | Cannot be exceeded by accident |
| 3 | No qualification | **A1 Qualifier** | ~40% cost cut before expensive work |
| 4 | Contact traced at A9 | **Traced at A1** | v1 could build sites for unreachable leads |
| 5 | Research per business | **Category playbook cache** | Compounding asset; large cost + quality win |
| 6 | One hook | **3 scored triples** | Hook is the highest-leverage artifact |
| 7 | Outreach copy at A9 | **Reuses A3 hook** | v1 had no shared voice across the funnel |
| 8 | Direction, then assets | **Inventory, then direction** | v1 chose directions it could not resource |
| 9 | Photography assumed | **Photo-optional by default** | Dependency risk + fake-staff trust liability |
| 10 | Technical QA only | **+ commercial + factual gates** | v1 could not fail an unpersuasive or unsourced page |
| 11 | Shared state file | **Per-job files + lease** | Parallel git writes collided |
| 12 | Public demo URLs | **noindex, labelled, expiring** | Consent and takedown |
| 13 | — | **`LiveBooking` / `LiveChat` / `TransitionStory`** | Sells the system, not the page; answers the real objection |
| 14 | — | **SEO migration path (GAP-15)** | Avoidable client harm |
| 15 | — | **Outcome feedback loop (GAP-16)** | Generator → learning system |

---

## 11. Open information gaps

The architecture has no unresolved *design* kinks. Three *information* gaps remain that only the operator or M0 can close. Each is isolated behind an interface, so build can start now.

**11.1 — The `aj-ghl` system (operator).** `ghl-pipeline-deployer` states it is "the foundation of the aj-ghl system" and that "nothing else in the aj-ghl system works until this runs." That implies **sibling skills that are not synced to this environment.** If they exist in Claude Desktop, A10 should extend them rather than duplicate or conflict with them. *Isolated behind:* A10 consumes `site.json` through a renderer; whatever deploys it is swappable.

**11.2 — GHL AI Studio API (M0).** If AI Studio is UI-only, the demo→GHL port stays a human copy-paste and the GHL renderer's job is to make that paste perfect. If an API exists, A10 automates end to end. *Isolated behind:* the renderer emits a prompt either way.

**11.3 — Real sheet schema (operator).** Column names and a few live rows, so A0's normalizer matches reality instead of a guess. *Isolated behind:* `row.json` is the contract; only the normalizer changes.
