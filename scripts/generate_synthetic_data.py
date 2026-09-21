"""Generate a labelled-as-synthetic clean AWS-like series."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_skyguard_config, resolve_path  # noqa: E402
from app.core.logging import setup_logging  # noqa: E402
from app.services.csv_io import write_observation_frame  # noqa: E402
from app.services.synthetic import generate_clean_frame  # noqa: E402


def main() -> None:
    setup_logging()
    parser = argparse.ArgumentParser(description="Generate synthetic clean AWS-like CSV")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    cfg = get_skyguard_config()
    seed = args.seed if args.seed is not None else cfg.seed
    frame = generate_clean_frame(cfg, seed=seed)
    path = resolve_path(cfg.paths.clean_csv)
    write_observation_frame(path, frame)
    print(f"Wrote {len(frame)} synthetic clean rows to {path}")
    print("These rows are synthetic. They are not real AWS or IMD observations.")


if __name__ == "__main__":
    main()
