"""Seuils de similarité lus dans config/thresholds.yaml (jamais codés en dur)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml

THRESHOLDS_PATH = Path(
    os.environ.get(
        "FACE_ENGINE_THRESHOLDS",
        Path(__file__).resolve().parents[4] / "config" / "thresholds.yaml",
    )
)


@dataclass(frozen=True)
class Thresholds:
    t_high: float  # au-dessus : « Tes photos » (sûr)
    t_low: float  # entre t_low et t_high : « C'est peut-être toi »
    provisional: bool
    source: str

    def __post_init__(self) -> None:
        if not -1.0 <= self.t_low <= self.t_high <= 1.0:
            raise ValueError(f"seuils incohérents : t_low={self.t_low}, t_high={self.t_high}")


def load_thresholds(model_version: str, path: Path | None = None) -> Thresholds:
    file = path or THRESHOLDS_PATH
    if not file.is_file():
        raise FileNotFoundError(f"{file} introuvable (benchmark/calibrate_lfw.py --write)")
    data = yaml.safe_load(file.read_text(encoding="utf-8")) or {}
    if model_version not in data:
        raise KeyError(f"aucun seuil pour le modèle {model_version!r} dans {file}")
    entry = data[model_version]
    return Thresholds(
        t_high=float(entry["t_high"]),
        t_low=float(entry["t_low"]),
        provisional=bool(entry.get("provisional", False)),
        source=str(entry.get("source", "")),
    )
