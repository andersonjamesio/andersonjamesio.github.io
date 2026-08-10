---
name: ghl-deploy
description: A10 Implementer — deploys a won client into HighLevel from site.json. OAuth2/PIT on API v2 (V1 keys are dead), idempotent create-if-not-exists, resumable via ghl-config.json. Creates the sub-account from the base snapshot (SaaS Pro), applies the vertical overlay, uploads media, injects custom values. Use on "deploy the client", "build the sub-account", "push to GHL". Replaces the retired ghl-pipeline-deployer (V1 auth).
---

# ghl-deploy

The API phase of delivery. The same `ops` map the demo rendered inline becomes GHL custom values byte-for-byte — the demo/delivery identity depends on this skill never transforming values.

## Preconditions

- `.env`/environment: `GHL_PIT` (preferred, Private Integration token) or OAuth set (`GHL_ACCESS_TOKEN`, `GHL_REFRESH_TOKEN`, `GHL_CLIENT_ID`, `GHL_CLIENT_SECRET`); `GHL_COMPANY_ID`; `GHL_BASE_SNAPSHOT_ID`. Never log credential values.
- Job passed QA and the deal is `Won` in the agency pipeline.
- **A2P 10DLC registration started.** The deploy script prints this warning first for a reason: carrier approval takes days, and speed-to-lead — the highest-value automation we ship — is dead until it clears. Starting A2P at handover means handing over a broken flagship feature.

## Run

```bash
python3 system/bin/ghl/deploy.py system/clients/{slug}                      # create sub-account from GHL_BASE_SNAPSHOT_ID
python3 system/bin/ghl/deploy.py system/clients/{slug} --location LOC_ID    # resume into existing sub-account
```

Steps: sub-account from snapshot → overlay custom fields (`system/playbooks/overlays/{category}.json`) → media upload → custom values. Every created ID lands in `{job}/ghl-config.json`; re-running skips what exists. A partial failure is resumable, never duplicating.

## After the API phase (human steps, in order)

1. Operator runs the S0-S6 protocol (`05-render/prompts/PROTOCOL.md`) to adapt the snapshot's template page in AI Studio.
2. Domain connect, phone purchase, A2P verification.
3. One test lead end to end: form → pipeline stage → speed-to-lead SMS → calendar.
4. Handover walkthrough; client gets the custom-values screen tour ("one screen updates your whole site").

## Extending the base snapshot

The snapshot itself is built in the GHL UI (pipelines, workflows, calendars per `docs/GHL-SYSTEM-DESIGN.md` Part 2) and re-snapshotted; overlays stay as API deltas so verticals never drift from base. Never fork the base snapshot per vertical.
