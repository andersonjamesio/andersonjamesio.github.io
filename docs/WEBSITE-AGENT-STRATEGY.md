# Website Agent Department — Build Strategy

**Status:** Strategy / build spec. Nothing here is implemented yet.
**Audience:** Fable 5 (implementation agent) and the human operator.
**Goal:** A row lands in a Google Sheet. A conversion-ready demo website, its screenshots, its copy, its assets, and two recreation prompts (Lovable + GHL AI Studio) land in a folder. Outreach goes out. When the business says yes, the same system is rebuilt for real inside their HighLevel account.

---

## 0. Read this first: four constraints that shape everything

These are not risks to monitor. They are facts that change the design. Every one was verified against the actual tools in this environment.

### 0.1 "New row" cannot be event-driven with the tools we have

`mcp__Google_Drive__*` exposes `read_file_content`, `create_file`, `search_files`, `copy_file`, and permissions. There is **no cell write, no row append, and no change notification.** We cannot watch a sheet, and we cannot write a status column back to the source sheet.

This breaks two assumptions:

- The trigger must be **polling** (a durable Routine that diffs the sheet against a local state file), or an **Apps Script** `onChange` installed on the sheet that POSTs to a webhook. Apps Script is the correct long-term answer; polling is the correct v1.
- The existing `highlevel-ai-studio-prompt-generator` skill claims it writes an "AI Prompt" column back into the spreadsheet. **With current tooling it cannot.** That skill needs rework (see §7, GAP-02).

`CronCreate` is not a candidate: its own contract says jobs are session-only, in-memory, gone when Claude exits, expire after 7 days, and only fire while the REPL is idle. The durable scheduler is `mcp__Claude_Code_Remote__create_trigger` (server-side Routine, survives restarts, minimum hourly).

### 0.2 `brand-guidelines` is Anthropic's brand, not ours and not the client's

The skill applies **Anthropic's** official colors and typography. Pointing it at a client's plumbing site paints that site in Anthropic's identity. That is wrong twice: it is off-brand for the client, and it uses another company's visual identity commercially.

What "consistent look" should actually mean here is two separate things, and they must not be conflated:

1. **Agency house style** — the craft signature that makes every demo we ship recognizably ours (layout rhythm, spacing scale, motion restraint, typographic discipline). This is a *quality floor*, and it is ours to author. Does not exist yet — GAP-06.
2. **Per-client brand** — colors, type, and tone derived from the client's actual business, category, and any existing assets. Generated per job by the Art Director agent via `theme-factory` + `brandkit`.

`brand-guidelines` stays in the repo as a **structural reference** for how a brand system is expressed. Its values do not ship to clients.

### 0.3 The demo's ceiling is whatever GHL AI Studio can rebuild

This is the most important strategic constraint in the document.

We now have 38 design skills capable of producing genuinely bespoke work — scroll-linked animation, custom WebGL, elaborate SVG choreography. GHL AI Studio is a prompt-to-page builder with a fixed component model. If we demo something AI Studio cannot reproduce, we have sold something we cannot deliver, and the first delivery call becomes a downgrade conversation.

Three ways to resolve it:

| Strategy | What it means | Fidelity | Wow ceiling | Verdict |
|---|---|---|---|---|
| **A. Constrain to GHL** | Only design patterns AI Studio can rebuild from a prompt | ~100% | Medium-high | **Recommended for v1** |
| **B. Dual-track** | Bespoke HTML demo, accept ~85% GHL rebuild | ~85% | Very high | Rejected — sells a gap |
| **C. Constrain + signature injection** | Strategy A, plus one custom HTML/CSS block per site | ~95% | High | **Target for v2** |

**Recommendation: build v1 on A, architect for C.** The pattern library (§5) is tiered precisely so that moving from A to C is a config change, not a rewrite.

The demo's job is to win the deal, and a demo you can deliver in full beats a prettier one you have to walk back. Restraint here is a business decision, not an aesthetic one.

### 0.4 "Recreate it exactly from a prompt" does not work — ship a spec instead

