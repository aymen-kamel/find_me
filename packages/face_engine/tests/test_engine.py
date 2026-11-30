"""Tests de face_engine sur CPU et GPU.

Tests exigés (étape 3) : 20 paires même personne / personnes différentes, visage absent,
plusieurs visages. Puis les briques : tuiles, NMS, alignement, qualité, flip TTA, lots.
"""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np
import pytest

from face_engine import create_engine
from face_engine.alignment import ARCFACE_TEMPLATE, align, similarity_transform
from face_engine.detection import DetectorConfig, YuNetDetector, nms, plan_regions
from face_engine.engine import AuraFaceEngine, models_dir
from face_engine.quality import LOW_QUALITY_MAX_PX, assess
from face_engine.types import Detection, Face, Image

FacePair = Any  # défini dans conftest.py (fixture lfw_pairs)


def dominant_face(faces: list[Face], image: Image) -> Face:
    """Visage le plus grand, à égalité le plus central (les images LFW sont centrées)."""
    h, w = image.shape[:2]

    def key(face: Face) -> tuple[float, float]:
        x, y, fw, fh = face.detection.bbox
        dist = float(np.hypot(x + fw / 2 - w / 2, y + fh / 2 - h / 2))
        return (face.detection.area, -dist)

    return max(faces, key=key)


def similarity(engine: AuraFaceEngine, pair: FacePair) -> float:
    faces_a = engine.analyze(pair.a)
    faces_b = engine.analyze(pair.b)
    assert faces_a and faces_b, "aucun visage détecté sur une image LFW"
    va = dominant_face(faces_a, pair.a).embedding
    vb = dominant_face(faces_b, pair.b).embedding
    return float(va @ vb)


def test_same_person_scores_higher_than_different_people(
    engine: AuraFaceEngine, lfw_pairs: list[FacePair]
) -> None:
    sims = [(similarity(engine, p), p.same) for p in lfw_pairs]
    same = [s for s, is_same in sims if is_same]
    diff = [s for s, is_same in sims if not is_same]
    assert len(same) == 10 and len(diff) == 10
    # Aucun seuil inventé : on exige seulement que chaque paire « même personne » soit plus
    # proche que chaque paire « personnes différentes ».
    assert min(same) > max(diff), f"même={sorted(same)} différentes={sorted(diff)}"


def test_no_face_returns_nothing(engine: AuraFaceEngine) -> None:
    rng = np.random.default_rng(0)
    gradient = np.tile(np.linspace(0, 255, 640, dtype=np.uint8), (480, 1))
    image = cv2.merge([gradient, gradient[::-1], gradient])
    image = cv2.add(image, rng.integers(0, 30, image.shape, dtype=np.uint8))
    assert engine.detect(image) == []
    assert engine.analyze(image) == []


def _two_faces(pairs: list[FacePair]) -> Image:
    """Deux visages LFW de personnes différentes posés côte à côte sur un fond neutre."""
    pair = next(p for p in pairs if not p.same)
    canvas = np.full((400, 900, 3), 128, dtype=np.uint8)
    canvas[75:225, 100:250] = pair.a[50:200, 50:200]
    canvas[125:275, 600:750] = pair.b[50:200, 50:200]
    return canvas


def test_multiple_faces_are_all_found(engine: AuraFaceEngine, lfw_pairs: list[FacePair]) -> None:
    image = _two_faces(lfw_pairs)
    faces = engine.analyze(image)
    assert len(faces) == 2
    centers = sorted(float(f.detection.bbox[0] + f.detection.bbox[2] / 2) for f in faces)
    assert centers[0] < 300 < 550 < centers[1]
    # Deux personnes différentes : leurs embeddings ne doivent pas être confondus.
    assert float(faces[0].embedding @ faces[1].embedding) < 0.99


def test_face_output_contract(engine: AuraFaceEngine, lfw_pairs: list[FacePair]) -> None:
    face = dominant_face(engine.analyze(lfw_pairs[0].a), lfw_pairs[0].a)
    assert face.embedding.shape == (512,)
    assert face.embedding.dtype == np.float32
    assert np.linalg.norm(face.embedding) == pytest.approx(1.0, abs=1e-4)
    assert face.model_version == "auraface-v1"
    assert 0.0 <= face.quality.score <= 1.0
    assert face.detection.landmarks.shape == (5, 2)


