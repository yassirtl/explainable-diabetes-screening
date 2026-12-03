"""Load KEY=VALUE pairs from the project's .env file into os.environ.

- Variables already set in the shell win (they are never overwritten).
- Empty values are ignored, so a blank template does nothing.
- Lines starting with # and blank lines are skipped; surrounding quotes are stripped.
The .env file holds secrets: it is listed in .gitignore and must never be shared.
"""
import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


def load_env(path=ENV_FILE):
    path = Path(path)
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if key and value and key not in os.environ:
            os.environ[key] = value