The request is that a vibe coder takes a prompt and remakes the site *exactly*. Prose prompts into a generative builder are not deterministic. The same prompt produces a different site twice in a row.

Exactness comes from removing the model's freedom on everything that matters:

- **Design tokens as literal values** — `#F5F0EB`, `1.25rem`, `Instrument Serif`, not "a warm off-white."
- **Copy verbatim** — every headline, subhead, button label, and body block quoted exactly, marked do-not-paraphrase.
- **Assets as URLs** — the actual logo and images we generated, hosted and linked.
- **Section-by-section structural spec** — order, layout, column ratios, breakpoints.
- **The rendered HTML/CSS itself** — shipped alongside as ground truth.

The prompt becomes the *narration* of a spec, not a wish. This is why the recreation package (§6) is five files, not one.

---

## 1. System overview

```
Google Sheet (business list)
        │
        ▼
┌─────────────────┐
│  A0 DISPATCHER  │  Routine, hourly. Diffs sheet vs state. Claims new rows.
└────────┬────────┘
         │  job folder + row.json
         ▼
┌─────────────────────────────────────────────────────┐
│  DISCOVERY                                          │
│  A1 Researcher ──────► A2 Messaging Strategist      │
│  (business+category)   (StoryBrand → all site copy) │
└────────┬────────────────────────────────────────────┘
         │  brief.json + copy.json
         ▼
┌─────────────────────────────────────────────────────┐
│  DESIGN                                             │
│  A3 Art Director ──┬──► A4 Asset Producer           │
│  (tokens+direction)└──► (logo, imagery, icons)      │
└────────┬────────────────────────────────────────────┘
         │  tokens.json + assets/
         ▼
┌─────────────────┐
│  A5 SITE BUILDER│  HTML/CSS/JS, Tier-constrained patterns only
└────────┬────────┘
         │  site/
         ▼
┌─────────────────┐      fail
│  A6 QA + SHOTS  │ ─────────────► back to A5 (max 2 loops)
└────────┬────────┘
         │ pass: screenshots/, qa/
         ▼
┌─────────────────┐
│  A7 RECREATION  │  SPEC.md, tokens, copy, lovable.md, ghl-ai-studio.txt
└────────┬────────┘
         ▼
┌─────────────────┐
│  A8 PACKAGER    │  manifest.json, publish preview, write state
└────────┬────────┘
         ▼
┌─────────────────┐
│  A9 OUTREACH    │  email/SMS w/ demo link → GHL contact + pipeline
└────────┬────────┘
         │  ── business says yes ──
         ▼
┌─────────────────┐
│ A10 IMPLEMENTER │  Real GHL build: site, forms, calendar, automations
└─────────────────┘
```

**Concurrency:** A1–A8 are per-business and fully parallel across businesses. Cap at 4 concurrent jobs in v1 (Higgsfield image generation and Playwright are the bottlenecks).

---

## 2. The agent roster

Each agent gets its own context, its own tool grant, and a strict input/output contract. An agent exists as a separate agent only when it has a distinct failure mode, a distinct skill set, or needs to run in parallel.

### A0 — Dispatcher
| | |
|---|---|
| **Model** | Haiku 4.5 |
| **Trigger** | Routine, hourly (`create_trigger`, fresh session per fire) |
| **Tools** | `mcp__Google_Drive__read_file_content`, `search_files`, Read, Write, Bash |
| **Skills** | none |
| **In** | Sheet ID, `state/processed.json` |
| **Out** | `clients/{slug}/00-intake/row.json`, job claim in state |

Reads the sheet, normalizes every row, computes a stable `slug` (`{business}-{city}` kebab-cased), diffs against `processed.json`, and claims unseen rows. Claiming is a **write to local state before dispatch** so a crashed job is not silently reprocessed. Validates required fields; a row missing business name or category goes to `needs-input` rather than a half-researched site.

Idempotency is on `slug` + a hash of the row's content, so an edited row reprocesses but an unchanged one never does.

