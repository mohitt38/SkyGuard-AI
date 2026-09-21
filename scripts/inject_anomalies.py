"""Inject labelled synthetic anomalies into the clean series."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_skyguard_config, resolve_path  # noqa: E402
from app.core.logging import setup_logging  # noqa: E402
from app.services.csv_io import load_observation_frame, write_observation_frame  # noqa: E402
from app.services.injection import inject_anomalies  # noqa: E402
from app.services.synthetic import generate_clean_frame  # noqa: E402


def main() -> None:
    setup_logging()
    parser = argparse.ArgumentParser(description="Inject synthetic anomalies")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    cfg = get_skyguard_config()
    seed = args.seed if args.seed is not None else cfg.seed
    clean_path = resolve_path(cfg.paths.clean_csv)
    if clean_path.exists():
        clean = load_observation_frame(clean_path, coerce_numbers=True)
    else:
        clean = generate_clean_frame(cfg, seed=seed)
        write_observation_frame(clean_path, clean)
        print(f"Generated missing clean file at {clean_path}")
    injected, labels = inject_anomalies(clean, cfg, seed=seed)
    sample_path = resolve_path(cfg.paths.sample_csv)
    labels_path = resolve_path(cfg.paths.labels_csv)
    write_observation_frame(sample_path, injected)
    write_observation_frame(labels_path, labels)
    print(f"Wrote {len(injected)} synthetic injected rows to {sample_path}")
    print(f"Wrote {len(labels)} labels to {labels_path}")
    print("These files are synthetic. They are not real AWS or IMD observations.")


if __name__ == "__main__":
    main()
