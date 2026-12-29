"""Starts the whole dish-recogniser demo on this computer with one command:

  python demo.py

1. Local Supabase (Docker must be running): database, auth, storage, and the Edge
   Functions served with kamu/supabase/functions/.env.local (Gemini key, model secret).
   A local demo owner (demo.owner@kamu.local) with one restaurant is created if missing.
2. The dish model service on http://127.0.0.1:8000 (dish_recogniser/models must exist).
3. The owner portal on http://localhost:3001 and the customer site on http://localhost:3000,
   both pointed at the LOCAL Supabase (the live keys in .env.local are not used).

Ctrl+C stops the service and the two apps. Local Supabase keeps running;
stop it with `supabase stop` in kamu/.

Needs the Supabase CLI: on PATH as `supabase`, or set SUPABASE_CLI to its full path.
"""

from __future__ import annotations

import json
import os
import secrets
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FUNCTIONS_ENV = ROOT / "kamu/supabase/functions/.env.local"
PYTHON = ROOT / "dish_recogniser/.venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
SERVICE_PORT = 8000


def supabase_cli() -> str:
    cli = os.environ.get("SUPABASE_CLI") or shutil.which("supabase")
    if not cli:
        sys.exit("Supabase CLI not found. Install it, or set SUPABASE_CLI to supabase.exe's full path.")
    return cli


def service_secret() -> str:
    """The shared secret between the Edge Function and the model service, kept
    in the functions' git-ignored env file (created on first run)."""
    lines = FUNCTIONS_ENV.read_text().splitlines() if FUNCTIONS_ENV.exists() else []
    values = dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))
    wanted = {
        "DISH_SERVICE_SECRET": values.get("DISH_SERVICE_SECRET") or secrets.token_urlsafe(32),
        # From inside Docker, the Edge Function reaches this computer via host.docker.internal.
        "DISH_SERVICE_URL": f"http://host.docker.internal:{SERVICE_PORT}",
    }
    # Other lines (the Gemini key, comments) are kept as they are.
    kept = [line for line in lines if line.split("=", 1)[0] not in wanted]
    FUNCTIONS_ENV.write_text("\n".join(kept + [f"{k}={v}" for k, v in wanted.items()]) + "\n")
    return wanted["DISH_SERVICE_SECRET"]


def wait_for(url: str, seconds: int) -> bool:
    for _ in range(seconds):
        try:
            with urllib.request.urlopen(url, timeout=2):
                return True
        except Exception:
            time.sleep(1)
    return False


def main() -> None:
    cli = supabase_cli()
    if not (ROOT / "dish_recogniser/models/dish_model.onnx").exists():
        sys.exit("No trained model in dish_recogniser/models (see dish_recogniser/README.md).")

    secret = service_secret()
    print("Starting local Supabase (first start can take a few minutes)...")
    subprocess.run([cli, "start"], cwd=ROOT / "kamu", check=True)
    status = json.loads(subprocess.run([cli, "status", "-o", "json"], cwd=ROOT / "kamu",
                                       capture_output=True, text=True, check=True).stdout)
    # A local demo owner with an approved account and one restaurant (local stack only).
    sys.path.insert(0, str(ROOT / "dish_recogniser/tests"))
    from e2e_local import EMAIL, PASSWORD, demo_owner
    demo_owner(status["API_URL"], status["ANON_KEY"], status["SERVICE_ROLE_KEY"])

    local_env = {
        "NEXT_PUBLIC_SUPABASE_URL": status["API_URL"],
        "NEXT_PUBLIC_SUPABASE_ANON_KEY": status["ANON_KEY"],
    }

    children: list[subprocess.Popen] = []
    try:
        children.append(subprocess.Popen(
            [str(PYTHON), "-m", "uvicorn", "main:create_app", "--factory", "--app-dir", "dish_recogniser/service",
             "--host", "0.0.0.0", "--port", str(SERVICE_PORT)],
            cwd=ROOT, env={**os.environ, "DISH_SERVICE_SECRET": secret, "MODEL_DIR": str(ROOT / "dish_recogniser/models")}))
        if not wait_for(f"http://127.0.0.1:{SERVICE_PORT}/health", 60):
            sys.exit("The model service didn't start.")

        # `supabase start` alone doesn't pass functions/.env.local to the Edge Functions; serve does.
        children.append(subprocess.Popen([cli, "functions", "serve", "--env-file", str(FUNCTIONS_ENV)], cwd=ROOT / "kamu"))

        npm = "npm.cmd" if os.name == "nt" else "npm"
        # Process env beats .env.local in Next.js, so the apps use local Supabase.
        for app in ("kamu_restaurants", "kamu"):
            children.append(subprocess.Popen([npm, "run", "dev"], cwd=ROOT / app, env={**os.environ, **local_env}))

        wait_for("http://localhost:3001", 120)
        print("\nReady:")
        print(f"  Owner portal   http://localhost:3001  (sign in as {EMAIL} / {PASSWORD}, open the menu, upload a dish photo)")
        print("  Customer site  http://localhost:3000")
        print(f"  Model service  http://127.0.0.1:{SERVICE_PORT}/health")
        print(f"  Emails (sign-in links)  {status.get('INBUCKET_URL') or status.get('MAILPIT_URL') or 'see supabase status'}")
        print("Ctrl+C to stop.\n")
        while all(c.poll() is None for c in children):
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        for c in children:
            if c.poll() is None:
                if os.name == "nt":  # npm starts child processes; stop the whole tree
                    subprocess.run(["taskkill", "/T", "/F", "/PID", str(c.pid)], capture_output=True)
                else:
                    c.send_signal(signal.SIGINT)
        print("Stopped the model service and the apps. Local Supabase is still running (`supabase stop` in kamu/).")


if __name__ == "__main__":
    main()