### A1 — Researcher
| | |
|---|---|
| **Model** | Sonnet 5 |
| **Tools** | WebSearch, WebFetch, Read, Write |
| **Skills** | `deep-research` *(to be built — GAP-01)* |
| **In** | `row.json` |
| **Out** | `01-research/brief.json`, `sources.json` |

Two research passes:

1. **Business-specific** — existing site (if any), Google Business Profile, reviews, services, service area, pricing signals, differentiators, real photos, owner name.
2. **Category-level** — what customers in this category actually search for, the buying trigger, the top objection, what competitors' sites all say (so we can avoid saying it), regulatory/trust signals, seasonality.

Every claim in the brief carries a source URL. Anything unverified is marked `"confidence": "low"` and is barred from appearing in copy as fact. Review quotes are captured verbatim with attribution for use as social proof.

### A2 — Messaging Strategist
| | |
|---|---|
| **Model** | Opus 5 |
| **Tools** | Read, Write |
| **Skills** | `storybrand-messaging` |
| **In** | `brief.json` |
| **Out** | `02-messaging/brandscript.md`, `copy.json` |

Runs the SB7 framework against the brief. **Important adaptation:** the skill is written as an interactive coaching session that asks one question at a time. In this pipeline there is no human to answer, so it runs in **derive mode** — the brief supplies the answers, and every SB7 element is inferred from researched evidence rather than elicited.

The skill's quality gates still apply and still block: single 5-word desire, all three problem levels, empathy plus authority, 3–4 step plan, a direct CTA that is not "Learn more," success that resolves the opening desire. Failing a gate sends it back through `references/common-mistakes.md` before any copy is written.

Its writing constraints are inherited wholesale and are non-negotiable downstream: 5th-grade reading level, active voice, no em dashes, no semicolons, and the banned-word list.

`copy.json` is keyed by section and is the **single source of truth for every word on the site.** A5 may not invent, trim, or rewrite copy.

### A3 — Art Director
| | |
|---|---|
| **Model** | Opus 5 |
| **Tools** | Read, Write, WebFetch |
| **Skills** | `theme-factory`, `taste-skill`, `frontend-design`, `awesome-design-md`, `design-system` |
| **In** | `brief.json`, `copy.json`, house style |
| **Out** | `03-brand/tokens.json`, `direction.md` |

Chooses a visual direction appropriate to the category — a law firm and a taco truck should not receive the same palette — then generates a complete token set: color ramps, type scale, spacing scale, radii, shadows, motion durations and easings.

Two hard rules:

- Every token must be expressible in the GHL envelope (§5). No token that only exists in a bespoke build.
- `awesome-design-md` is a **reference for how mature brands reason**, not a source to copy. We do not ship Stripe's palette to a client.

Output tokens are the contract for A4, A5, and A7 alike. A single `tokens.json` is what makes the HTML demo and the GHL rebuild agree.

### A4 — Asset Producer
| | |
|---|---|
| **Model** | Sonnet 5 |
| **Tools** | `mcp__Higgsfield__generate_image`, `generate_image_batch`, `remove_background`, `upscale_image`, `jobs_wait`, Read, Write, Bash |
| **Skills** | `imagegen` (SVG), `canvas-design`, `banner-design` |
| **In** | `tokens.json`, `direction.md`, `brief.json` |
| **Out** | `04-assets/` |

Division of labor by what each tool is actually good at:

- **`imagegen` (SVG)** — logo, wordmark, icons, patterns. Vector, crisp, editable, no API cost. Explicitly cannot do photography.
- **Higgsfield `generate_image`** — hero imagery, team/context photography, textures. Raster.
- **`remove_background` / `upscale_image`** — cleanup for product and portrait shots.

Every asset is written with a token-derived palette so imagery and UI agree. Real photos found by A1 are preferred over generated ones whenever licensing is clear; generated imagery is labeled as such in the manifest so we never imply a stock person is a real customer.

All output is optimized (WebP, sized per breakpoint) before A5 sees it.

### A5 — Site Builder
| | |
|---|---|
| **Model** | Opus 5 |
| **Tools** | Read, Write, Edit, Bash |
| **Skills** | `ui-ux-pro-max`, `design-system`, `ui-styling`, `animate`, `apple-design`, `emil-design-eng` |
| **In** | `tokens.json`, `copy.json`, `04-assets/` |
| **Out** | `05-site/` |

