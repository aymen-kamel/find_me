"""Moteur de reconnaissance faciale : YuNet (détection) + AuraFace v1 (embedding)."""

from face_engine.detection import DetectorConfig, YuNetDetector
from face_engine.engine import AuraFaceEngine, FaceEngine, create_engine
from face_engine.types import Detection, Face, QualityReport

__version__ = "0.1.0"

__all__ = [
    "AuraFaceEngine",
    "Detection",
    "DetectorConfig",
    "Face",
    "FaceEngine",
    "QualityReport",
    "YuNetDetector",
    "create_engine",
]
