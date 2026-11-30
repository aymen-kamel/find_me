"""Interface FaceEngine et implémentation de production AuraFaceEngine (YuNet + AuraFace v1)."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from collections.abc import Sequence
from pathlib import Path

from face_engine import alignment, quality
from face_engine.detection import DetectorConfig, YuNetDetector
from face_engine.embedding import OnnxEmbedder
from face_engine.runtime import Device
from face_engine.types import Detection, Face, FloatArray, Image, QualityReport

DEFAULT_MODELS_DIR = Path(__file__).resolve().parents[4] / "models"


def models_dir() -> Path:
    return Path(os.environ.get("FACE_ENGINE_MODELS_DIR", DEFAULT_MODELS_DIR))


class FaceEngine(ABC):
    """Interface commune aux moteurs. Chaque embedding produit porte `model_version`."""

    model_version: str

    @abstractmethod
    def detect(self, image: Image) -> list[Detection]: ...

    @abstractmethod
    def align(self, image: Image, detection: Detection) -> Image: ...

    @abstractmethod
    def embed(self, crops: Sequence[Image], flip_tta: bool = True) -> FloatArray: ...

    @abstractmethod
    def quality(self, crop: Image, detection: Detection) -> QualityReport: ...

    def analyze(self, image: Image, flip_tta: bool = True) -> list[Face]:
        """Détecte, aligne, note et encode tous les visages d'une image (un seul lot GPU)."""
        detections = self.detect(image)
        crops = [self.align(image, d) for d in detections]
        reports = [self.quality(c, d) for c, d in zip(crops, detections, strict=True)]
        vectors = self.embed(crops, flip_tta=flip_tta)
        return [
            Face(detection=d, quality=q, embedding=v, model_version=self.model_version)
            for d, q, v in zip(detections, reports, vectors, strict=True)
        ]


class AuraFaceEngine(FaceEngine):
    """Production : YuNet (MIT) pour la détection, AuraFace v1 (Apache 2.0) pour l'embedding."""

    model_version = "auraface-v1"

    def __init__(
        self,
        models: Path | None = None,
        device: Device = "auto",
        batch_size: int = 32,
        detector_config: DetectorConfig | None = None,
        quality_config: quality.QualityConfig | None = None,
    ) -> None:
        root = models or models_dir()
        self.detector = YuNetDetector(
            root / "yunet" / "face_detection_yunet_2023mar.onnx", detector_config
        )
        self.embedder = OnnxEmbedder(
            root / "auraface-v1" / "glintr100.onnx", device=device, batch_size=batch_size
        )
        self.quality_config = quality_config

    @property
    def device(self) -> str:
        return self.embedder.device

    def detect(self, image: Image) -> list[Detection]:
        return self.detector.detect(image)

    def align(self, image: Image, detection: Detection) -> Image:
        return alignment.align(image, detection.landmarks)

    def embed(self, crops: Sequence[Image], flip_tta: bool = True) -> FloatArray:
        return self.embedder.embed(crops, flip_tta=flip_tta)

    def quality(self, crop: Image, detection: Detection) -> QualityReport:
        return quality.assess(crop, detection, self.quality_config)


def research_models_enabled() -> bool:
    return os.environ.get("ENABLE_RESEARCH_MODELS", "false").strip().lower() in {"1", "true", "yes"}


def create_engine(name: str = "auraface", **kwargs: object) -> FaceEngine:
    """Fabrique de moteurs. Les moteurs non commerciaux sont refusés hors benchmark local."""
    if name == "auraface":
        return AuraFaceEngine(**kwargs)  # type: ignore[arg-type]
    if name == "insightface":
        if not research_models_enabled():
            raise PermissionError(
                "InsightFace (buffalo_l) : licence non commerciale, benchmark local uniquement "
                "(ENABLE_RESEARCH_MODELS=true)"
            )
        raise NotImplementedError("InsightFaceEngine arrive avec le benchmark (étape 5)")
    raise ValueError(f"moteur inconnu : {name}")
