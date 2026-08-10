#!/usr/bin/env python3
"""qa_gates — deterministic halves of the commercial, factual, and craft gates.

Model-judged checks (is the offer clear in 5 seconds?) live with the demo-qa
skill; everything here is mechanically checkable and runs in CI.

Usage: qa_gates.py <job_dir>
Writes 07-qa/commercial.json, 07-qa/factual.json, 07-qa/craft.json.
Exit 0 all pass, 2 otherwise.
"""
import json, re, sys
from pathlib import Path

# storybrand banned words (subset that matters in short site copy) + em dash ban
BANNED_WORDS = {"delve","embark","unlock","revolutionize","disruptive","utilize","tapestry",
                "unveil","pivotal","groundbreaking","cutting-edge","ever-evolving","harness",
                "testament","landscape","navigating","realm","elevate","seamless","synergy"}
PLACEHOLDER = re.compile(r"lorem ipsum|\bTBD\b|\bTODO\b|placeholder", re.I)

def rel_lum(hexcolor):
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i+2], 16)/255 for i in (0, 2, 4))
    f = lambda c: c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r) + 0.7152*f(g) + 0.0722*f(b)

def contrast(a, b):
    la, lb = rel_lum(a), rel_lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def main():
    job = Path(sys.argv[1]).resolve()
    site = json.loads((job / "04-model" / "site.json").read_text())
    html = (job / "05-render" / "index.html").read_text()
    theme = json.loads((Path(__file__).resolve().parents[1] / "templates" / site["template"]
                        / "themes" / f"{site['theme']}.json").read_text())
    brief_p = job / "01-research" / "brief.json"
    brief = json.loads(brief_p.read_text()) if brief_p.exists() else None
    qa = job / "07-qa"; qa.mkdir(exist_ok=True)
    slots, ops = site["slots"], site["ops"]
    all_copy = " ".join(slots.values())

    # ---------------- commercial gate (deterministic parts)
    c_errs = []
    cta = slots.get("hero.cta", "")
    if not cta: c_errs.append("no primary CTA label")
    if cta.lower() in ("learn more", "submit", "click here"):
        c_errs.append(f"weak CTA label: {cta!r}")
    if html.count(cta) < 3:
        c_errs.append("primary CTA not present in header+hero+final (needs 3 occurrences)")
    if f'tel:{ops.get("phone_primary","")}' not in html:
        c_errs.append("no clickable phone link")
    if "<ul>" not in html.split("<section", 2)[0] and "trust" not in html.split("</header>", 1)[1][:4000]:
        c_errs.append("no proof element near the first viewport (trust band missing)")
    if len(slots.get("hero.headline", "")) > 60:
        c_errs.append("hero headline over 60 chars")

    # ---------------- factual gate
    f_errs = []
    if brief:
        sourced_quotes = {r["quote"].strip() for r in brief.get("proof", {}).get("reviews", [])}
        i = 0
        while slots.get(f"testimonial.{i}.quote"):
            q = slots[f"testimonial.{i}.quote"].strip()
            if q not in sourced_quotes:
                f_errs.append(f"testimonial.{i}.quote not verbatim from brief.json sources")
            i += 1
        # numeric claims in copy must appear in some sourced claim text
        claims = " ".join(s["claim"] for s in brief.get("sources", []))
        for num in set(re.findall(r"\b\d{2,}(?:,\d{3})*\+?\b", all_copy)):
            if num not in claims and num not in " ".join(ops.values()):
                f_errs.append(f"numeric claim '{num}' in copy has no source in brief.json")
    else:
        f_errs.append("brief.json missing — factual gate cannot run")

    # ---------------- craft gate (mechanical subset of impeccable)
    k_errs = []
    if "—" in all_copy: k_errs.append("em dash in copy (banned by voice rules)")
    if ";" in all_copy: k_errs.append("semicolon in copy (banned by voice rules)")
    for w in BANNED_WORDS:
        if re.search(rf"\b{w}\b", all_copy, re.I):
            k_errs.append(f"banned word in copy: {w}")
    if PLACEHOLDER.search(html): k_errs.append("placeholder text reached the render")
    for img in re.findall(r"<img[^>]*>", html):
        m = re.search(r'alt="([^"]*)"', img)
        if not m or not m.group(1).strip():
            k_errs.append(f"image missing alt text: {img[:60]}")
    c = theme["color"]
    for name, fg, bg in [("body", c["ink"], c["bg"]), ("body-on-surface", c["ink"], c["surface"]),
                         ("muted", c["muted"], c["surface"]), ("accent-btn", c["accent_fg"], c["accent"]),
                         ("footer", c["footer_ink"], c["footer_bg"])]:
        ratio = contrast(fg, bg)
        need = 4.5 if name != "accent-btn" else 4.5
        if ratio < need:
            k_errs.append(f"contrast {name}: {ratio:.2f} < {need}")

    results = {"commercial": c_errs, "factual": f_errs, "craft": k_errs}
    ok = True
    for gate, errs in results.items():
        (qa / f"{gate}.json").write_text(json.dumps(
            {"gate": gate, "pass": not errs, "errors": errs}, indent=2))
        print(f"{gate:11} {'PASS' if not errs else 'FAIL'}"
              + ("" if not errs else "\n  " + "\n  ".join(errs)))
        ok = ok and not errs
    sys.exit(0 if ok else 2)

if __name__ == "__main__":
    main()
