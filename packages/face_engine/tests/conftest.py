"""Fixtures : moteur sur CPU et GPU, paires de visages LFW (téléchargées, jamais commitées)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import cv2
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


def lfw_root() -> Path:
    """Dossier LFW de scikit-learn ; le télécharge (≈ 240 Mo) au premier lancement.

    Les images sont lues une par une : `fetch_lfw_people` chargerait tout en mémoire (plusieurs Go).
    """
    from sklearn.datasets import fetch_lfw_pairs, get_data_home

    root = Path(get_data_home()) / "lfw_home"
    if not (root / "lfw_funneled").is_dir() or not (root / "pairsDevTest.txt").is_file():
        fetch_lfw_pairs(subset="test", resize=0.05)  # télécharge ; tableaux minuscules
    return root


class LfwPeople:
    """Accès paresseux aux photos LFW par nom (`Colin_Powell`)."""

    def __init__(self, root: Path) -> None:
        self.dir = root / "lfw_funneled"
        self._cache: dict[str, list[Image]] = {}

    def __getitem__(self, name: str) -> list[Image]:
        if name not in self._cache:
            files = sorted((self.dir / name).glob("*.jpg"))
            if not files:
                raise KeyError(name)
            self._cache[name] = [cv2.imread(str(f), cv2.IMREAD_COLOR) for f in files]
        return self._cache[name]

    def names(self, min_images: int = 1) -> list[str]:
        return sorted(
            d.name
            for d in self.dir.iterdir()
            if d.is_dir() and len(list(d.glob("*.jpg"))) >= min_images
        )

    def image(self, name: str, number: int) -> Image:
        return self[name][number - 1]


@pytest.fixture(scope="session")
def lfw_people() -> LfwPeople:
    return LfwPeople(lfw_root())


@pytest.fixture(scope="session")
def lfw_pairs(lfw_people: LfwPeople) -> list[FacePair]:
    """10 paires « même personne » + 10 « personnes différentes » (pairsDevTest.txt de LFW)."""
    lines = (lfw_root() / "pairsDevTest.txt").read_text(encoding="utf-8").splitlines()[1:]
    same: list[FacePair] = []
    diff: list[FacePair] = []
    for line in lines:
        parts = line.split()
        if len(parts) == 3 and len(same) < 10:
            name, i, j = parts
            same.append(
                FacePair(lfw_people.image(name, int(i)), lfw_people.image(name, int(j)), True)
            )
        elif len(parts) == 4 and len(diff) < 10:
            n1, i, n2, j = parts
            diff.append(FacePair(lfw_people.image(n1, int(i)), lfw_people.image(n2, int(j)), False))
    return same + diff
