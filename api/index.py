"""Vercel Python entry that exposes the FastAPI app on the same origin."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
if str(ROOT / "backend") not in sys.path:
    sys.path.insert(0, str(ROOT / "backend"))

os.environ.setdefault("SKYGUARD_RELEASE_DIR", "data/release")
os.environ.setdefault("SKYGUARD_DATABASE_URL", "sqlite:////tmp/skyguard.sqlite")
os.environ.setdefault(
    "SKYGUARD_CORS_ORIGINS",
    ",".join(
        [
            "https://skyguardai-live.vercel.app",
            "https://skyguardai-live-mohit-personal1.vercel.app",
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    ),
)

from app.main import app  # noqa: E402
