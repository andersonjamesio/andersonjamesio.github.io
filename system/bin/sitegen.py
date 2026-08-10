#!/usr/bin/env python3
"""sitegen — deterministic renderer for site.json.

One typed model, many renderers. The HTML demo, the GHL custom-values payload,
the AI Studio prompt sequence, the operator console, and the SPEC all derive
from the same site.json, so they cannot disagree.

Usage:
  sitegen.py validate  <job_dir>
  sitegen.py render    <job_dir> [--mode demo|ghl]
  sitegen.py prompts   <job_dir>
  sitegen.py all       <job_dir>          # validate + render both modes + prompts

Zero dependencies. Python 3.9+.
"""
import json, re, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # system/
TEMPLATES = ROOT / "templates"
RULES = ROOT / "prompt-rules"
AGENCY_EMAIL = "james@andersonjames.io"

# ---------------------------------------------------------------- loading

def load(job_dir: Path):
    site = json.loads((job_dir / "04-model" / "site.json").read_text())
    tdir = TEMPLATES / site["template"]
    contract = json.loads((tdir / "contract.json").read_text())
    theme = json.loads((tdir / "themes" / f"{site['theme']}.json").read_text())
    html = (tdir / "render.html").read_text()
    return site, contract, theme, html, tdir

# ---------------------------------------------------------------- validation

def repeat_items(slots: dict, section_key: str, fields):
    """Collect contiguous indexed items: services.0.name, services.1.name ..."""
    items, i = [], 0
    while True:
        item = {f: slots.get(f"{section_key}.{i}.{f}") if f != "label"
                else slots.get(f"{section_key}.{i}.label") for f in fields}
        # simpler: a repeat item exists if ANY of its fields is present
        present = {f: slots.get(f"{section_key}.{i}.{f}") for f in fields}
        if not any(v for v in present.values()):
            break
        items.append(present)
        i += 1
    return items

def validate(site, contract) -> list:
    errs = []
    slots, ops, media = site["slots"], site["ops"], site["media"]
    variant = site.get("variant", "photo")

    for sec in contract["sections"]:
        gov = sec.get("governing_slot")
        active = sec["required"] or bool(slots.get(gov, "").strip() if gov else False)
        # fixed slots
        for s in sec.get("slots", []):
            v = slots.get(s["key"], "")
            if s["required"] and active and not v.strip():
                errs.append(f"missing required slot: {s['key']}")
            if v and s.get("max_chars") and len(v) > s["max_chars"]:
                errs.append(f"slot over max_chars ({len(v)}>{s['max_chars']}): {s['key']}")
        # repeats
        rep = sec.get("repeat")
        if rep and active:
            items = repeat_items(slots, sec["key"] if sec["key"] != "testimonials" else "testimonial", rep["slots"])
            if len(items) < rep["min"]:
                errs.append(f"section {sec['key']}: {len(items)} items, min {rep['min']}")
            if len(items) > rep["max"]:
                errs.append(f"section {sec['key']}: {len(items)} items, max {rep['max']}")
            for i, it in enumerate(items):
                for f, v in it.items():
                    if not (v or "").strip():
                        errs.append(f"repeat item incomplete: {sec['key']}.{i}.{f}")

    for k in contract.get("ops_required", []):
        if not ops.get(k, "").strip():
            errs.append(f"missing ops value: {k}")
    for k in contract.get("media_required", []):
        if not media.get(k, "").strip():
            errs.append(f"missing media: {k}")
    if variant == "photo":
        for k in contract.get("media_required_photo_variant", []):
            if not media.get(k, "").strip():
                errs.append(f"missing media for photo variant: {k} (use variant photo-free instead?)")

    # orphan slots — anything not in the contract vocabulary
    vocab = set()
    for sec in contract["sections"]:
        for s in sec.get("slots", []):
            vocab.add(s["key"])
        rep = sec.get("repeat")
        if rep:
            base = sec["key"] if sec["key"] != "testimonials" else "testimonial"
            for i in range(rep["max"]):
                for f in rep["slots"]:
                    vocab.add(f"{base}.{i}.{f}")
    for k in slots:
        if k not in vocab:
            errs.append(f"orphan slot not in contract: {k}")
    return errs

# ---------------------------------------------------------------- html render

def strip_block(html, name, keep_inner):
    """Handles both HTML comment markers and CSS comment markers."""
    for pat in (re.compile(rf"<!-- BEGIN {re.escape(name)} -->(.*?)<!-- END {re.escape(name)} -->", re.S),
                re.compile(rf"/\* BEGIN {re.escape(name)} \*/(.*?)/\* END {re.escape(name)} \*/", re.S)):
        html = pat.sub(lambda m: m.group(1) if keep_inner else "", html)
    return html

