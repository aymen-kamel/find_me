"""Alignement : similarité (rotation, échelle, translation) vers le gabarit ArcFace 112x112."""

from __future__ import annotations

import cv2
import numpy as np

from face_engine.types import FloatArray, Image

CROP_SIZE = 112

# Gabarit standard ArcFace (InsightFace), même ordre de points que YuNet.
ARCFACE_TEMPLATE: FloatArray = np.array(
    [
        [38.2946, 51.6963],
        [73.5318, 51.5014],
        [56.0252, 71.7366],
        [41.5493, 92.3655],
        [70.7299, 92.2041],
    ],
    dtype=np.float32,
)


def similarity_transform(src: FloatArray, dst: FloatArray) -> FloatArray:
    """Matrice 2x3 de similarité qui envoie `src` sur `dst` (moindres carrés, Umeyama 1991)."""
    src64 = src.astype(np.float64)
    dst64 = dst.astype(np.float64)
    mu_src = src64.mean(axis=0)
    mu_dst = dst64.mean(axis=0)
    src_c = src64 - mu_src
    dst_c = dst64 - mu_dst
    cov = dst_c.T @ src_c / len(src64)
    u, s, vt = np.linalg.svd(cov)
    d = np.ones(2)
    if np.linalg.det(u) * np.linalg.det(vt) < 0:
        d[-1] = -1  # évite une réflexion
    rotation = u @ np.diag(d) @ vt
    var_src = (src_c**2).sum() / len(src64)
    scale = float((s * d).sum() / var_src)
    translation = mu_dst - scale * rotation @ mu_src
    matrix = np.hstack([scale * rotation, translation[:, None]])
    return matrix.astype(np.float32)


def align(image: Image, landmarks: FloatArray) -> Image:
    """Crop aligné 112x112 BGR à partir des 5 points de repère."""
    matrix = similarity_transform(landmarks, ARCFACE_TEMPLATE)
    crop = cv2.warpAffine(
        image, matrix, (CROP_SIZE, CROP_SIZE), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0)
    )
    return np.ascontiguousarray(crop, dtype=np.uint8)
