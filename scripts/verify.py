"""Verify both settings against a previously built or loaded image."""

import json
import os
from pathlib import Path
import subprocess
from probe import probe


def out(*args):
    return subprocess.check_output(args, text=True).strip()


def compose(*args):
    subprocess.run(["docker", "compose", *args], check=True)


image = out("docker", "image", "inspect", "-f", "{{.Id}}", "istidrak:trial")
sha = os.getenv("GITHUB_SHA") or out("git", "rev-parse", "HEAD")
if os.getenv("EXPECTED_IMAGE") and os.environ["EXPECTED_IMAGE"] != image:
    raise SystemExit("Loaded image does not match build")
rows = []
os.environ.setdefault("API_PORT", "8091")
try:
    for value in ["0.70", "0.50"]:
        os.environ["PRIORITY_THRESHOLD"] = value
        compose("up", "--no-build", "--force-recreate", "--wait", "--wait-timeout", "60", "api")
        container = out("docker", "compose", "ps", "-q", "api")
        assert out("docker", "inspect", "-f", "{{.Image}}", container) == image
        check = probe("http://127.0.0.1:" + os.environ["API_PORT"], float(value))
        rows.append(dict(commit=sha, image_id=image, setting=value, **check))
        print(json.dumps(rows[-1]))
    for key in ["model_version", "score"]:
        assert rows[0]["response"][key] == rows[1]["response"][key]
    assert [r["response"]["priority"] for r in rows] == ["normal", "high"]
    Path("evidence").mkdir(exist_ok=True)
    Path("evidence/compose.json").write_text(json.dumps(rows, indent=2) + "\n")
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            print(
                "### Compose evidence\n\n```json\n" + json.dumps(rows, indent=2) + "\n```",
                file=f,
            )
except Exception:
    compose("logs", "api")
    raise
finally:
    compose("down")
