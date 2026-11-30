"""Choix du matériel pour ONNX Runtime (CUDA si disponible, sinon CPU)."""

from __future__ import annotations

import logging
from typing import Literal

import onnxruntime as ort

Device = Literal["auto", "cpu", "cuda"]

log = logging.getLogger(__name__)
_dlls_loaded = False


def _preload_cuda() -> None:
    """Charge les DLL CUDA/cuDNN installées par pip (extra `cuda`), sans CUDA Toolkit."""
    global _dlls_loaded
    if not _dlls_loaded:
        _dlls_loaded = True
        try:
            ort.preload_dlls()
        except Exception as exc:  # absence de l'extra cuda : on restera sur CPU
            log.debug("preload_dlls a échoué : %s", exc)


def cuda_available() -> bool:
    return "CUDAExecutionProvider" in ort.get_available_providers()


def create_session(model_path: str, device: Device = "auto") -> ort.InferenceSession:
    """Crée une session ; `cuda` échoue si le GPU n'est pas réellement utilisable."""
    options = ort.SessionOptions()
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    options.log_severity_level = 3

    if device in ("auto", "cuda") and cuda_available():
        _preload_cuda()
        providers: list[str] = ["CUDAExecutionProvider", "CPUExecutionProvider"]
    else:
        providers = ["CPUExecutionProvider"]

    session = ort.InferenceSession(model_path, sess_options=options, providers=providers)
    active = session.get_providers()
    if device == "cuda" and "CUDAExecutionProvider" not in active:
        raise RuntimeError(
            "CUDA demandé mais indisponible (installer l'extra : uv sync --extra cuda)"
        )
    return session


def session_device(session: ort.InferenceSession) -> str:
    return "cuda" if "CUDAExecutionProvider" in session.get_providers() else "cpu"