def expand_repeats(html, site, contract):
    slots = site["slots"]
    for sec in contract["sections"]:
        rep = sec.get("repeat")
        if not rep:
            continue
        base = sec["key"] if sec["key"] != "testimonials" else "testimonial"
        items = repeat_items(slots, base, rep["slots"])
        pat = re.compile(rf"<!-- BEGIN repeat:{re.escape(sec['key'])} -->(.*?)<!-- END repeat:{re.escape(sec['key'])} -->", re.S)
        m = pat.search(html)
        if not m:
            continue
        chunk = m.group(1)
        out = "".join(
            re.sub(r"\{\{item\.([a-z_]+)\}\}", lambda mm, it=it: it.get(mm.group(1), "") or "", chunk)
            for it in items)
        html = pat.sub(lambda _ : out, html, count=1)
    return html

def render_html(site, contract, theme, html, mode):
    slots, ops, media = site["slots"], site["ops"], site["media"]
    meta = site.get("meta", {})

    # optional sections: strip when governing slot empty
    for sec in contract["sections"]:
        gov = sec.get("governing_slot")
        if gov is not None:
            keep = bool(slots.get(gov, "").strip())
            html = strip_block(html, f"section:{sec['key']}", keep)

    # demo-only chrome; photo blocks drop entirely in the photo-free variant
    html = strip_block(html, "demo-only", keep_inner=(mode == "demo"))
    html = strip_block(html, "photo-only", keep_inner=(site.get("variant") != "photo-free"))
    html = expand_repeats(html, site, contract)

    def theme_get(path):
        node = theme
        for part in path.split("."):
            node = node[part]
        return str(node)

    html = re.sub(r"\{\{theme:([a-z_.]+)\}\}", lambda m: theme_get(m.group(1)), html)
    html = re.sub(r"\{\{slot:([a-z_.0-9]+)\}\}", lambda m: slots.get(m.group(1), ""), html)
    if mode == "demo":
        html = re.sub(r"\{\{ops:([a-z_0-9]+)\}\}", lambda m: ops.get(m.group(1), ""), html)
    else:  # ghl: leave literal custom-value tokens for HighLevel to resolve
        html = re.sub(r"\{\{ops:([a-z_0-9]+)\}\}", lambda m: "{{custom_values." + m.group(1) + "}}", html)
    html = re.sub(r"\{\{media:([a-z_0-9]+)\}\}", lambda m: media.get(m.group(1), ""), html)
    html = html.replace("{{meta:title}}", meta.get("title", ops.get("business_name", "")))
    html = html.replace("{{meta:description}}", meta.get("description", ""))
    html = html.replace("{{variant}}", site.get("variant", "photo"))
    html = html.replace("{{year}}", str(datetime.date.today().year))
    html = html.replace("{{agency_email}}", AGENCY_EMAIL)
    return html

# ---------------------------------------------------------------- prompts (S0-S6)

RULES_HEADER = """STANDING RULES (these override anything that seems to conflict):
- Paste text exactly as given. Never reword, shorten, or improve it.
- Never add content, sections, stats, or claims I did not supply.
- Use only the colors, fonts, and sizes from the design system I gave you.
- Body text minimum 16px. Text contrast minimum 4.5:1.
- One primary CTA style on the page. Secondary actions look quieter.
- Nothing scrolls horizontally at any screen width.
- No lorem ipsum. No emoji as icons. No more than two font families.
- If something is missing, leave it empty and tell me. Do not invent a filler.
"""

def s0():
    con = (RULES / "00-constitution.md").read_text()
    body = re.sub(r"<!--.*?-->\n?", "", con, flags=re.S).replace("# 00 — Constitution\n", "").strip()
    return ("You are building a website for a real business. I have already made every "
            "design and copy decision. Your job is to execute them exactly, not to improve them.\n\n"
            "These are permanent rules for our entire session. Never override them, "
            "even if a later instruction of mine seems to conflict.\n\n"
            f"{body}\n\nReply \"Rules understood\" and build nothing yet.")