Assembles `index.html`, `styles.css`, `app.js`. Constraints:

- **Only patterns from the Tier 1/2 library (§5).** Tier 3 requires an explicit flag.
- Every value comes from `tokens.json` as a CSS custom property. **No hardcoded colors or sizes anywhere** — this is what makes the GHL port mechanical instead of interpretive.
- Copy is inserted verbatim from `copy.json`.
- Semantic HTML, WCAG 2.1 AA, keyboard reachable, `prefers-reduced-motion` respected.
- No build step, no framework, no external requests. Self-contained and portable.

### A6 — QA & Screenshots
| | |
|---|---|
| **Model** | Sonnet 5 |
| **Tools** | Bash (Playwright), Read, Write |
| **Skills** | `impeccable`, `webapp-testing`, `playwright-cli` |
| **Agent** | `design-review` subagent |
| **In** | `05-site/` |
| **Out** | `06-screenshots/`, `08-qa/` |

Chromium is pre-installed at `/opt/pw-browsers/chromium` with `PLAYWRIGHT_BROWSERS_PATH` already set. Never run `playwright install`.

Captures 1440 / 768 / 390 viewports plus full-page, then runs:

- `impeccable` — visual anti-pattern detection
- `design-review` subagent — ranked design findings across viewports
- axe-core — WCAG 2.1 AA
- Lighthouse — performance, a11y, SEO
- **Token-drift check** — greps the CSS for literal hex/px values that should have been variables

**Gate:** zero critical impeccable findings, zero axe violations, Lighthouse a11y ≥ 95, zero token drift. Fail routes back to A5 with the specific findings. **Maximum 2 repair loops**, then the job is flagged for human review rather than burning tokens indefinitely.

### A7 — Recreation Packager
| | |
|---|---|
| **Model** | Opus 5 |
| **Tools** | Read, Write |
| **Skills** | `highlevel-ai-studio-prompt-generator` *(needs rework — GAP-02)* |
| **In** | everything upstream |
| **Out** | `07-recreate/` (five files, §6) |

Precision work. See §6 for the full package contract.

### A8 — Packager & Publisher
| | |
|---|---|
| **Model** | Haiku 4.5 |
| **Tools** | Read, Write, Bash, GitHub MCP |
| **In** | job folder |
| **Out** | `manifest.json`, live preview URL, state update |

Writes the manifest, commits the job folder, publishes the demo to a preview URL, and marks the job complete in state. Preview hosting options in §8.

### A9 — Outreach
| | |
|---|---|
| **Model** | Sonnet 5 |
| **Tools** | Read, Write, GHL API via Bash |
| **Skills** | `storybrand-messaging` (transitional CTA), `owner-contact-tracer` |
| **In** | `manifest.json`, `brief.json` |
| **Out** | `09-outreach/`, GHL contact + pipeline card |

The demo link is the whole pitch. The message is short, references one specific researched detail about their business (proof we did the work), links the demo, and uses a transitional CTA. Owner contact resolution runs through `owner-contact-tracer` when the sheet lacks a decision maker.

**Sending is gated on human approval in v1.** Outbound messaging to real businesses at volume carries legal exposure (CAN-SPAM, TCPA for SMS, state-level rules). The agent drafts and queues; a human releases. Automating the send is a v2 decision the operator makes deliberately, with suppression lists and opt-out handling in place.

### A10 — GHL Implementer
| | |
|---|---|
| **Model** | Opus 5 |
| **Tools** | GHL API via Bash, Read, Write |
| **Skills** | `ghl-pipeline-deployer` *(needs generalizing — GAP-07)* |
| **In** | full job folder |
| **Out** | Live GHL sub-account build |

Runs when a business converts. Rebuilds the demo for real in their HighLevel account: site from the recreation package, forms, calendar, chatbot, pipelines, automations.

