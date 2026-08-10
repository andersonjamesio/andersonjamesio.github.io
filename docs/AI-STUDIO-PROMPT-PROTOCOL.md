# AI Studio Prompt Protocol

**Purpose:** AI Studio executes well and reasons poorly. This protocol does all the reasoning upstream and hands it a sequence of unambiguous instructions, each carrying only the knowledge it needs at that moment.

**Generated, not written.** Every prompt below is rendered deterministically from `site.json` by the `site-model` skill. The operator never composes prose — they paste blocks in order and run an acceptance check between each.

---

## 1. Why a sequence instead of one prompt

A single long prompt fails in four specific ways, all of which we have designed around:

| Failure | Cause | Countermeasure |
|---|---|---|
| Rules ignored late in the build | Attention dilutes over long inputs; a rule stated at line 5 is gone by section 8 | **Rules header** repeated at the top of every stage |
| Content paraphrased | The model "improves" copy when it holds copy and layout instructions together | Copy delivered **alone**, in its own stage, marked verbatim |
| Layout fights content | Both decided at once, so neither is clean | **Structure before content** — bones, then flesh |
| Responsive as an afterthought | Breakpoint rules are unactionable before layout exists | Responsive is its **own stage**, after structure |

**The load-bearing principle:** never ask it to decide anything. Every color, size, word, and section order arrives pre-decided. Its only job is faithful execution.

---

## 2. The six stages

| # | Stage | Delivers | Operator advances when |
|---|---|---|---|
| **S0** | Constitution | Permanent rules, no build | It acknowledges and has built nothing |
| **S1** | Design system | Literal tokens | Palette and type match spec exactly |
| **S2** | Structure | Section skeleton, no copy | Order and layout correct, placeholders visible |
| **S3** | Content | Verbatim copy + assets | Zero paraphrasing, all copy present |
| **S4** | Responsive | Breakpoint correctness | No horizontal scroll at 390/768/1440 |
| **S5** | Conversion | Forms, calendar, chat | Booking and chat function |
| **S6** | Remediation | Fixes from *our* QA | All findings cleared |

S6 loops. Everything before it is linear.

---

## 3. The rules header

Prepended to **every** stage from S1 onward. AI Studio may lose earlier context, so the most-violated rules are restated each time. Keep it to these eight lines — longer and it dilutes the stage payload.

```
STANDING RULES (these override anything that seems to conflict):
- Paste text exactly as given. Never reword, shorten, or improve it.
- Never add content, sections, stats, or claims I did not supply.
- Use only the colors, fonts, and sizes from the design system I gave you.
- Body text minimum 16px. Text contrast minimum 4.5:1.
- One primary CTA style on the page. Secondary actions look quieter.
- Nothing scrolls horizontally at any screen width.
- No lorem ipsum. No emoji as icons. No more than two font families.
- If something is missing, leave it empty and tell me. Do not invent a filler.
```

---

## 4. Stage prompts

Angle brackets are render slots filled from `site.json`.

### S0 — Constitution

Sent alone. Nothing is built in this stage. Its only job is to install the frame before there is content to distract from it.

```
You are building a website for a real business. I have already made every
design and copy decision. Your job is to execute them exactly, not to
improve them.

These are permanent rules for our entire session. Never override them,
even if a later instruction of mine seems to conflict.

CONTENT LAW
1. Never invent, paraphrase, shorten, or improve any text I give you.
2. Never add sections, testimonials, statistics, awards, credentials, or
   claims I did not supply. This is a real business. Invented claims are
   a legal problem, not a style problem.
3. If something looks missing, leave the space empty and tell me.

DESIGN LAW
4. Use only the colors, fonts, and sizes from the design system I give
   you next. Never introduce another value.
5. One primary call-to-action style. Secondary actions are quieter.
6. Never center body text longer than one line.
7. Never put text over a busy part of a photo without a solid or gradient
   scrim behind it.
8. Section spacing comes only from the spacing scale I give you.

MOTION LAW
9. Animation only on hover states and one entrance per section. Nothing
   loops. Nothing autoplays.
10. All transitions between 150ms and 300ms.
11. Respect prefers-reduced-motion.

QUALITY LAW
12. Body text minimum 16px.
13. Contrast minimum 4.5:1 for body text, 3:1 for large text.
14. Every image gets descriptive alt text.
15. Every interactive element is keyboard reachable with a visible focus state.

NEVER USE
- Lorem ipsum or placeholder text of any kind
- Photos of people presented as this business's staff or customers
- Emoji as section icons or bullets
- More than two font families
- Text lines longer than 75 characters

Reply "Rules understood" and build nothing yet.
```

