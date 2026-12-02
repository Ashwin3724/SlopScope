#!/usr/bin/env python3
"""Launch SlopScope locally."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
REQ = ROOT / "requirements.txt"


def ensure_venv() -> Path:
    if sys.platform == "win32":
        py = VENV / "Scripts" / "python.exe"
    else:
        py = VENV / "bin" / "python"
    if not py.exists():
        print("Creating virtual environment…")
        subprocess.check_call([sys.executable, "-m", "venv", str(VENV)])
        print("Installing dependencies…")
        subprocess.check_call([str(py), "-m", "pip", "install", "--upgrade", "pip"])
        subprocess.check_call([str(py), "-m", "pip", "install", "-r", str(REQ)])
    return py


def main() -> None:
    py = ensure_venv()
    port = os.environ.get("PORT", "8040")
    print(f"Starting SlopScope on http://127.0.0.1:{port}")
    os.chdir(ROOT)
    os.execv(
        str(py),
        [str(py), "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", port],
    )


if __name__ == "__main__":
    main()
