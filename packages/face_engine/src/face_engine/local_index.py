"""Index SQLite incrémental d'un dossier local (docs/SPEC.md, « dossier local sur le PC »).

Une ligne par fichier (chemin relatif, taille, date de modification, version du modèle) et une
ligne par visage (embedding 512-d). Au lancement suivant, seuls les fichiers nouveaux ou modifiés
sont analysés ; les fichiers disparus sont retirés de l'index. L'index n'est jamais écrit dans le
dossier source.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from face_engine.engine import FaceEngine
from face_engine.imageio import is_image_file, load_image
from face_engine.types import FloatArray

SCHEMA = """
CREATE TABLE IF NOT EXISTS files (
  path TEXT PRIMARY KEY,
  size INTEGER NOT NULL,
  mtime_ns INTEGER NOT NULL,
  model_version TEXT NOT NULL,
  status TEXT NOT NULL,           -- ok | error
  error TEXT,
  analyzed_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS faces (
  id INTEGER PRIMARY KEY,
  path TEXT NOT NULL REFERENCES files(path) ON DELETE CASCADE,
  x REAL, y REAL, w REAL, h REAL,
  det_score REAL NOT NULL,
  quality REAL NOT NULL,
  low_quality INTEGER NOT NULL,
  embedding BLOB NOT NULL
);
CREATE INDEX IF NOT EXISTS faces_path ON faces(path);
"""


def default_index_path(src: Path) -> Path:
    """Index rangé dans les données de l'utilisateur, une base par dossier source."""
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / ".cache")
    key = hashlib.sha256(str(src.resolve()).lower().encode()).hexdigest()[:16]
    return Path(base) / "find_me" / "index" / f"{key}.sqlite"


@dataclass
class ScanStats:
    seen: int = 0
    analyzed: int = 0
    skipped: int = 0
    errors: int = 0
    removed: int = 0
    faces: int = 0


@dataclass(frozen=True)
class IndexedFace:
    path: str
    quality: float
    low_quality: bool
    embedding: FloatArray


def iter_images(src: Path, exclude: Path | None = None) -> Iterator[Path]:
    """Images du dossier (sous-dossiers inclus), hors fichiers cachés et hors `exclude`."""
    excluded = exclude.resolve() if exclude else None
    for root, dirs, files in os.walk(src):
        root_path = Path(root)
        dirs[:] = sorted(
            d
            for d in dirs
            if not d.startswith(".") and (excluded is None or (root_path / d).resolve() != excluded)
        )
        for name in sorted(files):
            path = root_path / name
            if not name.startswith(".") and is_image_file(path):
                yield path


class LocalIndex:
    def __init__(self, db_path: Path) -> None:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.path = db_path
        self.db = sqlite3.connect(db_path)
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("PRAGMA journal_mode = WAL")
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    def __enter__(self) -> LocalIndex:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def _is_current(self, rel: str, size: int, mtime_ns: int, model_version: str) -> bool:
        row = self.db.execute(
            "SELECT size, mtime_ns, model_version FROM files WHERE path = ?", (rel,)
        ).fetchone()
        return row is not None and tuple(row) == (size, mtime_ns, model_version)

    def scan(
        self,
        src: Path,
        engine: FaceEngine,
        exclude: Path | None = None,
        progress: Callable[[ScanStats, Path], None] | None = None,
    ) -> ScanStats:
        stats = ScanStats()
        present: set[str] = set()
        for path in iter_images(src, exclude):
            rel = path.relative_to(src).as_posix()
            present.add(rel)
            stats.seen += 1
            st = path.stat()
            if self._is_current(rel, st.st_size, st.st_mtime_ns, engine.model_version):
                stats.skipped += 1
                continue
            self._analyze(path, rel, st.st_size, st.st_mtime_ns, engine, stats)
            if progress:
                progress(stats, path)

        stale = [r for (r,) in self.db.execute("SELECT path FROM files") if r not in present]
        with self.db:
            self.db.executemany("DELETE FROM files WHERE path = ?", [(r,) for r in stale])
        stats.removed = len(stale)
        return stats

    def _analyze(
        self, path: Path, rel: str, size: int, mtime_ns: int, engine: FaceEngine, stats: ScanStats
    ) -> None:
        try:
            faces = engine.analyze(load_image(path))
            status, error = "ok", None
        except Exception as exc:  # fichier corrompu, format inattendu… on continue
            faces, status, error = [], "error", f"{type(exc).__name__}: {exc}"
            stats.errors += 1
        stats.analyzed += 1
        stats.faces += len(faces)
        with self.db:
            self.db.execute("DELETE FROM files WHERE path = ?", (rel,))
            self.db.execute(
                "INSERT INTO files VALUES (?, ?, ?, ?, ?, ?, ?)",
                (rel, size, mtime_ns, engine.model_version, status, error, time.time()),
            )
            self.db.executemany(
                "INSERT INTO faces (path, x, y, w, h, det_score, quality, low_quality, embedding)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    (
                        rel,
                        *(float(v) for v in f.detection.bbox),
                        f.detection.score,
                        f.quality.score,
                        int(f.quality.low_quality),
                        f.embedding.astype(np.float32).tobytes(),
                    )
                    for f in faces
                ],
            )

    def faces(self, model_version: str) -> list[IndexedFace]:
        rows = self.db.execute(
            "SELECT f.path, f.quality, f.low_quality, f.embedding FROM faces f"
            " JOIN files ON files.path = f.path WHERE files.model_version = ?",
            (model_version,),
        )
        return [
            IndexedFace(path, quality, bool(low), np.frombuffer(blob, dtype=np.float32))
            for path, quality, low, blob in rows
        ]

    def file_count(self) -> int:
        return int(self.db.execute("SELECT COUNT(*) FROM files").fetchone()[0])