`ghl-pipeline-deployer` currently deploys a **WSB financial-services** framework — eight named pipelines about licensing and securities. That is not a plumber's pipeline. The skill's *architecture* is excellent and should be kept: idempotent create-if-not-exists, ordered deployment, ID capture into `config.json`. Its *content* must become template-driven per vertical.

---

## 3. Folder contract

Every job produces this exact structure. Agents read and write only their own directory plus upstream reads.

```
clients/{slug}/
├── 00-intake/        row.json
├── 01-research/      brief.json  sources.json
├── 02-messaging/     brandscript.md  copy.json
├── 03-brand/         tokens.json  direction.md
├── 04-assets/        logo.svg  hero.webp  og.png  icons/
├── 05-site/          index.html  styles.css  app.js  assets/
├── 06-screenshots/   desktop.png  tablet.png  mobile.png  full.png
├── 07-recreate/      SPEC.md  tokens.json  copy.json
│                     lovable-prompt.md  ghl-ai-studio-prompt.txt
├── 08-qa/            impeccable.json  axe.json  lighthouse.json
│                     design-review.md
├── 09-outreach/      email.md  sms.md  demo-url.txt
└── manifest.json
```

`manifest.json` is the job's index: slug, status, timestamps, per-phase agent + model + token cost, QA scores, asset provenance (generated vs. real), demo URL, and the tier level used.

---

## 4. Data contracts

Shape matters more than exhaustive fields. Fable 5 should generate JSON Schema files from these and validate at every handoff — a malformed handoff should fail loudly at the boundary, not silently produce a worse site three agents later.

**`row.json`** — normalized intake
```json
{
  "slug": "string", "row_hash": "string",
  "business_name": "string", "category": "string",
  "city": "string", "state": "string",
  "website": "string|null", "phone": "string|null",
  "email": "string|null", "contact_name": "string|null",
  "notes": "string", "needs": ["string"]
}
```

**`brief.json`** — research output
```json
{
  "business": { "services": [], "service_area": "", "differentiators": [],
                "years_in_business": null, "owner": null, "existing_site_critique": "" },
  "category": { "buying_trigger": "", "top_objection": "",
                "search_intent": [], "trust_signals": [], "commodity_claims": [] },
  "proof": { "reviews": [{"quote":"","author":"","source":"","rating":0}],
             "credentials": [], "real_photos": [] },
  "sources": [{"url":"","claim":"","confidence":"high|medium|low"}]
}
```

**`copy.json`** — verbatim site copy, StoryBrand-derived
```json
{
  "meta": { "title": "", "description": "", "og_title": "", "og_description": "" },
  "hero": { "headline": "", "subhead": "", "cta_primary": "", "cta_transitional": "" },
  "problem": { "heading": "", "body": "", "pains": [] },
  "guide": { "empathy": "", "authority": "", "proof_points": [] },
  "plan": { "heading": "", "steps": [{"title":"","body":""}] },
  "services": [{"name":"","body":"","icon":""}],
  "testimonials": [{"quote":"","author":"","context":""}],
  "success": { "heading": "", "body": "", "outcomes": [] },
  "stakes": { "heading": "", "body": "" },
  "faq": [{"q":"","a":""}],
  "final_cta": { "heading": "", "body": "", "cta": "" },
  "footer": { "tagline": "", "nav": [], "legal": "" }
}
```

**`tokens.json`** — the design contract
```json
{
  "color":  { "bg":"", "surface":"", "text":"", "muted":"",
              "accent":"", "accent_fg":"", "border":"" },
  "font":   { "display":"", "body":"", "scale":[], "weights":[] },
  "space":  { "scale":[], "section_y":"" },
  "radius": { "sm":"", "md":"", "lg":"" },
  "shadow": { "sm":"", "md":"" },
  "motion": { "duration_fast":"", "duration_base":"", "ease":"" },
  "tier":   1
}
```

---

## 5. The GHL reproducibility envelope

The mechanism that keeps the demo deliverable. Every pattern is tiered by how it survives the port to AI Studio.