def s1(theme):
    c, f, r = theme["color"], theme["font"], theme["radius"]
    return (f"{RULES_HEADER}\nThis is the complete design system. Use only these values.\n\n"
            "COLORS\n"
            f"Background        {c['bg']}\nSurface           {c['surface']}\n"
            f"Alt surface       {c['surface2']}\nText              {c['ink']}\n"
            f"Muted text        {c['muted']}\nAccent            {c['accent']}\n"
            f"Accent text       {c['accent_fg']}\nBorder            {c['border']}\n"
            f"Dark band         {c['footer_bg']} with text {c['footer_ink']}\n\n"
            "The accent color appears only on primary buttons and key highlights. Nowhere else.\n\n"
            "TYPOGRAPHY\n"
            f"Headings   {f['display']}, weight {f['display_weight']}\n"
            f"Body       {f['body']}, weight 400\n"
            "Sizes      hero headline largest on page, section headings clearly smaller, body 16px minimum\n"
            "Line height 1.2 headings, 1.6 body\n\n"
            f"CORNERS  {r['sm']} small, {r['md']} medium, {r['lg']} large\n"
            f"SHADOW   one elevation only: {theme['shadow']}\n"
            f"MOTION   {theme['motion']['duration']} transitions, hover states and one entrance per section only\n\n"
            "Confirm the palette and type scale. Build nothing yet.")

SECTION_INTENT = {
    "hero": "full-width opening: headline left, supporting image right (or centered text if no image), primary button plus quiet phone button",
    "trust": "slim dark horizontal band of credential chips, centered",
    "problem": "heading, short paragraph, three pain cards in a row",
    "guide": "heading plus two side-by-side cards: empathy and authority",
    "services": "heading plus a grid of equal-height service cards, three per row on desktop",
    "plan": "heading plus three numbered step cards on the alternate surface tone",
    "testimonials": "heading plus up to three quote cards",
    "faq": "heading plus an accordion list, one question open at a time",
    "final": "dark closing band: heading and button left, contact details right",
}

def s2(site, contract):
    lines, n = [], 0
    slots = site["slots"]
    for sec in contract["sections"]:
        gov = sec.get("governing_slot")
        if gov is not None and not slots.get(gov, "").strip():
            continue
        n += 1
        lines.append(f"{n}. {sec['key'].upper()} — {SECTION_INTENT.get(sec['key'], '')}")
    return (f"{RULES_HEADER}\nBuild the page skeleton only. Use the section labels below as visible "
            "placeholder headings. No real copy yet, no images yet.\n\n"
            "Sections in this exact order:\n" + "\n".join(lines) + "\n\n"
            "Layout notes:\n"
            "- Page content max width 1150px, centered, with comfortable side gutters\n"
            "- Sticky header: logo left, phone number and one CTA button right\n"
            "- Alternate the background tone between neighbouring sections for rhythm\n\n"
            "Show me the skeleton.")

def s3(site, contract):
    slots, ops = site["slots"], site["ops"]
    blocks = []
    def add(label, key):
        v = slots.get(key, "").strip()
        if v:
            blocks.append(f"=== {label} ===\n{v}")
    add("HERO HEADLINE", "hero.headline"); add("HERO SUBHEAD", "hero.sub")
    add("HERO BUTTON", "hero.cta"); add("HERO NOTE", "hero.cta_note")
    trust = repeat_items(slots, "trust", ["label"])
    if trust:
        blocks.append("=== TRUST BAND ITEMS (one per line) ===\n" + "\n".join(t["label"] for t in trust))
    add("PROBLEM HEADING", "problem.heading"); add("PROBLEM PARAGRAPH", "problem.body")
    blocks.append("=== PROBLEM PAIN CARDS (one per line) ===\n" +
                  "\n".join(slots.get(f"problem.pains.{i}", "") for i in range(3)))
    add("WHY-US HEADING", "guide.heading")
    add("WHY-US CARD 1 (We get it)", "guide.empathy"); add("WHY-US CARD 2 (We've done it)", "guide.authority")
    add("SERVICES HEADING", "services.heading")
    for i, it in enumerate(repeat_items(slots, "services", ["name", "body"])):
        blocks.append(f"=== SERVICE CARD {i+1} ===\n{it['name']}\n{it['body']}")
    add("PLAN HEADING", "plan.heading")
    for i in range(3):
        blocks.append(f"=== STEP {i+1} ===\n{slots.get(f'plan.steps.{i}.title','')}\n{slots.get(f'plan.steps.{i}.body','')}")
    q = repeat_items(slots, "testimonial", ["quote", "author", "context"])
    if q:
        add("REVIEWS HEADING", "testimonials.heading")
        for i, it in enumerate(q):
            blocks.append(f"=== REVIEW {i+1} (verbatim customer quote) ===\n“{it['quote']}”\n{it['author']} · {it['context']}")
    fq = repeat_items(slots, "faq", ["q", "a"])
    if fq:
        add("FAQ HEADING", "faq.heading")
        for i, it in enumerate(fq):
            blocks.append(f"=== FAQ {i+1} ===\nQ: {it['q']}\nA: {it['a']}")
    add("FINAL HEADING", "final.heading"); add("FINAL PARAGRAPH", "final.body"); add("FINAL BUTTON", "final.cta")
    blocks.append("=== CONTACT BLOCK (final section, right side) ===\n"
                  f"{ops['business_name']}\n{ops['phone_display']} (link to call)\n"
                  f"Weekdays {ops['hours_weekday']}\nWeekends {ops['hours_weekend']}\n"
                  f"{ops['address_city']}, {ops['address_state']} · License {ops['license_number']}")
    return (f"{RULES_HEADER}\nFill in the real content now. The text between the === markers is final. "
            "Paste it exactly. Do not reword, shorten, expand, or improve any part of it.\n\n"
            + "\n\n".join(blocks) +
            "\n\nWhen done, confirm that every block matches what I sent, word for word.")

