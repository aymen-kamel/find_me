"""Détection YuNet multi-passes : passe principale, passe réduite, tuiles, puis fusion NMS.

- Passe principale : image ramenée à 1920 px de côté long (docs/SPEC.md, pipeline A.3).
- Passe réduite (640 px) : YuNet est entraîné sur des visages d'environ 10 à 300 px ; un selfie
  ou un portrait serré dépasse cette taille à 1920 px. Cette passe peu coûteuse les rattrape.
- Tuiles 2x2 avec 15 % de recouvrement quand l'image dépasse 3000 px : petits visages des
  photos de groupe.
- Fusion de toutes les détections par NMS.
"""

from __future__ import annotations

import math
import threading
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from face_engine.types import Detection, FloatArray, Image


@dataclass(frozen=True)
class DetectorConfig:
    score_threshold: float = 0.6  # point de départ, à calibrer par le benchmark (étape 5)
    nms_threshold: float = 0.3
    main_long_side: int = 1920
    coarse_long_side: int = 640
    tile_trigger_side: int = 3000
    tile_grid: int = 2
    tile_overlap: float = 0.15
    tile_max_side: int = 2560  # borne le coût d'une tuile sur les très grandes images
    top_k: int = 5000


@dataclass(frozen=True)
class Region:
    """Zone de l'image d'origine analysée par une passe, et l'échelle appliquée."""

    x: int
    y: int
    w: int
    h: int
    scale: float  # taille analysée = taille de la zone x scale


def _scale_for(w: int, h: int, long_side: int) -> float:
    return min(1.0, long_side / max(w, h))


def plan_regions(width: int, height: int, cfg: DetectorConfig) -> list[Region]:
    """Liste des zones à analyser pour une image de cette taille."""
    regions = [Region(0, 0, width, height, _scale_for(width, height, cfg.main_long_side))]
    coarse = _scale_for(width, height, cfg.coarse_long_side)
    if coarse < regions[0].scale:
        regions.append(Region(0, 0, width, height, coarse))

    if max(width, height) > cfg.tile_trigger_side:
        n = cfg.tile_grid
        tw = min(width, math.ceil(width / n * (1 + cfg.tile_overlap)))
        th = min(height, math.ceil(height / n * (1 + cfg.tile_overlap)))
        xs = np.linspace(0, width - tw, n).round().astype(int)
        ys = np.linspace(0, height - th, n).round().astype(int)
        for y in ys:
            for x in xs:
                regions.append(
                    Region(int(x), int(y), tw, th, _scale_for(tw, th, cfg.tile_max_side))
                )
    return regions


def nms(
    detections: list[Detection], score_threshold: float, iou_threshold: float
) -> list[Detection]:
    """Supprime les doublons entre passes ; garde la détection au meilleur score."""
    if not detections:
        return []
    boxes = [[float(v) for v in d.bbox] for d in detections]
    scores = [d.score for d in detections]
    keep = cv2.dnn.NMSBoxes(boxes, scores, score_threshold, iou_threshold)
    kept = [detections[int(i)] for i in np.asarray(keep).reshape(-1)]
    return sorted(kept, key=lambda d: d.score, reverse=True)


class YuNetDetector:
    def __init__(self, model_path: Path, config: DetectorConfig | None = None) -> None:
        if not model_path.is_file():
            raise FileNotFoundError(f"{model_path} introuvable : lancez `make models`")
        self.config = config or DetectorConfig()
        self._detector = cv2.FaceDetectorYN.create(
            str(model_path),
            "",
            (320, 320),
            self.config.score_threshold,
            self.config.nms_threshold,
            self.config.top_k,
        )
        # Le détecteur OpenCV garde un état (taille d'entrée) : un seul appel à la fois.
        self._lock = threading.Lock()

    def _detect_region(self, image: Image, region: Region) -> list[Detection]:
        crop = image[region.y : region.y + region.h, region.x : region.x + region.w]
        if region.scale < 1.0:
            size = (max(1, round(region.w * region.scale)), max(1, round(region.h * region.scale)))
            crop = np.asarray(cv2.resize(crop, size, interpolation=cv2.INTER_AREA), dtype=np.uint8)
        h, w = crop.shape[:2]
        with self._lock:
            self._detector.setInputSize((w, h))
            _, raw = self._detector.detect(crop)
        if raw is None:
            return []
        sx = region.w / w
        sy = region.h / h
        out: list[Detection] = []
        for row in raw:
            bbox: FloatArray = np.array(
                [row[0] * sx + region.x, row[1] * sy + region.y, row[2] * sx, row[3] * sy],
                dtype=np.float32,
            )
            pts = row[4:14].reshape(5, 2).astype(np.float32)
            pts[:, 0] = pts[:, 0] * sx + region.x
            pts[:, 1] = pts[:, 1] * sy + region.y
            out.append(Detection(bbox=bbox, landmarks=pts, score=float(row[14])))
        return out

    def detect(self, image: Image) -> list[Detection]:
        if image.ndim != 3 or image.shape[2] != 3:
            raise ValueError("image BGR (H, W, 3) attendue")
        h, w = image.shape[:2]
        found: list[Detection] = []
        for region in plan_regions(w, h, self.config):
            found.extend(self._detect_region(image, region))
        return nms(found, self.config.score_threshold, self.config.nms_threshold)