| Tier | Definition | Port method | v1 |
|---|---|---|---|
| **0 — Banned** | Cannot survive the port | — | Never |
| **1 — Core** | AI Studio rebuilds from prose prompt alone | Prompt | Yes |
| **2 — Enhanced** | Needs a custom CSS block | Prompt + CSS | Yes |
| **3 — Signature** | Needs custom HTML/JS embed | Prompt + embed | v2, max 1 per site |

**Tier 1 — Core.** Sticky minimal header with one CTA. Hero (headline, subhead, CTA, supporting image). Alternating-tone sections. Feature/service card grids. Testimonial blocks and logo strips. Numbered process/plan steps. FAQ accordion. Form embeds. Calendar booking widget. Chat widget. Standard footer. Responsive grid. Background color, gradient, and image. Button hover states.

**Tier 2 — Enhanced.** Asymmetric column ratios. Custom type scale and font pairing. Offset/overlapping elements. Fine-grained spacing rhythm. CSS-only scroll reveals. Custom card treatments. Decorative SVG dividers. Gradient text.

**Tier 3 — Signature.** Scroll-linked animation. Interactive calculators and configurators. Canvas/WebGL. Custom cursor. Complex SVG choreography. Parallax.

**Tier 0 — Banned outright.** Anything requiring a build step or framework. External JS dependencies. Custom fonts outside GHL's supported set. Anything that breaks GHL's mobile renderer. Anything that cannot be expressed as tokens plus markup.

**Critical unknown:** these tiers are a *hypothesis*. Nobody has empirically tested what AI Studio actually reproduces. **Milestone 0 (§9) is a calibration sprint that validates this table before we build on it.** Getting this table wrong is the single highest-cost error available in this project, because everything downstream inherits it.

---

## 6. The recreation package

Five files. The prompt alone is the weakest of them and is deliberately the last.

**`SPEC.md`** — ground truth. Section-by-section: order, layout, column ratios, spacing, every token used, every asset, responsive behavior per breakpoint, interaction states. Written so a competent developer reproduces the site without seeing it.

**`tokens.json`** — literal values, copy-pasteable.

**`copy.json`** — verbatim, flagged do-not-paraphrase.

**`lovable-prompt.md`** — narrates `SPEC.md` for a vibe coder. Structure: stack declaration → design tokens as literal values → section-by-section build order → verbatim copy blocks → asset URLs → interaction spec → explicit non-goals ("do not add sections, do not rewrite copy, do not substitute colors").

**`ghl-ai-studio-prompt.txt`** — plain prose, no Markdown, single block, pastes clean into AI Studio. Inherits from the existing skill: business context, logo/image URLs, design instructions, SEO/AEO/conversion copy rules, the conversion element from the decision tree (quiz for service businesses, lead capture for retail, reservation for hospitality), non-negotiable chatbot and calendar widgets, mobile optimization, global header/footer, and no em dashes. Upgraded to carry literal token values and verbatim copy rather than descriptions of them.

**Verification (GAP-08):** a fidelity harness that screenshots the GHL rebuild, diffs it against `06-screenshots/`, and scores structural and color agreement. Below threshold, the prompt gets revised. Without this we are guessing about the one thing the whole strategy rests on.

---

## 7. Tool inventory

### Have — production-ready

| Tool | Role |
|---|---|
| 38 design skills + `design-review` agent | A3, A5, A6 |
| `storybrand-messaging` | A2 — all copy |
| `impeccable` | A6 — anti-patterns |
| `theme-factory`, `brandkit`, `design-system` | A3 — tokens |
| `imagegen` (SVG) | A4 — logo, icons |
| `canvas-design`, `banner-design` | A4 — static art |
| `playwright-cli`, `webapp-testing` + Chromium preinstalled | A6 — screenshots, QA |
| Higgsfield MCP (`generate_image`, `remove_background`, `upscale_image`) | A4 — raster |
| `lead-scraper`, `owner-contact-tracer` | A9 — contact resolution |
| GitHub MCP + this repo (GitHub Pages) | A8 — versioning, hosting |
| `mcp__Claude_Code_Remote__create_trigger` | A0 — durable scheduling |
| `create_session` | Parallel job fan-out |
| Google Drive MCP (read) | A0 — sheet read |

