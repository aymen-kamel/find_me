"""Télécharge les modèles IA de production et vérifie leur empreinte SHA-256.

Usage :
    uv run python scripts/download_models.py            # télécharge ce qui manque
    uv run python scripts/download_models.py --verify   # vérifie sans télécharger

Seuls des modèles à licence commerciale figurent ici (voir MODELS.md). Le pack AuraFace
contient aussi le détecteur SCRFD d'InsightFace : il est volontairement exclu.
Un fichier dont l'empreinte ne correspond pas est refusé et supprimé.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

DEFAULT_DEST = Path(__file__).resolve().parent.parent / "models"
CHUNK = 1024 * 1024

# Noms de fichiers interdits en production (licence non commerciale).
FORBIDDEN_MARKERS = ("scrfd", "buffalo", "antelope", "adaface")


@dataclass(frozen=True)
class ModelSpec:
    name: str
    repo: str
    revision: str  # commit Hugging Face figé : le contenu ne peut pas changer sous nos pieds
    filename: str
    sha256: str
    size: int
    license: str
    subdir: str

    @property
    def url(self) -> str:
        return f"https://huggingface.co/{self.repo}/resolve/{self.revision}/{self.filename}"

    def path(self, dest: Path) -> Path:
        return dest / self.subdir / self.filename


MODELS: tuple[ModelSpec, ...] = (
    ModelSpec(
        name="yunet",
        repo="opencv/face_detection_yunet",
        revision="3cc26e7f1014a5ee5d74a42acee58bafc9d0a310",
        filename="face_detection_yunet_2023mar.onnx",
        sha256="8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4",
        size=232_589,
        license="MIT",
        subdir="yunet",
    ),
    ModelSpec(
        name="auraface-v1",
        repo="fal/AuraFace-v1",
        revision="af6d057c9b0ec4071d4c49c80e3539258798b609",
        filename="glintr100.onnx",
        sha256="a7933ea5330113b01c9b60351d8f4c33003f145d8470ac5f0e52ee2effe25c60",
        size=260_694_151,
        license="Apache-2.0",
        subdir="auraface-v1",
    ),
)


class ChecksumError(Exception):
    """L'empreinte SHA-256 du fichier ne correspond pas à celle attendue."""


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def is_valid(spec: ModelSpec, dest: Path) -> bool:
    target = spec.path(dest)
    return target.is_file() and sha256_of(target) == spec.sha256


def download(spec: ModelSpec, dest: Path, url: str | None = None) -> Path:
    """Télécharge `spec` dans `dest`.

    Lève ChecksumError, sans rien laisser sur disque, si l'empreinte diffère.
    """
    if any(marker in spec.filename.lower() for marker in FORBIDDEN_MARKERS):
        raise ValueError(f"{spec.filename} : modèle à licence non commerciale, refusé")

    target = spec.path(dest)
    if is_valid(spec, dest):
        return target

    source = url or spec.url
    if not source.startswith(("https://", "http://127.0.0.1", "http://localhost")):
        raise ValueError(f"source non autorisée : {source}")

    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(target.suffix + ".part")
    digest = hashlib.sha256()
    try:
        with urllib.request.urlopen(source, timeout=60) as response, partial.open("wb") as out:  # noqa: S310 (schéma vérifié ci-dessus)
            while chunk := response.read(CHUNK):
                digest.update(chunk)
                out.write(chunk)
        actual = digest.hexdigest()
        if actual != spec.sha256:
            raise ChecksumError(
                f"{spec.name} : empreinte {actual} différente de l'attendue {spec.sha256}"
            )
        os.replace(partial, target)
    finally:
        partial.unlink(missing_ok=True)
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--dest", type=Path, default=DEFAULT_DEST)
    parser.add_argument("--verify", action="store_true", help="vérifie sans télécharger")
    parser.add_argument("--only", choices=[m.name for m in MODELS], action="append")
    args = parser.parse_args(argv)

    selected = [m for m in MODELS if not args.only or m.name in args.only]
    failed = False
    for spec in selected:
        if args.verify:
            ok = is_valid(spec, args.dest)
            print(f"{'ok ' if ok else 'KO '} {spec.name:12} {spec.path(args.dest)}")
            failed |= not ok
            continue
        print(f"{spec.name:12} {spec.size / 1e6:7.1f} Mo  {spec.license}")
        try:
            path = download(spec, args.dest)
        except ChecksumError as exc:
            print(f"  refusé : {exc}", file=sys.stderr)
            failed = True
        else:
            print(f"  ok -> {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
