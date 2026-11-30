"""« Trouve-moi » sur un dossier local : selfie → copie des photos où la personne apparaît.

Les originaux ne sont jamais déplacés ni modifiés : ils sont seulement lus, puis copiés.
"""

from __future__ import annotations

import shutil
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from face_engine.engine import FaceEngine
from face_engine.local_index import LocalIndex, ScanStats, default_index_path
from face_engine.thresholds import Thresholds
from face_engine.types import FloatArray

MAYBE_DIRNAME = "_peut-etre"


@dataclass(frozen=True)
class Match:
    path: str  # relatif au dossier source
    similarity: float
    sure: bool


@dataclass
class FindResult:
    stats: ScanStats
    sure: list[Match] = field(default_factory=list)
    maybe: list[Match] = field(default_factory=list)
    copied: list[Path] = field(default_factory=list)
    index_path: Path | None = None


def rank_photos(
    query: FloatArray, faces: list[tuple[str, FloatArray]], thresholds: Thresholds
) -> tuple[list[Match], list[Match]]:
    """Meilleure similarité par photo, classée en sûres (≥ t_high) et peut-être (≥ t_low)."""
    best: dict[str, float] = {}
    if faces:
        sims = np.stack([v for _, v in faces]) @ query
        for (path, _), sim in zip(faces, sims, strict=True):
            best[path] = max(best.get(path, -1.0), float(sim))
    sure, maybe = [], []
    for path, sim in sorted(best.items(), key=lambda kv: -kv[1]):
        if sim >= thresholds.t_high:
            sure.append(Match(path, sim, True))
        elif sim >= thresholds.t_low:
            maybe.append(Match(path, sim, False))
    return sure, maybe


def _copy(src_root: Path, rel: str, dst_root: Path) -> Path | None:
    source = src_root / rel
    target = dst_root / rel
    if target.exists() and target.stat().st_size == source.stat().st_size:
        return None  # déjà copiée lors d'un passage précédent
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    return target


def find_me(
    engine: FaceEngine,
    query: FloatArray,
    src: Path,
    dst: Path,
    thresholds: Thresholds,
    index_path: Path | None = None,
    copy_maybe: bool = True,
    dry_run: bool = False,
    progress: Callable[[ScanStats, Path], None] | None = None,
) -> FindResult:
    src = src.resolve()
    dst = dst.resolve()
    if src == dst:
        raise ValueError("le dossier de destination doit être différent du dossier source")
    db_path = index_path or default_index_path(src)
    if db_path.resolve().is_relative_to(src):
        raise ValueError("l'index ne doit pas être écrit dans le dossier source")

    with LocalIndex(db_path) as index:
        stats = index.scan(src, engine, exclude=dst, progress=progress)
        faces = [(f.path, f.embedding) for f in index.faces(engine.model_version)]

    sure, maybe = rank_photos(query, faces, thresholds)
    result = FindResult(stats=stats, sure=sure, maybe=maybe, index_path=db_path)
    if dry_run:
        return result
    for match in sure:
        if (copied := _copy(src, match.path, dst)) is not None:
            result.copied.append(copied)
    if copy_maybe:
        for match in maybe:
            if (copied := _copy(src, match.path, dst / MAYBE_DIRNAME)) is not None:
                result.copied.append(copied)
    return result
