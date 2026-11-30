"""Étape 4 — outil local « trouve-moi ».

Tests exigés : sur un dossier de test, les bons fichiers sont copiés, les originaux restent
intacts, et un 2e passage est incrémental.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

import cv2
import numpy as np
import pytest

from face_engine.cli import main as cli_main
from face_engine.engine import AuraFaceEngine
from face_engine.find import MAYBE_DIRNAME, find_me, rank_photos
from face_engine.imageio import load_image
from face_engine.selfie import SelfieError, query_embedding
from face_engine.thresholds import Thresholds, load_thresholds
from face_engine.types import Image

LfwPeople = object  # défini dans conftest.py

ME = "Colin_Powell"


def _write_jpg(path: Path, image: Image) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, buf = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 95])
    assert ok
    path.write_bytes(buf.tobytes())


def _selfie(image: Image) -> Image:
    # Les photos LFW sont petites (visage d'environ 100 px) : on simule un selfie de téléphone.
    return cv2.resize(image, None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC)


def _snapshot(root: Path) -> dict[str, tuple[str, int]]:
    return {
        p.relative_to(root).as_posix(): (
            hashlib.sha256(p.read_bytes()).hexdigest(),
            p.stat().st_mtime_ns,
        )
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


@pytest.fixture
def album(tmp_path: Path, lfw_people: LfwPeople) -> dict[str, object]:
    """Dossier « Photos » : 4 photos de moi en sous-dossiers, 8 d'autres personnes, du bruit."""
    src = tmp_path / "Photos"
    mine = lfw_people[ME]
    others = [name for name in lfw_people.names(min_images=2) if name != ME][:8]

    my_files = [f"2024/mariage/IMG_{i:03d}.jpg" for i in range(1, 5)]
    for rel, img in zip(my_files, mine[1:5], strict=True):
        _write_jpg(src / rel, img)
    other_files = []
    for i, name in enumerate(others):
        rel = f"{'2024/soiree' if i % 2 else 'divers'}/autre_{i:02d}.jpg"
        _write_jpg(src / rel, lfw_people[name][0])
        other_files.append(rel)
    (src / "divers" / "casse.jpg").write_bytes(b"pas une image")
    (src / "divers" / "notes.txt").write_text("ignoré", encoding="utf-8")

    return {
        "src": src,
        "dst": tmp_path / "Mes photos",
        "index": tmp_path / "index" / "photos.sqlite",
        "selfie": _selfie(mine[0]),
        "mine": set(my_files),
        "others": set(other_files),
        "spare": mine[5:8],  # photos de moi ajoutées plus tard
        "stranger": lfw_people[others[-1]][1],
    }


@pytest.fixture(scope="module")
def thresholds() -> Thresholds:
    return load_thresholds("auraface-v1")


def _run(cpu_engine: AuraFaceEngine, album: dict[str, object], thresholds: Thresholds):  # type: ignore[no-untyped-def]
    query = query_embedding(cpu_engine, [album["selfie"]])  # type: ignore[list-item]
    return find_me(
        cpu_engine,
        query,
        album["src"],  # type: ignore[arg-type]
        album["dst"],  # type: ignore[arg-type]
        thresholds,
        index_path=album["index"],  # type: ignore[arg-type]
    )


def test_copies_my_photos_only_and_keeps_originals(
    cpu_engine: AuraFaceEngine, album: dict[str, object], thresholds: Thresholds
) -> None:
    src: Path = album["src"]  # type: ignore[assignment]
    dst: Path = album["dst"]  # type: ignore[assignment]
    before = _snapshot(src)

    result = _run(cpu_engine, album, thresholds)

    sure = {m.path for m in result.sure}
    maybe = {m.path for m in result.maybe}
    assert sure <= album["mine"], f"photos d'autres personnes en « sûr » : {sure - album['mine']}"  # type: ignore[operator]
    assert album["mine"] <= sure | maybe, "une de mes photos n'a pas été trouvée"  # type: ignore[operator]
    assert len(sure) >= 3
    assert not (maybe & album["others"]), "une autre personne en « peut-être »"  # type: ignore[operator]

    for rel in sure:
        assert (dst / rel).read_bytes() == (src / rel).read_bytes()
    for rel in maybe:
        assert (dst / MAYBE_DIRNAME / rel).is_file()
    assert {p.relative_to(dst).as_posix() for p in dst.rglob("*.jpg")} == sure | {
        f"{MAYBE_DIRNAME}/{r}" for r in maybe
    }

    # Originaux intacts : mêmes fichiers, mêmes octets, mêmes dates ; rien d'ajouté dans la source.
    assert _snapshot(src) == before
    assert result.stats.seen == 13 and result.stats.errors == 1
    assert result.index_path == album["index"]


