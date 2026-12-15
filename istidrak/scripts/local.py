"""Collect local HTTP evidence in separate processes, without Docker."""

import subprocess
import time
import json
from pathlib import Path
import os
import sys
from urllib.error import URLError
from probe import probe

port = os.getenv("API_PORT", "8091")
rows = []
for cut in ("0.70", "0.50"):
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            port,
            "--log-level",
            "warning",
        ],
        env={**os.environ, "PRIORITY_THRESHOLD": cut},
    )
    try:
        for _ in range(80):
            if proc.poll() is not None:
                raise RuntimeError("Uvicorn stopped. Check the selected port.")
            try:
                row = probe("http://127.0.0.1:" + port, float(cut))
                rows.append(row)
                print(row)
                break
            except URLError:
                time.sleep(0.15)
        else:
            raise TimeoutError("API did not start")
    finally:
        proc.terminate()
        proc.wait(timeout=10)
assert rows[0]["response"]["score"] == rows[1]["response"]["score"]
Path("evidence").mkdir(exist_ok=True)
Path("evidence/local-http.json").write_text(json.dumps(rows, indent=2) + "\n")
