"""Reproduce the binary detector comparison in the conference paper."""

from __future__ import annotations

import json
import os
import sys
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
os.environ.setdefault("SKYGUARD_RELEASE_DIR", "data/release")

from app.core.config import get_skyguard_config  # noqa: E402
from app.ml.persist import load_model  # noqa: E402
from app.services import evaluation  # noqa: E402
from app.services.detection import ensemble  # noqa: E402
from app.services.detection.types import LayerResult  # noqa: E402

LAYERS = ("rules", "statistical", "physical", "multivariate", "spatial", "seasonal", "ml")


def main() -> None:
    model = load_model()
    if model is None:
        raise SystemExit("The comparison requires the bundled Isolation Forest model.")
    variants = {
        "rules_only": {"rules"},
        "rules_and_statistics": {"rules", "statistical"},
        "full_system": set(LAYERS),
    }
    results = {"model_version": model.metadata.get("version")}
    paths = get_skyguard_config().paths
    old_eval_dir = paths.eval_dir
    try:
        with TemporaryDirectory(prefix="skyguard-comparison-") as directory:
            for variant, active in variants.items():
                paths.eval_dir = str(Path(directory) / variant)
                with ExitStack() as stack:
                    for layer in LAYERS:
                        if layer not in active:
                            inactive = LayerResult(name=layer, fired=False, score=0, anomaly_type=None)
                            stack.enter_context(
                                patch.object(ensemble, "detect_" + layer, return_value=inactive)
                            )
                    report = evaluation.run_evaluation()
                metrics = report["metrics"]
                results[variant] = {
                    "dataset_id": report["dataset_id"],
                    "all_rows": metrics["row_level_all_labelled_rows"],
                    "event_level": metrics["event_level"],
                }
    finally:
        paths.eval_dir = old_eval_dir
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
