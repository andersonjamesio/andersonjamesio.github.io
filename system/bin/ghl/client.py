#!/usr/bin/env python3
"""GHL API v2 client. Stdlib only.

Auth, in order of preference:
  1. GHL_PIT            — Private Integration token (agency internal use; simplest)
  2. GHL_ACCESS_TOKEN   — OAuth2 access token (+ GHL_REFRESH_TOKEN, GHL_CLIENT_ID,
                          GHL_CLIENT_SECRET for automatic refresh)

V1 API keys are dead (end of support 2025-12-31) and are deliberately not supported.

Rate limits: 100 req / 10 s burst per resource. The client spaces requests and
retries once on 429 using the X-RateLimit headers.
"""
import json, os, time, urllib.request, urllib.parse, urllib.error

BASE = "https://services.leadconnectorhq.com"
API_VERSION = "2021-07-28"
MIN_INTERVAL = 0.12          # ~83 req/10s, safely under the 100 burst ceiling

class GHLError(RuntimeError):
    pass

class GHL:
    def __init__(self, location_id=None):
        self.location_id = location_id or os.environ.get("GHL_LOCATION_ID")
        self.pit = os.environ.get("GHL_PIT")
        self.access = os.environ.get("GHL_ACCESS_TOKEN")
        if not (self.pit or self.access):
            raise GHLError("set GHL_PIT (private integration token) or GHL_ACCESS_TOKEN")
        self._last = 0.0

    # ---------------- transport
    def _headers(self):
        return {"Authorization": f"Bearer {self.pit or self.access}",
                "Version": API_VERSION, "Content-Type": "application/json",
                "Accept": "application/json"}

    def _refresh(self):
        cid, secret = os.environ.get("GHL_CLIENT_ID"), os.environ.get("GHL_CLIENT_SECRET")
        rt = os.environ.get("GHL_REFRESH_TOKEN")
        if not (cid and secret and rt):
            raise GHLError("401 and no refresh credentials (GHL_CLIENT_ID/SECRET/REFRESH_TOKEN)")
        body = urllib.parse.urlencode({"client_id": cid, "client_secret": secret,
                                       "grant_type": "refresh_token", "refresh_token": rt}).encode()
        req = urllib.request.Request(f"{BASE}/oauth/token", data=body,
                                     headers={"Content-Type": "application/x-www-form-urlencoded"})
        with urllib.request.urlopen(req) as r:
            tok = json.load(r)
        self.access = tok["access_token"]
        os.environ["GHL_ACCESS_TOKEN"] = self.access
        if tok.get("refresh_token"):
            os.environ["GHL_REFRESH_TOKEN"] = tok["refresh_token"]

    def call(self, method, path, body=None, params=None, _retried=False):
        wait = MIN_INTERVAL - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)
        url = BASE + path + (("?" + urllib.parse.urlencode(params)) if params else "")
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers=self._headers())
        try:
            with urllib.request.urlopen(req) as r:
                self._last = time.time()
                raw = r.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            self._last = time.time()
            if e.code == 401 and not self.pit and not _retried:
                self._refresh()
                return self.call(method, path, body, params, _retried=True)
            if e.code == 429 and not _retried:
                time.sleep(float(e.headers.get("X-RateLimit-Interval-Milliseconds", 10000)) / 1000)
                return self.call(method, path, body, params, _retried=True)
            raise GHLError(f"{method} {path} -> {e.code}: {e.read().decode()[:400]}") from None

    def get(self, path, **params):     return self.call("GET", path, params=params or None)
    def post(self, path, body):        return self.call("POST", path, body=body)
    def put(self, path, body):         return self.call("PUT", path, body=body)

    # ---------------- idempotent ensure helpers (create-if-not-exists, log IDs)
    def ensure_custom_value(self, name, value):
        loc = self.location_id
        existing = self.get(f"/locations/{loc}/customValues").get("customValues", [])
        match = next((cv for cv in existing if cv["name"] == name), None)
        if match:
            if match.get("value") != value:
                self.put(f"/locations/{loc}/customValues/{match['id']}", {"name": name, "value": value})
                return match["id"], "updated"
            return match["id"], "unchanged"
        made = self.post(f"/locations/{loc}/customValues", {"name": name, "value": value})
        return made.get("customValue", made).get("id"), "created"

    def ensure_custom_field(self, spec):
        loc = self.location_id
        existing = self.get(f"/locations/{loc}/customFields").get("customFields", [])
        match = next((f for f in existing if f["name"] == spec["name"]), None)
        if match:
            return match["id"], "exists"
        made = self.post(f"/locations/{loc}/customFields", spec)
        return made.get("customField", made).get("id"), "created"

    def create_subaccount_from_snapshot(self, business, snapshot_id):
        """SaaS Pro: location.write + snapshots.write. Snapshot loads on creation."""
        body = {"name": business["business_name"],
                "companyId": os.environ.get("GHL_COMPANY_ID"),
                "snapshotId": snapshot_id,
                "address": business.get("address", ""), "city": business.get("city", ""),
                "state": business.get("state", ""), "country": "US",
                "phone": business.get("phone") or "", "website": business.get("website") or ""}
        made = self.post("/locations/", body)
        return made.get("location", made).get("id")

    def upload_media(self, file_url, name):
        made = self.post("/medias/upload-file",
                         {"fileUrl": file_url, "name": name, "locationId": self.location_id})
        return made.get("url") or made.get("fileUrl")
