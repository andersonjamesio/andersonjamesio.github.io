# Website Agent System

Sheet row in → qualified, researched, StoryBrand-written, QA-gated demo site out → outreach → GHL delivery. Design rationale lives in `../docs/` (strategy v4, prompt protocol, GHL system design); this directory is the working system.

## Layout

```
bin/            sitegen.py (model → all renders) · qa_gates.py · dispatch.py
                shots.js (viewport screenshots) · ghl/client.py + deploy.py
schemas/        data contracts for every pipeline handoff
templates/      trades-v1/ — contract.json, themes/, render.html
prompt-rules/   00-07 — design skills distilled into checkable imperatives
playbooks/      {category}.json research cache · overlays/{category}.json GHL deltas
state/jobs/     one file per job: claim lease, row hash, status
clients/        one folder per job (see summit-plumbing-denver, worked example)
examples/       sample-sheet.csv
```

## One job by hand (what the agents automate)

```bash
cd system
python3 bin/dispatch.py claim examples/sample-sheet.csv     # A0: normalize, diff, claim
# A1: lead-qualifier skill  -> 00-intake/qualification.json
# A2: pipeline-researcher   -> 01-research/brief.json (+ playbook)
# A3: pipeline-messaging    -> 02-messaging/copy.json + hooks.json
# A4+A6: pipeline-composer  -> 04-model/site.json
python3 bin/sitegen.py all clients/{slug}                   # every render target
python3 bin/qa_gates.py clients/{slug}                      # deterministic gates
NODE_PATH=/opt/node22/lib/node_modules node bin/shots.js clients/{slug}
# A7: pipeline-qa judges the screenshots -> 07-qa/verdict.json
# A8: publish 05-render/index.html, write manifest demo_url
# A9: draft outreach from hooks.json — HUMAN releases the send
# Won -> python3 bin/ghl/deploy.py clients/{slug}           # A10 API phase
# then the operator runs 05-render/prompts/PROTOCOL.md in AI Studio (S0-S6)
```

## The invariant that makes this work

`site.json` is the single source of truth. `index.html` (demo), `ghl-page.html`, the S0–S6 prompts, the Lovable prompt, SPEC.md, and the custom-values payload are all deterministic renders of it. **Never edit a render; edit the model (or template/theme/rules) and re-run sitegen.** The demo and the delivered site stay identical by construction.

## Scheduling A0 (Claude Code Remote)

Create a Routine, hourly on an off-minute, fresh session per fire:

> Prompt: "You are the A0 Watcher. Read the lead sheet from Google Drive, save it as CSV to system/examples/current-sheet.csv, run `python3 system/bin/dispatch.py claim` on it, then for each claimed slug run the pipeline agents in order (lead-qualifier, pipeline-researcher, pipeline-messaging, pipeline-composer, then sitegen + qa + shots + pipeline-qa). Cap 4 concurrent jobs. Commit and push results to the working branch. Never send outreach — draft only."

## Credentials

Copy `.env.example`; never commit real values. GHL uses API v2 with a Private Integration token (`GHL_PIT`) or OAuth2 — V1 API keys are dead and unsupported.

## Adding a template or vertical

Template: new `templates/{id}/` (contract + themes + render.html with the placeholder grammar); the renderer needs no code changes; must pass photo-free. Vertical: `playbooks/{category}.json` (deep-research category mode) + `playbooks/overlays/{category}.json` (custom fields + workflow copy).
