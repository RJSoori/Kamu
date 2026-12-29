"""End-to-end check of recognise-dish against the LOCAL Supabase stack only.

Signs in as a local demo owner, uploads each photo to their storage folder,
calls the Edge Function and prints its reply plus the logged row. Run it
once per setup (model on / model off / model and Gemini off), with
`supabase functions serve --env-file <file>` running in kamu/.

  python dish_recogniser/tests/e2e_local.py photo1.jpg photo2.jpg ...

Refuses to run against anything but 127.0.0.1. Uses only the standard library.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EMAIL, PASSWORD = "demo.owner@kamu.local", "demo-owner-password"
RESTAURANT_ID = "d9000000-0000-4000-8000-000000000001"


def local_status() -> dict:
    cli = os.environ.get("SUPABASE_CLI") or shutil.which("supabase") or sys.exit("Set SUPABASE_CLI")
    status = json.loads(subprocess.run([cli, "status", "-o", "json"], cwd=ROOT / "kamu",
                                       capture_output=True, text=True, check=True).stdout)
    if not status["API_URL"].startswith("http://127.0.0.1"):
        sys.exit("Not a local stack; refusing.")
    return status


def call(method: str, url: str, key: str, token: str | None = None, body=None, headers=None):
    data = body if isinstance(body, bytes) else (json.dumps(body).encode() if body is not None else None)
    h = {"apikey": key, "Authorization": f"Bearer {token or key}", **(headers or {})}
    if data is not None and "Content-Type" not in h:
        h["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(request, timeout=90) as r:
            text = r.read().decode()
            return r.status, json.loads(text) if text else None
    except urllib.error.HTTPError as err:
        text = err.read().decode()
        try:
            return err.code, json.loads(text)
        except json.JSONDecodeError:
            return err.code, text


def demo_owner(api: str, anon: str, service: str) -> tuple[str, str]:
    """Creates (once) an approved local owner with one restaurant; returns (user id, access token)."""
    call("POST", f"{api}/auth/v1/admin/users", service, body={"email": EMAIL, "password": PASSWORD, "email_confirm": True})
    status, session = call("POST", f"{api}/auth/v1/token?grant_type=password", anon, body={"email": EMAIL, "password": PASSWORD})
    assert status == 200, session
    uid = session["user"]["id"]
    upsert = {"Prefer": "resolution=merge-duplicates"}
    call("POST", f"{api}/rest/v1/restaurant_owners", service, body={"id": uid, "email": EMAIL, "status": "approved"}, headers=upsert)
    call("POST", f"{api}/rest/v1/restaurants", service, headers=upsert, body={
        "id": RESTAURANT_ID, "name": "Demo Owner's Kitchen", "area": "Colombo 03", "owner_id": uid,
        "cuisine_type": ["Sri Lankan"], "price_range": "$$", "is_published": True})
    return uid, session["access_token"]


def main() -> None:
    status = local_status()
    api, anon, service = status["API_URL"], status["ANON_KEY"], status["SERVICE_ROLE_KEY"]
    uid, token = demo_owner(api, anon, service)
    types = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}

    for photo in map(Path, sys.argv[1:]):
        ext = ".jpg" if photo.suffix.lower() == ".jpeg" else photo.suffix.lower()
        path = f"owners/{uid}/{uuid.uuid4()}{ext}"
        up_status, up = call("POST", f"{api}/storage/v1/object/restaurant-photos/{path}", anon, token,
                             body=photo.read_bytes(), headers={"Content-Type": types[ext]})
        assert up_status == 200, up
        fn_status, reply = call("POST", f"{api}/functions/v1/recognise-dish", anon, token,
                                body={"restaurant_id": RESTAURANT_ID, "photo_path": path})
        log = None
        if isinstance(reply, dict) and reply.get("prediction_id"):
            _, rows = call("GET", f"{api}/rest/v1/dish_predictions?id=eq.{reply['prediction_id']}&select=*", anon, token)
            log = rows[0] if rows else None
        print(json.dumps({"photo": photo.name, "status": fn_status, "reply": reply, "log": log}, ensure_ascii=False))


if __name__ == "__main__":
    main()
