"""Resolve the repository root so scripts work from any cwd."""

from __future__ import annotations

from pathlib import Path


def project_root() -> Path:
    here = Path(__file__).resolve()
    for candidate in here.parents:
        if (candidate / "config" / "skyguard.yaml").exists() and (candidate / "backend").exists():
            return candidate
        if (candidate / "pyproject.toml").exists() and (candidate / "backend").exists():
            return candidate
    return Path.cwd()


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path