def s4():
    r = (RULES / "04-responsive.md").read_text()
    body = re.sub(r"<!--.*?-->\n?", "", r, flags=re.S)
    body = body.replace("# 04 — Responsive\n", "").strip()
    return (f"{RULES_HEADER}\nMake this work at every screen size.\n\n{body}\n\n"
            "Walk through each section at 390 and tell me what you changed.")

def s5(site, contract):
    ops = site["ops"]
    element = contract.get("conversion_element", "quiz")
    quiz = ("QUALIFYING QUIZ (before the form)\n"
            "3 questions, one at a time:\n"
            "1. What do you need help with? (options from the services on this page)\n"
            "2. How urgent is it? (Emergency today / This week / Planning ahead)\n"
            "3. Where is the property? (city or zip)\n"
            "Then a form capturing name, email, phone. Nothing more.\n")
    formblock = {"quiz": quiz,
                 "lead_form": "LEAD FORM with the supplied incentive; capture name and email only.\n",
                 "reservation": "RESERVATION widget plus a short event-enquiry form.\n"}[element]
    return (f"{RULES_HEADER}\nAdd the conversion elements.\n\n{formblock}\n"
            "After submit: show the booking calendar immediately. Never a dead thank-you page.\n\n"
            "CALENDAR\nEmbed the booking calendar below the form. Heading: Book your visit\n\n"
            "CHAT WIDGET\nBottom-right. Opening message: "
            f"\"Need a hand? Ask us anything about your {ops.get('service_area','area')} job.\"\n"
            "Capture name and email before offering the booking link. Must work on mobile.\n\n"
            "Every one of these must work on mobile.")

def s6():
    return (f"{RULES_HEADER}\nFix these specific issues. Change nothing else.\n\n"
            "<paste numbered findings from qa/findings.md here — one line each:\n"
            " n. SECTION: finding. Fix: instruction>\n\n"
            "Do not redesign. Do not adjust anything I did not list.")

CHECKS = {
    "S0": "It replied that rules are understood and built nothing.",
    "S1": "Palette and fonts match the spec exactly. Accent appears nowhere yet. Nothing else built.",
    "S2": "Sections in the exact order listed, visible placeholder headings, no copy, no images.",
    "S3": "Spot-check three blocks word for word against the prompt. Zero paraphrasing. All blocks present.",
    "S4": "At 390px: no horizontal scroll anywhere, nav collapsed with CTA visible, headline >= 28px.",
    "S5": "Quiz -> form -> calendar flow works. Chat opens on mobile. Test-submit reaches the pipeline.",
    "S6": "Every listed finding fixed. Nothing else changed. Re-screenshot and re-run QA.",
}

def render_prompts(site, contract, theme, out: Path, slug):
    out.mkdir(parents=True, exist_ok=True)
    stages = {"S0-constitution": s0(), "S1-design-system": s1(theme),
              "S2-structure": s2(site, contract), "S3-content": s3(site, contract),
              "S4-responsive": s4(), "S5-conversion": s5(site, contract), "S6-remediation": s6()}
    for name, text in stages.items():
        (out / f"{name}.txt").write_text(text)
    lines = [f"# Operator Console — {slug}", "",
             f"Template `{site['template']}` · theme `{site['theme']}` · variant `{site['variant']}`", "",
             "Work top to bottom. Paste each stage into AI Studio, run its acceptance check,",
             "advance only on pass. A stage failing twice escalates to the design team —",
             "do not improvise fixes.", ""]
    for i, name in enumerate(stages):
        key = name.split("-")[0]
        lines += [f"## {i}. {name}", "",
                  f"Prompt: `prompts/{name}.txt`", "",
                  f"**Accept when:** {CHECKS[key]}", "",
                  "- [ ] pasted  - [ ] check passed", ""]
    lines += ["## After S6 passes", "",
              "- [ ] Publish inside GHL",
              "- [ ] Submit one test lead end to end (form -> pipeline -> speed-to-lead SMS)",
              "- [ ] Confirm A2P registration status before promising SMS features",
              "- [ ] Handover walkthrough booked", ""]
    (out / "PROTOCOL.md").write_text("\n".join(lines))
    return list(stages)

