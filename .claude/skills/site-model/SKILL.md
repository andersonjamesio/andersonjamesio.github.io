---
name: site-model
description: Owns site.json — the typed page model that is the single source of truth for every render target (HTML demo, GHL prompt sequence, Lovable prompt, SPEC, custom-values payload). Use when composing a site from copy + template + theme (A6 Composer), when validating a slot map against a template contract, or when rendering any output. Trigger on "compose the site", "render the demo", "generate the prompts", "validate site.json".
---

# site-model

One typed model, many renderers — all deterministic code in `system/bin/sitegen.py`. The model composes creatively; the renders are free. This is what makes the demo and the delivered GHL site identical rather than similar.

## Composing site.json (the creative act)

Inputs: `copy.json` + `hooks.json` (A3), template + theme choice (A4), `asset-inventory` (A2). Output: `clients/{slug}/04-model/site.json` per `system/schemas/site.schema.json`.

1. Read the template contract (`system/templates/{id}/contract.json`). The contract is the vocabulary — you may only fill slots it declares. Orphan slots fail validation.
2. Map copy into slots. **Verbatim** — composing means selecting and placing, never rewriting. The selected hook triple's `hero_headline` goes in `hero.headline`.
3. Respect `max_chars` by choosing shorter copy variants upstream, never by truncating.
4. Repeatable sections: fill what the business actually has. Three real services beat six padded ones. No reviews => leave `testimonial.0.quote` empty and the section disappears — never pad with invented quotes.
5. `ops` carries operational data only (phone, hours, booking URL...). It becomes GHL custom values byte-for-byte; keys match `contract.ops_required`.
6. `variant`: "photo-free" unless the asset inventory has an owned, usable hero photo.

## Commands

```bash
python3 system/bin/sitegen.py validate system/clients/{slug}   # contract check, writes 07-qa/slots.json
python3 system/bin/sitegen.py all      system/clients/{slug}   # demo html + ghl html + SPEC + lovable + prompts + console
```

Outputs land in `05-render/`: `index.html` (demo mode: ops inlined, demo ribbon + noindex on), `ghl-page.html` (ops left as `{{custom_values.*}}` for HighLevel to resolve), `SPEC.md`, `lovable-prompt.md`, `ghl-custom-values.json`, `prompts/S0..S6 + PROTOCOL.md`.

## Extending

New template: new dir under `system/templates/` with `contract.json`, `themes/*.json`, `render.html` using the `{{slot:}}/{{ops:}}/{{theme:}}/{{media:}}` placeholder grammar and `BEGIN/END section:|repeat:|demo-only` markers. The renderer needs no changes. Every template MUST render acceptably in photo-free variant.