def test_cpu_and_gpu_agree(
    cpu_engine: AuraFaceEngine, engine: AuraFaceEngine, lfw_pairs: list[FacePair]
) -> None:
    image = lfw_pairs[0].a
    crop = cpu_engine.align(image, dominant_face(cpu_engine.analyze(image), image).detection)
    v_cpu = cpu_engine.embed([crop])[0]
    v_dev = engine.embed([crop])[0]
    assert float(v_cpu @ v_dev) > 0.999


def test_research_engine_is_refused_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ENABLE_RESEARCH_MODELS", raising=False)
    with pytest.raises(PermissionError, match="non commerciale"):
        create_engine("insightface")


# --- Planification des passes -------------------------------------------------------------


def test_small_image_has_single_full_resolution_pass() -> None:
    regions = plan_regions(1200, 800, DetectorConfig())
    assert regions[0].scale == 1.0
    assert all(r.w == 1200 and r.h == 800 for r in regions)


def test_large_image_gets_main_pass_and_overlapping_tiles() -> None:
    cfg = DetectorConfig()
    regions = plan_regions(6000, 4000, cfg)
    main = regions[0]
    assert max(main.w, main.h) * main.scale == pytest.approx(cfg.main_long_side)
    tiles = [r for r in regions if (r.w, r.h) != (6000, 4000)]
    assert len(tiles) == 4
    # Les tuiles couvrent toute l'image et se recouvrent d'au moins 15 % de la moitié.
    assert min(t.x for t in tiles) == 0 and max(t.x + t.w for t in tiles) == 6000
    assert min(t.y for t in tiles) == 0 and max(t.y + t.h for t in tiles) == 4000
    left = min(tiles, key=lambda t: t.x)
    right = max(tiles, key=lambda t: t.x)
    assert left.x + left.w - right.x >= int(3000 * cfg.tile_overlap)


def test_no_tiles_below_trigger() -> None:
    assert all(r.w == 2900 for r in plan_regions(2900, 2000, DetectorConfig()))


def _det(x: float, y: float, w: float, score: float) -> Detection:
    return Detection(
        bbox=np.array([x, y, w, w], dtype=np.float32),
        landmarks=np.zeros((5, 2), dtype=np.float32),
        score=score,
    )


def test_nms_merges_duplicates_and_keeps_best() -> None:
    merged = nms(
        [_det(100, 100, 50, 0.7), _det(102, 101, 50, 0.9), _det(400, 100, 50, 0.8)], 0.6, 0.3
    )
    assert [d.score for d in merged] == [0.9, 0.8]


# --- Alignement ----------------------------------------------------------------------------


def test_similarity_transform_recovers_known_transform() -> None:
    angle, scale, tx, ty = np.deg2rad(20), 2.5, 300.0, 120.0
    rot = scale * np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    src = (ARCFACE_TEMPLATE @ rot.T + [tx, ty]).astype(np.float32)
    matrix = similarity_transform(src, ARCFACE_TEMPLATE)
    mapped = src @ matrix[:, :2].T + matrix[:, 2]
    assert np.abs(mapped - ARCFACE_TEMPLATE).max() < 1e-3


def test_aligned_crop_puts_landmarks_on_template(
    cpu_engine: AuraFaceEngine, lfw_pairs: list[FacePair]
) -> None:
    image = lfw_pairs[0].a
    det = dominant_face(cpu_engine.analyze(image), image).detection
    crop = align(image, det.landmarks)
    assert crop.shape == (112, 112, 3) and crop.dtype == np.uint8
    matrix = similarity_transform(det.landmarks, ARCFACE_TEMPLATE)
    mapped = det.landmarks @ matrix[:, :2].T + matrix[:, 2]
    assert np.abs(mapped - ARCFACE_TEMPLATE).max() < 8  # repères réels, pas un gabarit parfait


# --- Embedding --------------------------------------------------------------------------------


