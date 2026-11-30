"""Types de données échangés par le moteur."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

# Image OpenCV : uint8, BGR, forme (H, W, 3).
Image = NDArray[np.uint8]
FloatArray = NDArray[np.float32]


@dataclass(frozen=True)
class Detection:
    """Un visage détecté, en coordonnées de l'image d'origine."""

    bbox: FloatArray  # (4,) x, y, largeur, hauteur
    landmarks: FloatArray  # (5, 2) œil droit, œil gauche, nez, coin droit, coin gauche de la bouche
    score: float

    @property
    def width(self) -> float:
        return float(self.bbox[2])

    @property
    def height(self) -> float:
        return float(self.bbox[3])

    @property
    def area(self) -> float:
        return self.width * self.height


@dataclass(frozen=True)
class QualityReport:
    """Score de qualité d'un visage (0 à 1) et ses composantes."""

    score: float
    size_px: float  # largeur du visage dans l'image d'origine
    sharpness: float  # variance du Laplacien sur le crop aligné
    yaw: float  # -1 (profil d'un côté) … 0 (face) … 1 (profil de l'autre)
    low_quality: bool  # visage < 40 px : stocké, mais marqué


@dataclass(frozen=True)
class Face:
    detection: Detection
    quality: QualityReport
    embedding: FloatArray  # (512,) normalisé L2
    model_version: str
