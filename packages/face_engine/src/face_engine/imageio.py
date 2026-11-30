"""Lecture d'images : orientation EXIF corrigée, HEIC pris en charge, chemins Unicode (Windows)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image as PILImage
from PIL import ImageOps

from face_engine.types import Image

try:  # HEIC/HEIF (photos iPhone)
    from pillow_heif import register_heif_opener

    register_heif_opener()
    HEIF_SUPPORTED = True
except ImportError:  # pragma: no cover
    HEIF_SUPPORTED = False

IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"})

# Les très grandes images (panoramas) sont refusées plutôt que de saturer la mémoire.
PILImage.MAX_IMAGE_PIXELS = 200_000_000


def is_image_file(path: Path) -> bool:
    return path.suffix.lower() in IMAGE_EXTENSIONS


def load_image(path: Path) -> Image:
    """Image BGR uint8, tournée selon l'EXIF. Le fichier est ouvert en lecture seule."""
    with PILImage.open(path) as raw:
        upright = ImageOps.exif_transpose(raw)
        rgb = np.asarray(upright.convert("RGB"), dtype=np.uint8)
    return np.ascontiguousarray(rgb[:, :, ::-1])