### Have — needs rework before use

| Tool | Problem | Fix |
|---|---|---|
| `highlevel-ai-studio-prompt-generator` | Assumes sheet write-back (impossible); prompt describes design instead of specifying it | Rewrite as A7 component; literal tokens + verbatim copy; output to file |
| `ghl-pipeline-deployer` | Hardcoded WSB financial-services pipelines | Keep idempotent architecture, template the content per vertical |
| `brand-guidelines` | Anthropic's brand | Demote to structural reference; author house style separately |

### Do not have — must build

| ID | Gap | Why it blocks | Priority |
|---|---|---|---|
| **GAP-01** | `deep-research` skill | A1 has no research methodology; user assumed it exists | **P0** |
| **GAP-02** | Sheets write-back (service account or Apps Script) | Cannot record status, demo URL, or prompt back to source | **P0** |
| **GAP-03** | Job state store + queue (`state/processed.json`, claims, retries) | Without it, duplicate and lost jobs | **P0** |
| **GAP-04** | **GHL AI Studio capability matrix (empirical)** | §5 tiers are unvalidated; everything inherits this | **P0** |
| **GAP-05** | Tiered pattern library (markup + CSS per pattern) | A5 has no constrained vocabulary to build from | **P0** |
| **GAP-06** | Agency house style / quality floor | No consistency across demos | **P1** |
| **GAP-07** | Vertical pipeline templates for GHL | A10 deploys wrong pipelines | **P1** |
| **GAP-08** | Fidelity harness (demo vs GHL visual diff) | Cannot verify the core promise | **P1** |
| **GAP-09** | Preview hosting + URL scheme | Nothing to link in outreach | **P1** |
| **GAP-10** | Sheet change trigger (Apps Script webhook) | Polling only; up to 1hr latency | **P2** |
| **GAP-11** | Outreach compliance layer (suppression, opt-out, CAN-SPAM/TCPA) | Legal exposure at volume | **P2** |
| **GAP-12** | Asset licensing/provenance tracking | Cannot prove image rights | **P2** |
| **GAP-13** | Cost telemetry per job | No unit economics | **P2** |
| **GAP-14** | GHL AI Studio API access (may be UI-only) | Determines manual vs automated port | **P2 — investigate** |

---

## 8. Orchestration and infrastructure

**Scheduling.** `create_trigger` Routine, hourly, fresh session per fire, running the A0 Dispatcher prompt. Survives restarts. Use an off-minute cron (`13 * * * *`) rather than `0 * * * *`.

**Fan-out.** A0 claims up to 4 rows, then spawns one `create_session` per job. Each job session runs A1→A8 sequentially in its own context. Sequential-within-job matters: each phase's output is the next phase's input, and a single context per job keeps the site coherent.

**State.** `state/processed.json`, committed to the repo. Claim before dispatch. Records slug, row hash, status, timestamps, retry count. This is the only thing preventing duplicate work, and it must be written before the job starts, not after it finishes.

**Preview hosting.** Three options:

1. **GitHub Pages on this repo** — `/{slug}/` under `andersonjamesio.github.io`. Free, versioned, zero new infra. Public — anyone with the URL sees it. **Recommended for v1.**
2. **Higgsfield `deploy_website`** — managed, isolated, but adds a dependency and cost.
3. **GHL funnel itself** — highest fidelity to the eventual deliverable, but manual until GAP-14 resolves.

**Failure policy.** Per-phase retry ×1. QA repair loop max 2. Then `needs-review` and stop. Never ship a failing site; never loop forever. Every failure writes its reason into the manifest.

**Cost control.** Model tier is assigned per agent (Haiku for mechanical, Opus for taste and code). Per-job token cost lands in the manifest so unit economics are visible from job one.

---

## 9. Build roadmap for Fable 5

Strictly ordered. Each milestone is independently verifiable, and later milestones assume earlier ones are real.

### M0 — Calibration (do this first, before writing any agent)
Manually build 3 test sites at increasing ambition. Port each to GHL AI Studio by hand. Record precisely what survives, what degrades, what breaks.