def _crop(engine: AuraFaceEngine, pair: FacePair) -> np.ndarray:
    det = dominant_face(engine.analyze(pair.a), pair.a).detection
    return engine.align(pair.a, det)


def test_flip_tta_is_mirror_invariant(engine: AuraFaceEngine, lfw_pairs: list[FacePair]) -> None:
    crop = _crop(engine, lfw_pairs[0])
    mirrored = np.ascontiguousarray(crop[:, ::-1])
    v1, v2 = engine.embed([crop, mirrored])
    assert float(v1 @ v2) == pytest.approx(1.0, abs=1e-4)
    # Sans TTA, le miroir donne un vecteur différent : le TTA change bien quelque chose.
    w1, w2 = engine.embed([crop, mirrored], flip_tta=False)
    assert float(w1 @ w2) < 0.9999


def test_batches_match_single_embeddings(engine: AuraFaceEngine, lfw_pairs: list[FacePair]) -> None:
    crops = [_crop(engine, p) for p in lfw_pairs[:5]] * 8  # 40 crops : plus d'un lot de 32
    batched = engine.embed(crops)
    singles = np.stack([engine.embed([c])[0] for c in crops[:5]])
    assert batched.shape == (40, 512)
    assert np.abs(batched[:5] - singles).max() < 1e-3
    assert np.abs(batched[5:10] - singles).max() < 1e-3


def test_embed_rejects_unaligned_input(cpu_engine: AuraFaceEngine) -> None:
    with pytest.raises(ValueError, match="112"):
        cpu_engine.embed([np.zeros((100, 100, 3), dtype=np.uint8)])
    assert cpu_engine.embed([]).shape == (0, 512)


# --- Qualité ----------------------------------------------------------------------------------


def test_blur_lowers_quality(cpu_engine: AuraFaceEngine, lfw_pairs: list[FacePair]) -> None:
    image = lfw_pairs[0].a
    det = dominant_face(cpu_engine.analyze(image), image).detection
    crop = cpu_engine.align(image, det)
    blurred = cv2.GaussianBlur(crop, (0, 0), 3)
    sharp_q = assess(crop, det)
    blur_q = assess(blurred, det)
    assert blur_q.sharpness < sharp_q.sharpness
    assert blur_q.score < sharp_q.score


def test_small_face_is_flagged_low_quality() -> None:
    crop = np.full((112, 112, 3), 128, dtype=np.uint8)
    small = _det(0, 0, LOW_QUALITY_MAX_PX - 1, 0.9)
    big = _det(0, 0, 150, 0.9)
    assert assess(crop, small).low_quality is True
    assert assess(crop, big).low_quality is False


# --- Détection en tuiles sur une vraie photo -------------------------------------------------


def test_tiles_find_small_face_in_large_photo(
    cpu_engine: AuraFaceEngine, lfw_pairs: list[FacePair]
) -> None:
    # 36 px dans une photo 6000x4000 : environ 12 px après réduction à 1920, trop petit pour
    # la passe principale, mais environ 27 px dans une tuile.
    size, x0, y0 = 36, 4500, 2900
    face = cv2.resize(lfw_pairs[0].a[60:190, 60:190], (size, size), interpolation=cv2.INTER_AREA)
    canvas = np.full((4000, 6000, 3), 110, dtype=np.uint8)
    canvas[y0 : y0 + size, x0 : x0 + size] = face

    def found_face(detections: list[Detection]) -> bool:
        cx, cy = x0 + size / 2, y0 + size / 2
        return any(
            abs(d.bbox[0] + d.bbox[2] / 2 - cx) < size
            and abs(d.bbox[1] + d.bbox[3] / 2 - cy) < size
            for d in detections
        )

    assert found_face(cpu_engine.detect(canvas)), "le petit visage n'a pas été trouvé"

    plain = YuNetDetector(
        models_dir() / "yunet" / "face_detection_yunet_2023mar.onnx",
        DetectorConfig(tile_trigger_side=10_000),
    )
    assert not found_face(plain.detect(canvas)), "trouvé aussi sans tuiles : le test ne prouve rien"
