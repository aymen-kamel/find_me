"""Embedding ArcFace (AuraFace v1) en ONNX Runtime, par lots, avec flip TTA."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import cv2
import numpy as np

from face_engine.alignment import CROP_SIZE
from face_engine.runtime import Device, create_session, session_device
from face_engine.types import FloatArray, Image

EMBEDDING_DIM = 512


def l2_normalize(vectors: FloatArray) -> FloatArray:
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return (vectors / np.maximum(norms, 1e-12)).astype(np.float32)


class OnnxEmbedder:
    def __init__(self, model_path: Path, device: Device = "auto", batch_size: int = 32) -> None:
        if not model_path.is_file():
            raise FileNotFoundError(f"{model_path} introuvable : lancez `make models`")
        if batch_size < 1:
            raise ValueError("batch_size doit être ≥ 1")
        self.session = create_session(str(model_path), device)
        self.device = session_device(self.session)
        self.batch_size = batch_size
        self._input = self.session.get_inputs()[0].name

    def _run(self, crops: Sequence[Image]) -> FloatArray:
        # RGB, (x - 127.5) / 127.5, NCHW : prétraitement standard des modèles ArcFace.
        blob = cv2.dnn.blobFromImages(
            list(crops), 1.0 / 127.5, (CROP_SIZE, CROP_SIZE), (127.5, 127.5, 127.5), swapRB=True
        )
        (out,) = self.session.run(None, {self._input: blob})[:1]
        return np.asarray(out, dtype=np.float32)

    def embed(self, crops: Sequence[Image], flip_tta: bool = True) -> FloatArray:
        """Vecteurs (N, 512) normalisés L2. Flip TTA : moyenne du crop et de son miroir."""
        if len(crops) == 0:
            return np.zeros((0, EMBEDDING_DIM), dtype=np.float32)
        for crop in crops:
            if crop.shape != (CROP_SIZE, CROP_SIZE, 3):
                raise ValueError(
                    f"crop aligné {CROP_SIZE}x{CROP_SIZE}x3 attendu, reçu {crop.shape}"
                )
        chunks: list[FloatArray] = []
        for start in range(0, len(crops), self.batch_size):
            batch = crops[start : start + self.batch_size]
            vectors = self._run(batch)
            if flip_tta:
                vectors = vectors + self._run([np.ascontiguousarray(c[:, ::-1]) for c in batch])
            chunks.append(vectors)
        return l2_normalize(np.concatenate(chunks, axis=0))
