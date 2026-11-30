"""Contrôle du selfie et vecteur requête (docs/SPEC.md, « Recherche par selfie » C.1 et C.2)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from face_engine.embedding import l2_normalize
from face_engine.engine import FaceEngine
from face_engine.types import Face, FloatArray, Image

MIN_SELFIE_FACE_PX = 120
# Un second visage plus grand que cette fraction du premier rend le selfie ambigu.
SECOND_FACE_MAX_RATIO = 0.4
MIN_SELFIE_QUALITY = 0.35  # point de départ, à calibrer au benchmark


class SelfieError(ValueError):
    """Selfie refusé ; `reason` est un code stable, le message est lisible par l'invité."""

    def __init__(self, reason: str, message: str) -> None:
        super().__init__(message)
        self.reason = reason


@dataclass(frozen=True)
class SelfieCheckConfig:
    min_face_px: float = MIN_SELFIE_FACE_PX
    second_face_max_ratio: float = SECOND_FACE_MAX_RATIO
    min_quality: float = MIN_SELFIE_QUALITY


def dominant_selfie_face(faces: Sequence[Face], config: SelfieCheckConfig | None = None) -> Face:
    cfg = config or SelfieCheckConfig()
    if not faces:
        raise SelfieError("no_face", "Aucun visage trouvé. Centre ton visage et réessaie.")
    ordered = sorted(faces, key=lambda f: f.detection.area, reverse=True)
    main = ordered[0]
    if (
        len(ordered) > 1
        and ordered[1].detection.area > cfg.second_face_max_ratio * main.detection.area
    ):
        raise SelfieError("multiple_faces", "Plusieurs visages. Prends le selfie seul.")
    if main.detection.width < cfg.min_face_px:
        raise SelfieError("too_small", "Visage trop petit. Rapproche le téléphone.")
    if main.quality.score < cfg.min_quality:
        raise SelfieError("low_quality", "Photo floue ou trop sombre. Rapproche-toi d'une lumière.")
    return main


def query_embedding(
    engine: FaceEngine, selfies: Sequence[Image], config: SelfieCheckConfig | None = None
) -> FloatArray:
    """Vecteur requête : moyenne normalisée des 1 à 3 selfies (chacun doit passer le contrôle)."""
    if not 1 <= len(selfies) <= 3:
        raise ValueError("1 à 3 selfies attendus")
    vectors = [dominant_selfie_face(engine.analyze(img), config).embedding for img in selfies]
    return l2_normalize(np.mean(np.stack(vectors), axis=0, dtype=np.float32))
