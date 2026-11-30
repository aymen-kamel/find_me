"""Score de qualité d'un visage (docs/SPEC.md, pipeline A.5).

Combinaison de la taille, de la netteté (variance du Laplacien sur le crop aligné), de la pose
(lacet estimé depuis les repères) et du score du détecteur. Les poids et constantes ci-dessous
sont un point de départ : le benchmark (étape 5) les ajustera.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from face_engine.types import Detection, Image, QualityReport

LOW_QUALITY_MAX_PX = 40  # visages plus petits : stockés mais marqués low_quality


@dataclass(frozen=True)
class QualityConfig:
    full_size_px: float = 112.0  # au-delà, la taille n'améliore plus le score
    sharpness_half: float = 100.0  # variance du Laplacien qui donne 0,5
    max_yaw: float = 0.6  # lacet (ratio) qui donne un score de pose nul
    w_size: float = 0.3
    w_sharpness: float = 0.3
    w_pose: float = 0.2
    w_det: float = 0.2


def sharpness(crop: Image) -> float:
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def yaw_ratio(detection: Detection) -> float:
    """Décalage horizontal du nez par rapport au milieu des yeux, normalisé par l'écart des yeux."""
    eye_a, eye_b, nose = detection.landmarks[0], detection.landmarks[1], detection.landmarks[2]
    eye_dist = float(np.linalg.norm(eye_b - eye_a))
    if eye_dist < 1e-6:
        return 1.0
    mid_x = float(eye_a[0] + eye_b[0]) / 2
    return float(np.clip((float(nose[0]) - mid_x) / eye_dist, -1.0, 1.0))


def assess(crop: Image, detection: Detection, config: QualityConfig | None = None) -> QualityReport:
    cfg = config or QualityConfig()
    size_px = detection.width
    sharp = sharpness(crop)
    yaw = yaw_ratio(detection)

    size_score = min(1.0, size_px / cfg.full_size_px)
    sharp_score = sharp / (sharp + cfg.sharpness_half)
    pose_score = max(0.0, 1.0 - abs(yaw) / cfg.max_yaw)
    det_score = min(1.0, max(0.0, detection.score))

    total = cfg.w_size + cfg.w_sharpness + cfg.w_pose + cfg.w_det
    score = (
        cfg.w_size * size_score
        + cfg.w_sharpness * sharp_score
        + cfg.w_pose * pose_score
        + cfg.w_det * det_score
    ) / total
    return QualityReport(
        score=float(score),
        size_px=size_px,
        sharpness=sharp,
        yaw=yaw,
        low_quality=size_px < LOW_QUALITY_MAX_PX,
    )