**Deliverable:** validated §5 tier table (GAP-04) and a resolved answer on GAP-14.

Everything downstream is built on this table. Skipping M0 means discovering the ceiling after building the machine that assumes it.

### M1 — Foundations
GAP-01 `deep-research` skill · GAP-03 state store · GAP-02 Sheets write-back · GAP-09 hosting + URL scheme.
**Deliverable:** a sheet row can be read, claimed, recorded, and a placeholder page published.

### M2 — Design system
GAP-05 tiered pattern library · GAP-06 house style.
**Deliverable:** a hand-assembled site built only from library patterns that passes the A6 gate.

### M3 — Content pipeline
A1 Researcher · A2 Messaging Strategist.
**Deliverable:** row in → `brief.json` + `copy.json` out, passing StoryBrand gates.

### M4 — Design pipeline
A3 Art Director · A4 Asset Producer.
**Deliverable:** brief in → `tokens.json` + complete asset set out.

### M5 — Build and verify
A5 Site Builder · A6 QA.
**Deliverable:** end-to-end row → screenshotted, QA-passing site.

### M6 — Recreation
A7 · GAP-08 fidelity harness.
**Deliverable:** GHL rebuild scoring above fidelity threshold against the original.

### M7 — Orchestration
A0 Dispatcher · A8 Packager · Routine · fan-out.
**Deliverable:** unattended sheet-to-demo for a batch of 10.

### M8 — Outreach
A9 · GAP-11 compliance.
**Deliverable:** queued, human-approved outreach with demo links and GHL sync.

### M9 — Delivery
A10 · GAP-07 vertical templates.
**Deliverable:** a converted client fully live in HighLevel.

---

## 10. Decisions needed from the operator

Answering these changes what gets built. None block starting M0.

1. **Fidelity strategy** — confirm Strategy A for v1 (constrain to GHL), architecting toward C. Or accept a fidelity gap for a higher wow ceiling.
2. **Preview hosting** — GitHub Pages (public, free, recommended) vs. Higgsfield vs. GHL funnels.
3. **Demo privacy** — is a publicly-guessable demo URL for a business that has not opted in acceptable? Affects hosting choice.
4. **Outreach automation** — confirm human-in-the-loop sending for v1.
5. **Verticals** — which categories do we target first? GAP-07 templates and the M0 test sites should match.
6. **Volume** — rows per week? Drives concurrency and cost ceilings.
7. **House style** — do we have existing agency brand assets to encode, or does the Art Director author it from scratch?
8. **Sheet schema** — the actual column names and a sample of real rows, so A0's normalizer matches reality rather than a guess.

---

## Appendix — Skill-to-agent map

| Agent | Skills |
|---|---|
| A0 Dispatcher | — |
| A1 Researcher | `deep-research` *(build)* |
| A2 Messaging | `storybrand-messaging` |
| A3 Art Director | `theme-factory`, `brandkit`, `taste-skill`, `frontend-design`, `design-system`, `awesome-design-md` |
| A4 Assets | `imagegen`, `canvas-design`, `banner-design`, Higgsfield MCP |
| A5 Builder | `ui-ux-pro-max`, `design-system`, `ui-styling`, `animate`, `apple-design`, `emil-design-eng`, `frontend-design` |
| A6 QA | `impeccable`, `webapp-testing`, `playwright-cli`, `design-review` agent |
| A7 Recreation | `highlevel-ai-studio-prompt-generator` *(rework)* |
| A8 Packager | — |
| A9 Outreach | `storybrand-messaging`, `owner-contact-tracer`, `lead-scraper` |
| A10 Implementer | `ghl-pipeline-deployer` *(generalize)* |

**Unused by this pipeline** (available for bespoke work): `brutalist-skill`, `soft-skill`, `minimalist-skill`, `redesign-skill`, `slides`, `img2threejs`, `algorithmic-art`, `prototype`, `ask-sonner`, `pick-ui-library`, `stitch-skill`, `image-to-code-skill`, `web-artifacts-builder`, `theme-factory` variants.
