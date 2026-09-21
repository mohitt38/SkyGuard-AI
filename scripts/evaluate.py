"""Run labelled synthetic evaluation and write timestamped JSON."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.evaluation import run_evaluation  # noqa: E402


def main() -> None:
    payload = run_evaluation()
    print(json.dumps(payload["metrics"], indent=2))
    print("Full report written under artifacts/evaluation/")


if __name__ == "__main__":
    main()
