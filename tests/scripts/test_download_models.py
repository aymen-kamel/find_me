"""Tests de scripts/download_models.py avec un vrai serveur HTTP local (pas de mock réseau)."""

from __future__ import annotations

import hashlib
import importlib.util
import threading
from collections.abc import Iterator
from dataclasses import replace
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "download_models.py"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("download_models", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    import sys

    sys.modules["download_models"] = module  # requis pour les dataclasses
    spec.loader.exec_module(module)
    return module


dm = _load()

CONTENT = b"faux modele onnx " * 1000
GOOD_SHA = hashlib.sha256(CONTENT).hexdigest()


@pytest.fixture
def server(tmp_path: Path) -> Iterator[str]:
    root = tmp_path / "served"
    root.mkdir()
    (root / "model.onnx").write_bytes(CONTENT)
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}/model.onnx"
    finally:
        httpd.shutdown()
        httpd.server_close()


def _spec(sha: str) -> Any:
    return replace(dm.MODELS[0], filename="model.onnx", sha256=sha, subdir="test")


def test_download_accepts_matching_checksum(tmp_path: Path, server: str) -> None:
    dest = tmp_path / "models"
    path = dm.download(_spec(GOOD_SHA), dest, url=server)
    assert path.read_bytes() == CONTENT
    assert not list(dest.rglob("*.part"))


def test_download_refuses_mismatched_checksum(tmp_path: Path, server: str) -> None:
    dest = tmp_path / "models"
    spec = _spec("0" * 64)
    with pytest.raises(dm.ChecksumError):
        dm.download(spec, dest, url=server)
    # Rien ne doit subsister : ni le fichier final, ni le fichier partiel.
    assert not spec.path(dest).exists()
    assert not list(dest.rglob("*.part"))


def test_corrupted_existing_file_is_replaced(tmp_path: Path, server: str) -> None:
    dest = tmp_path / "models"
    spec = _spec(GOOD_SHA)
    spec.path(dest).parent.mkdir(parents=True)
    spec.path(dest).write_bytes(b"corrompu")
    assert not dm.is_valid(spec, dest)
    dm.download(spec, dest, url=server)
    assert dm.is_valid(spec, dest)


def test_forbidden_model_is_refused(tmp_path: Path, server: str) -> None:
    spec = replace(dm.MODELS[0], filename="scrfd_10g_bnkps.onnx")
    with pytest.raises(ValueError, match="non commerciale"):
        dm.download(spec, tmp_path, url=server)


def test_manifest_has_only_commercial_models() -> None:
    names = {m.name for m in dm.MODELS}
    assert names == {"yunet", "auraface-v1"}
    for model in dm.MODELS:
        assert model.license in {"MIT", "Apache-2.0"}
        assert not any(marker in model.filename.lower() for marker in dm.FORBIDDEN_MARKERS)
        assert len(model.sha256) == 64
        assert len(model.revision) == 40  # commit figé, jamais "main"


def test_verify_reports_missing_models(tmp_path: Path) -> None:
    assert dm.main(["--verify", "--dest", str(tmp_path)]) == 1