### S1 — Design system

```
<RULES HEADER>

This is the complete design system. Use only these values.

COLORS
Background        <bg>
Surface           <surface>
Text              <ink>
Muted text        <muted>
Accent            <accent>
Accent text       <accent_fg>
Border            <border>

The accent color appears only on primary buttons and key highlights.
Nowhere else.

TYPOGRAPHY
Headings   <display_font>, weight <display_weight>
Body       <body_font>, weight 400
Scale      <h1>/<h2>/<h3>/<body>/<small>
Line height 1.2 headings, 1.6 body

SPACING SCALE
<space_scale>
Use only these. Section vertical padding is <section_y>.

CORNERS  <radius_sm> small, <radius_md> medium, <radius_lg> large
SHADOWS  One elevation only: <shadow>

Confirm the palette and type scale. Build nothing yet.
```

### S2 — Structure

```
<RULES HEADER>

Build the page skeleton only. Use the section labels as visible
placeholder headings. No real copy yet, no images yet.

Sections in this exact order:
<for each section>
<n>. <SECTION_NAME> — <layout_intent>
</for>

Layout notes:
- Page max width <max_width>, centered, with <gutter> side gutters
- <asymmetry_note>
- Header is sticky, minimal, one CTA button

Show me the skeleton.
```

Structure lands before content because layout decided alongside copy produces neither cleanly. A visible skeleton is also cheap to correct — reordering sections costs one prompt here and a rebuild later.

### S3 — Content

The highest-risk stage: it is where paraphrasing happens. Copy arrives fenced and labelled, one section at a time for pages over six sections.

```
<RULES HEADER>

Fill in the real content now. The text between the === markers is final.
Paste it exactly. Do not reword, shorten, expand, or improve any part of it.

=== HERO HEADLINE ===
<hero.headline>
=== HERO SUBHEAD ===
<hero.sub>
=== HERO BUTTON ===
<hero.cta>
=== HERO IMAGE ===
<media.hero>
Alt text: <media.hero_alt>

<repeat per section>

When done, confirm that every block matches what I sent, word for word.
```

That closing confirmation request matters — asking it to verify makes drift visible instead of silent.

### S4 — Responsive

Injected here rather than in S0 because breakpoint rules are unactionable until layout exists.

```
<RULES HEADER>

Make this work at every screen size. Breakpoints: 390 mobile,
768 tablet, 1440 desktop.

1. Nothing scrolls horizontally at any width. This is the first thing
   to check and the most common failure.
2. Tap targets minimum 44x44px on mobile.
3. Multi-column layouts stack to one column below 768.
4. Hero headline scales to about 60% of desktop size at 390, never
   below 28px.
5. Section vertical padding reduces by half on mobile, not more.
6. Navigation collapses to one menu button below 768, keeping one
   visible CTA.
7. Images never exceed 100% of their container.
8. Check every section at 390 before telling me it is done.

Walk through each section at 390 and tell me what you changed.
```

### S5 — Conversion

```
<RULES HEADER>

Add the conversion elements.

<conversion_element>   (quiz / lead form / reservation, from template contract)
- Fields: <fields>
- Submit goes to: <form_destination>
- After submit, show the calendar booking widget

CALENDAR
Embed the booking calendar. Heading: <calendar_heading>

CHAT WIDGET
Bottom-right. Opening message: "<chat_opener>"
Capture name and email before offering a booking link.
Must work on mobile.

Every one of these must work on mobile.
```

### S6 — Remediation

Not free-form. We screenshot the published page, run `impeccable`, axe, and Lighthouse against it, and render findings into a numbered fix list. The operator pastes; we re-screenshot; repeat.

```
<RULES HEADER>

Fix these specific issues. Change nothing else.

<n>. <section>: <finding>. Fix: <instruction>

Do not redesign. Do not adjust anything I did not list.
```

"Change nothing else" is load-bearing — without it a fix prompt triggers a redesign and undoes accepted stages.

---

## 5. The rule library

Our 38 design skills are long-form reasoning written for a capable model. AI Studio needs terse imperatives. The library is the distillation layer, and it is a real build artifact.

