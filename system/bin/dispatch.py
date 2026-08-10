#!/usr/bin/env python3
"""dispatch — A0 Watcher core: normalize sheet rows, diff against per-job state,
claim new work with a lease.

The Google Drive MCP read happens in-session (Claude reads the sheet and saves
CSV); this script owns everything deterministic after that:

Usage:
  dispatch.py claim  <sheet.csv>          # normalize + diff + claim (prints claimed slugs)
  dispatch.py status                       # list all jobs and states
  dispatch.py release <slug> <state>       # move a job to done/failed/parked/needs_input

State: one file per job at system/state/jobs/{slug}.json — parallel jobs never
contend on a shared file. A claim writes state BEFORE dispatch so a crashed job
is never silently reprocessed; leases expire after LEASE_HOURS.
"""
import csv, hashlib, json, re, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOBS = ROOT / "state" / "jobs"
LEASE_HOURS = 6
REQUIRED = ("business_name", "category", "city")

def slugify(*parts):
    s = "-".join(p.lower() for p in parts if p)
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s)).strip("-")

def normalize(row: dict) -> dict:
    g = lambda *names: next((row[n].strip() for n in names if row.get(n, "").strip()), "")
    r = {
        "business_name": g("business_name", "Business Name", "name", "Business"),
        "category":      g("category", "Category", "type", "Industry").lower(),
        "city":          g("city", "City"),
        "state":         g("state", "State", "region"),
        "website":       g("website", "Website", "url") or None,
        "phone":         g("phone", "Phone", "Business Phone") or None,
        "email":         g("email", "Email", "Business Email") or None,
        "contact_name":  g("contact_name", "Contact", "Owner", "Contact First Name") or None,
        "notes":         g("notes", "Notes", "needs"),
        "needs":         [x.strip() for x in g("needs", "Needs").split(",") if x.strip()],
    }
    r["slug"] = slugify(r["business_name"], r["city"])
    r["row_hash"] = hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest()[:16]
    return r

def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")

def claim(csv_path):
    JOBS.mkdir(parents=True, exist_ok=True)
    claimed, skipped = [], 0
    for raw in csv.DictReader(open(csv_path, newline="", encoding="utf-8-sig")):
        row = normalize(raw)
        if not row["slug"]:
            continue
        missing = [k for k in REQUIRED if not row[k]]
        state_f = JOBS / f"{row['slug']}.json"
        if state_f.exists():
            st = json.loads(state_f.read_text())
            if st.get("row_hash") == row["row_hash"]:
                skipped += 1; continue                       # unchanged: never reprocess
            if st.get("state") == "claimed":                 # live lease?
                age = (datetime.datetime.now(datetime.timezone.utc)
                       - datetime.datetime.fromisoformat(st["claimed_at"])).total_seconds()/3600
                if age < LEASE_HOURS:
                    skipped += 1; continue
        state = "needs_input" if missing else "claimed"
        state_f.write_text(json.dumps({
            "slug": row["slug"], "row_hash": row["row_hash"], "state": state,
            "claimed_at": now(), "retries": 0,
            "missing": missing, "row": row}, indent=2))
        job_dir = ROOT / "clients" / row["slug"] / "00-intake"
        job_dir.mkdir(parents=True, exist_ok=True)
        (job_dir / "row.json").write_text(json.dumps(row, indent=2))
        if state == "claimed":
            claimed.append(row["slug"])
        print(f"{state:12} {row['slug']}" + (f"  (missing: {','.join(missing)})" if missing else ""))
    print(f"\nclaimed {len(claimed)}, skipped {skipped} unchanged/leased")
    return claimed

def status():
    for f in sorted(JOBS.glob("*.json")):
        st = json.loads(f.read_text())
        print(f"{st['state']:12} {st['slug']}  (hash {st['row_hash']}, {st.get('claimed_at','')})")

def release(slug, state):
    f = JOBS / f"{slug}.json"
    st = json.loads(f.read_text())
    st["state"] = state; st["released_at"] = now()
    if state == "failed": st["retries"] = st.get("retries", 0) + 1
    f.write_text(json.dumps(st, indent=2))
    print(f"{slug} -> {state}")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "claim": claim(sys.argv[2])
    elif cmd == "status": status()
    elif cmd == "release": release(sys.argv[2], sys.argv[3])
    else: print(__doc__)