# ---------------------------------------------------------------- spec + lovable

def render_spec(site, contract, theme, html_demo):
    c = theme["color"]
    lines = [f"# SPEC — {site['ops']['business_name']}", "",
             f"Template {site['template']} · Theme {site['theme']} · Variant {site['variant']}", "",
             "## Tokens", "```json", json.dumps(theme, indent=2), "```", "",
             "## Section order"]
    slots = site["slots"]
    for sec in contract["sections"]:
        gov = sec.get("governing_slot")
        if gov is not None and not slots.get(gov, "").strip():
            lines.append(f"- {sec['key']} — OMITTED (no content)")
        else:
            lines.append(f"- {sec['key']} — {SECTION_INTENT.get(sec['key'],'')}")
    lines += ["", "## Slots (verbatim, do-not-paraphrase)", "```json",
              json.dumps(site["slots"], indent=2), "```", "",
              "## Operational values (GHL custom values)", "```json",
              json.dumps(site["ops"], indent=2), "```", "",
              "## Ground truth", "The rendered `index.html` in this folder is the reference. "
              "Any rebuild must match it section for section.", ""]
    return "\n".join(lines)

def render_lovable(site, contract, theme):
    return "\n".join([
        "Build a single-page marketing site. Plain HTML, CSS, and minimal JS. No framework, no build step.",
        "",
        "DESIGN TOKENS (use these literal values, nothing else):",
        json.dumps({"colors": theme["color"], "fonts": {k: theme["font"][k] for k in ("display","body","display_weight")},
                    "radius": theme["radius"], "shadow": theme["shadow"]}, indent=2),
        "",
        "SECTIONS in this exact order, content verbatim from the JSON below. Do not rewrite any text.",
        json.dumps({"slots": site["slots"], "ops": site["ops"], "media": site["media"]}, indent=2),
        "",
        "RULES: one primary CTA style; body text >= 16px; contrast >= 4.5:1; nothing scrolls horizontally",
        "at 390/768/1440; respect prefers-reduced-motion; FAQ as native details/summary; sticky minimal header.",
        "NON-GOALS: do not add sections, do not rewrite copy, do not substitute colors, do not add stock photos.",
    ])

# ---------------------------------------------------------------- main

def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    cmd, job_dir = sys.argv[1], Path(sys.argv[2]).resolve()
    mode = "demo"
    if "--mode" in sys.argv:
        mode = sys.argv[sys.argv.index("--mode") + 1]
    site, contract, theme, html, _ = load(job_dir)
    slug = job_dir.name

    errs = validate(site, contract)
    qa_dir = job_dir / "07-qa"; qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "slots.json").write_text(json.dumps(
        {"gate": "slot-completeness", "pass": not errs, "errors": errs}, indent=2))
    if cmd == "validate" or errs:
        print(("PASS — contract satisfied" if not errs else
               "FAIL — " + str(len(errs)) + " errors:\n  " + "\n  ".join(errs)))
        if errs: sys.exit(2)
        if cmd == "validate": return

    out = job_dir / "05-render"; out.mkdir(parents=True, exist_ok=True)
    if cmd in ("render", "all"):
        modes = [mode] if cmd == "render" else ["demo", "ghl"]
        for m in modes:
            doc = render_html(site, contract, theme, html, m)
            name = "index.html" if m == "demo" else "ghl-page.html"
            (out / name).write_text(doc)
            print(f"rendered {name} ({len(doc)} bytes, mode={m})")
        (out / "SPEC.md").write_text(render_spec(site, contract, theme, None))
        (out / "lovable-prompt.md").write_text(render_lovable(site, contract, theme))
        (out / "ghl-custom-values.json").write_text(json.dumps(site["ops"], indent=2))
        print("rendered SPEC.md, lovable-prompt.md, ghl-custom-values.json")
    if cmd in ("prompts", "all"):
        stages = render_prompts(site, contract, theme, out / "prompts", slug)
        print(f"rendered {len(stages)} prompt stages + PROTOCOL.md")

if __name__ == "__main__":
    main()
