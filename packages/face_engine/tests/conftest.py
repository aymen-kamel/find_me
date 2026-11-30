"""Fixtures : moteur sur CPU et GPU, paires de visages LFW (téléchargées, jamais commitées)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
import pytest

from face_engine.engine import AuraFaceEngine, models_dir
from face_engine.runtime import cuda_available
from face_engine.types import Image

DEVICES = ["cpu", "cuda"]


def _require_models() -> Path:
    root = models_dir()
    missing = [
        p
        for p in (
            root / "yunet" / "face_detection_yunet_2023mar.onnx",
            root / "auraface-v1" / "glintr100.onnx",
        )
        if not p.is_file()
    ]
    if missing:
        pytest.fail(f"modèles manquants ({', '.join(map(str, missing))}) : lancez `make models`")
    return root


_engines: dict[str, AuraFaceEngine] = {}


@pytest.fixture(scope="session", params=DEVICES)
def engine(request: pytest.FixtureRequest) -> Iterator[AuraFaceEngine]:
    device: str = request.param
    if device == "cuda" and not cuda_available():
        pytest.skip("pas de GPU CUDA sur cette machine")
    if device not in _engines:
        try:
            _engines[device] = AuraFaceEngine(_require_models(), device=device)  # type: ignore[arg-type]
        except RuntimeError as exc:
            # onnxruntime-gpu annonce CUDA même sans GPU ni bibliothèques CUDA (CI) : on vérifie
            # en créant réellement la session.
            pytest.skip(f"GPU CUDA inutilisable : {exc}")
    yield _engines[device]


@pytest.fixture(scope="session")
def cpu_engine() -> AuraFaceEngine:
    if "cpu" not in _engines:
        _engines["cpu"] = AuraFaceEngine(_require_models(), device="cpu")
    return _engines["cpu"]


@dataclass(frozen=True)
class FacePair:
    a: Image
    b: Image
    same: bool


def _to_bgr(rgb: np.ndarray) -> Image:
    arr = np.asarray(rgb, dtype=np.float32)
    if arr.max() <= 1.0:
        arr = arr * 255.0
    return cv2.cvtColor(arr.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)


@pytest.fixture(scope="session")
def lfw_pairs() -> list[FacePair]:
    """10 paires « même personne » + 10 « personnes différentes » du jeu de test LFW."""
    from sklearn.datasets import fetch_lfw_pairs

    data = fetch_lfw_pairs(subset="test", color=True, resize=1.0, slice_=None)
    same_idx = np.flatnonzero(data.target == 1)[:10]
    diff_idx = np.flatnonzero(data.target == 0)[:10]
    return [
        FacePair(_to_bgr(data.pairs[i, 0]), _to_bgr(data.pairs[i, 1]), bool(data.target[i]))
        for i in np.concatenate([same_idx, diff_idx])
    ]