def test_second_run_is_incremental(
    cpu_engine: AuraFaceEngine, album: dict[str, object], thresholds: Thresholds
) -> None:
    src: Path = album["src"]  # type: ignore[assignment]
    first = _run(cpu_engine, album, thresholds)
    assert first.stats.analyzed == 13

    second = _run(cpu_engine, album, thresholds)
    assert second.stats.analyzed == 0 and second.stats.skipped == 13
    assert second.copied == []  # déjà copiées
    assert {m.path for m in second.sure} == {m.path for m in first.sure}

    # Nouvelle photo de moi + une photo modifiée + une photo supprimée.
    _write_jpg(src / "2025/nouvelle.jpg", album["spare"][0])  # type: ignore[index]
    modified = src / "divers/autre_00.jpg"
    _write_jpg(modified, album["stranger"])  # type: ignore[arg-type]
    os.utime(modified, ns=(modified.stat().st_atime_ns, modified.stat().st_mtime_ns + 10**9))
    (src / "2024/soiree/autre_01.jpg").unlink()

    third = _run(cpu_engine, album, thresholds)
    assert third.stats.analyzed == 2
    assert third.stats.removed == 1
    assert "2025/nouvelle.jpg" in {m.path for m in third.sure + third.maybe}


def test_destination_inside_source_is_not_rescanned(
    cpu_engine: AuraFaceEngine, album: dict[str, object], thresholds: Thresholds
) -> None:
    album["dst"] = album["src"] / "Mes photos"  # type: ignore[operator]
    _run(cpu_engine, album, thresholds)
    again = _run(cpu_engine, album, thresholds)
    assert again.stats.seen == 13  # les copies ne sont pas réanalysées comme des originaux


def test_selfie_checks(cpu_engine: AuraFaceEngine, lfw_people: LfwPeople) -> None:
    blank = np.full((600, 600, 3), 90, dtype=np.uint8)
    with pytest.raises(SelfieError) as no_face:
        query_embedding(cpu_engine, [blank])
    assert no_face.value.reason == "no_face"

    a, b = lfw_people[ME][0], lfw_people["George_W_Bush"][0]
    two = _selfie(np.hstack([a, b]))
    with pytest.raises(SelfieError) as several:
        query_embedding(cpu_engine, [two])
    assert several.value.reason == "multiple_faces"

    with pytest.raises(SelfieError) as small:
        query_embedding(cpu_engine, [cv2.resize(a, None, fx=0.5, fy=0.5)])
    assert small.value.reason == "too_small"

    two_selfies = query_embedding(cpu_engine, [_selfie(a), _selfie(lfw_people[ME][1])])
    assert two_selfies.shape == (512,)
    assert np.linalg.norm(two_selfies) == pytest.approx(1.0, abs=1e-4)


def test_rank_photos_uses_best_face_and_both_thresholds() -> None:
    q = np.zeros(512, dtype=np.float32)
    q[0] = 1.0

    def vec(sim: float) -> np.ndarray:
        v = np.zeros(512, dtype=np.float32)
        v[0], v[1] = sim, np.sqrt(1 - sim**2)
        return v

    faces = [("a.jpg", vec(0.1)), ("a.jpg", vec(0.8)), ("b.jpg", vec(0.4)), ("c.jpg", vec(0.05))]
    sure, maybe = rank_photos(
        q, faces, Thresholds(t_high=0.5, t_low=0.3, provisional=True, source="")
    )
    assert [m.path for m in sure] == ["a.jpg"]
    assert sure[0].similarity == pytest.approx(0.8, abs=1e-5)
    assert [m.path for m in maybe] == ["b.jpg"]


def test_thresholds_come_from_config(tmp_path: Path) -> None:
    t = load_thresholds("auraface-v1")
    assert -1 < t.t_low <= t.t_high < 1
    with pytest.raises(KeyError):
        load_thresholds("modele-inconnu")
    bad = tmp_path / "t.yaml"
    bad.write_text("m:\n  t_high: 0.2\n  t_low: 0.5\n", encoding="utf-8")
    with pytest.raises(ValueError, match="incohérents"):
        load_thresholds("m", bad)


def test_exif_orientation_is_applied(tmp_path: Path, lfw_people: LfwPeople) -> None:
    from PIL import Image as PILImage

    img = lfw_people[ME][0]
    rotated = np.ascontiguousarray(np.rot90(img))  # stockée tournée, l'EXIF dit de la redresser
    pil = PILImage.fromarray(rotated[:, :, ::-1])
    exif = pil.getexif()
    exif[0x0112] = 6  # Orientation : rotation de 90° dans le sens horaire à l'affichage
    path = tmp_path / "tournée.jpg"
    pil.save(path, exif=exif, quality=95)
    loaded = load_image(path)
    assert loaded.shape == img.shape


def test_cli_end_to_end(
    album: dict[str, object], capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    selfie = tmp_path / "moi.jpg"
    _write_jpg(selfie, album["selfie"])  # type: ignore[arg-type]
    code = cli_main(
        [
            "find",
            "--selfie", str(selfie),
            "--src", str(album["src"]),
            "--dst", str(album["dst"]),
            "--index", str(album["index"]),
            "--device", "cpu",
        ]
    )  # fmt: skip
    out = capsys.readouterr().out
    assert code == 0
    assert "13 images vues" in out and "Tes photos" in out
    assert any(Path(album["dst"]).rglob("*.jpg"))  # type: ignore[arg-type]

    blank = tmp_path / "vide.jpg"
    _write_jpg(blank, np.full((400, 400, 3), 90, dtype=np.uint8))
    assert cli_main(["find", "--selfie", str(blank), "--src", str(album["src"]),
                     "--dst", str(album["dst"]), "--device", "cpu"]) == 3  # fmt: skip
