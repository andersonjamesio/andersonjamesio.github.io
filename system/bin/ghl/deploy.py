#!/usr/bin/env python3
"""ghl deploy — A10: client build from site.json. Deterministic, idempotent, resumable.

Sequence (GHL-SYSTEM-DESIGN.md Part 4):
  1. sub-account from base snapshot     (SaaS Pro scopes)
  2. vertical overlay                    (custom fields + workflow copy deltas)
  3. media upload
  4. custom values from site.json ops
  5. calendar durations                  (left to overlay config)
  -> then the human steps: S0-S6 protocol, domain/phone/A2P, test lead.

Every created ID lands in <job>/ghl-config.json; re-running never duplicates.
A2P WARNING is printed first because registration takes days and speed-to-lead
is dead until it clears.

Usage: deploy.py <job_dir> [--snapshot SNAPSHOT_ID] [--location LOCATION_ID]
Env:   GHL_PIT or OAuth vars; GHL_COMPANY_ID; GHL_BASE_SNAPSHOT_ID (fallback).
"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from client import GHL

ROOT = Path(__file__).resolve().parents[2]

def arg(flag, default=None):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default

def main():
    job = Path(sys.argv[1]).resolve()
    site = json.loads((job / "04-model" / "site.json").read_text())
    row = json.loads((job / "00-intake" / "row.json").read_text())
    cfg_path = job / "ghl-config.json"
    cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {"steps": {}}
    save = lambda: cfg_path.write_text(json.dumps(cfg, indent=2))

    print("=" * 60)
    print("A2P 10DLC: start registration NOW if not already done.")
    print("Carrier approval takes days; SMS workflows (incl. speed-to-lead)")
    print("are dead until it clears. Do not leave this to handover.")
    print("=" * 60)

    # 1. sub-account
    location_id = arg("--location") or cfg.get("location_id")
    if not location_id:
        snapshot = arg("--snapshot") or os.environ.get("GHL_BASE_SNAPSHOT_ID")
        if not snapshot:
            sys.exit("no --location and no snapshot id (GHL_BASE_SNAPSHOT_ID) to create one from")
        agency = GHL(location_id="agency")
        location_id = agency.create_subaccount_from_snapshot(row, snapshot)
        cfg["location_id"] = location_id; cfg["steps"]["subaccount"] = "created"; save()
        print(f"1. sub-account created from snapshot: {location_id}")
    else:
        print(f"1. sub-account exists: {location_id}")
    ghl = GHL(location_id=location_id)

    # 2. vertical overlay — custom fields
    overlay_path = ROOT / "playbooks" / "overlays" / f"{row['category']}.json"
    fields = []
    if overlay_path.exists():
        fields = json.loads(overlay_path.read_text()).get("custom_fields", [])
    for spec in fields:
        fid, status = ghl.ensure_custom_field(spec)
        cfg["steps"][f"field:{spec['name']}"] = {"id": fid, "status": status}
    save()
    print(f"2. overlay: {len(fields)} custom fields ensured ({row['category']})")

    # 3. media
    for key, url in site.get("media", {}).items():
        if url.startswith("http") and f"media:{key}" not in cfg["steps"]:
            hosted = ghl.upload_media(url, f"{row['slug']}-{key}")
            cfg["steps"][f"media:{key}"] = hosted; save()
            print(f"3. media uploaded: {key} -> {hosted}")

    # 4. custom values (the same ops map the demo rendered — demo/delivery identity)
    for name, value in site["ops"].items():
        vid, status = ghl.ensure_custom_value(name, value)
        cfg["steps"][f"cv:{name}"] = {"id": vid, "status": status}
    save()
    print(f"4. custom values: {len(site['ops'])} ensured")

    print("\nAPI phase complete. Next (human):")
    print(f"  - Run the prompt protocol: {job / '05-render' / 'prompts' / 'PROTOCOL.md'}")
    print("  - Connect domain, phone; verify A2P status")
    print("  - Submit one test lead end to end")

if __name__ == "__main__":
    main()