```
prompt-rules/
├── 00-constitution.md    universal law            → S0
├── 01-design-system.md   token discipline         → S1
├── 02-structure.md       layout + hierarchy       → S2
├── 03-copy.md            verbatim + voice         → S3
├── 04-responsive.md      breakpoints              → S4
├── 05-a11y.md            WCAG 2.1 AA              → S0 + S6
├── 06-conversion.md      CTA, forms, proof        → S5
└── 07-antipatterns.md    from impeccable          → S6
```

| Source skill | Distilled into | As |
|---|---|---|
| `impeccable` | `07-antipatterns` | "Never do X" bans |
| `ui-ux-pro-max`, `design-system` | `01`, `02` | Token and spacing law |
| `frontend-design`, `taste-skill` | `02` | Hierarchy and restraint |
| `storybrand-messaging` | `03` | Voice rules, banned words, no em dashes |
| `animate`, `apple-design` | `00` | Motion restraint |
| WCAG / axe | `05` | Contrast, targets, focus |

**Rule of distillation:** every rule must be checkable by looking at the result. "Use good hierarchy" is unusable. "Body text minimum 16px" is enforceable. Anything that cannot be verified from a screenshot does not belong in a prompt — it belongs upstream in our own reasoning.

---

## 6. Static content, dynamic operations

Your instruction — make dynamic things static wherever possible — resolves into a clean split, and the reasoning is stronger than convenience.

| Content | Mechanism | Why |
|---|---|---|
| Headlines, body, services, testimonials, FAQ | **Static, typed by AI Studio** | Must be in the HTML source for SEO. No render dependency. Nothing to fail at page load. |
| Phone, address, hours, booking URL, service area, license number, review link, tracking IDs | **Custom values** | Genuinely reusable, appears in many places, client updates centrally |
| Images | **Media library URL, static in page** | Alt text is content; belongs in source |

Two benefits beyond simplicity:

**SEO.** Copy injected at render is weaker for crawlers than copy in the source. For a business selling websites, that is not a detail.

**Blast radius.** GAP-17 (do location custom values render for anonymous visitors?) now only affects a handful of operational fields. If it misbehaves, a phone number is wrong — visible and fixable in a minute. Under the old design, a failure produced a blank page.

Page copy cannot be API-injected anyway, since pages are read-only. The prompt *is* the delivery mechanism for content. That is exactly why this protocol carries the weight it does.

---

## 7. Where the snapshot fits

Snapshots carry funnels, websites, workflows, pipelines, calendars, custom values, custom fields, forms, templates, and trigger links. They do **not** carry contacts, credentials, domains, phone numbers, or conversation history.

So the per-client build is:

```
1. Create sub-account from snapshot        API   (SaaS Pro: available)
   → arrives with the template page, pipelines, workflows, calendars
2. Upload media                            API
3. Set operational custom values           API
4. Run the S0–S6 prompt protocol           HUMAN  ← the only manual step
   → adapts the template page to this client
5. Configure custom fields, pipelines      API
6. Connect domain, phone, integrations     HUMAN  (snapshots exclude these)
```

The snapshot is the floor, not the finish. The operator never starts from a blank page — they start from a designed template and use the protocol to adapt it. If AI Studio does something unhelpful, the template is still there to revert to.

**Estimated human time per client: 15–25 minutes**, nearly all of it pasting prompts and eyeballing acceptance checks.

---

## 8. Operator console

Rendered per job as `05-render/PROTOCOL.md` — a single printable page:

- Each stage's prompt in a copy button
- The acceptance check for that stage
- What to do when a check fails (retry text, or escalate)
- A progress checklist

The operator needs no design judgment. Every judgment was made upstream and encoded. If a stage fails twice, it escalates to us rather than inviting improvisation — an operator inventing a fix is exactly the "thinking" we removed from the loop.

---

## 9. Open questions for M0

1. **Does AI Studio retain conversation context across prompts?** Determines whether the rules header can shrink. Test: state a rule in S0, violate-bait it in S3.
2. **Practical prompt length ceiling?** Determines whether S3 splits per section or ships whole.
3. **Can it edit an existing snapshot page, or does it only generate fresh?** Determines whether the snapshot template is a starting point or just a fallback. **This is the highest-value unknown in the protocol.**
4. **Does it honor exact hex values, or normalize to its own palette?** If it normalizes, tokens move to custom CSS.
5. **Do location custom values render for anonymous visitors?** (GAP-17, now low blast radius.)
