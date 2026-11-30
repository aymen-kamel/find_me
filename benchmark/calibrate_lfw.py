"""Calibration PROVISOIRE des seuils t_high / t_low sur LFW, en attendant le benchmark (étape 5).

Même méthode que la spec (docs/SPEC.md, « Recherche par selfie » C.4) :
- t_high : similarité au-delà de laquelle 0,1 % des paires de personnes différentes passent ;
- t_low  : idem à 1 %.
Mais sur LFW (personnalités, photos de presse), pas sur des événements tunisiens : les valeurs
seront remplacées par celles du vrai benchmark.

Usage : uv run python benchmark/calibrate_lfw.py [--max-images 4000] [--write]
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml

from face_engine import AuraFaceEngine
from face_engine.thresholds import THRESHOLDS_PATH

FPR_HIGH = 0.001
FPR_LOW = 0.01


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-images", type=int, default=4000)
    parser.add_argument("--per-person", type=int, default=4)
    parser.add_argument("--write", action="store_true", help=f"écrit {THRESHOLDS_PATH}")
    args = parser.parse_args(argv)

    from sklearn.datasets import fetch_lfw_pairs, get_data_home

    root = Path(get_data_home()) / "lfw_home" / "lfw_funneled"
    if not root.is_dir():
        fetch_lfw_pairs(subset="test", resize=0.05)  # télécharge LFW, sans tout charger en mémoire
    people = sorted(d for d in root.iterdir() if d.is_dir() and len(list(d.glob("*.jpg"))) >= 2)
    rng = np.random.default_rng(0)
    chosen: list[tuple[int, Path]] = []
    for label in rng.permutation(len(people)):
        files = sorted(people[label].glob("*.jpg"))[: args.per_person]
        chosen.extend((int(label), f) for f in files)
        if len(chosen) >= args.max_images:
            break

    engine = AuraFaceEngine()
    print(f"{len(chosen)} images, moteur sur {engine.device}", file=sys.stderr)
    vectors, labels = [], []
    for n, (label, file) in enumerate(chosen):
        bgr = cv2.imread(str(file), cv2.IMREAD_COLOR)
        faces = engine.analyze(bgr)
        if faces:
            w = bgr.shape[1]
            best = max(
                faces,
                key=lambda f: (
                    f.detection.area
                    - abs(f.detection.bbox[0] + f.detection.bbox[2] / 2 - w / 2) * 10
                ),
            )
            vectors.append(best.embedding)
            labels.append(label)
        if n % 500 == 0:
            print(f"  {n}/{len(chosen)}", file=sys.stderr)

    emb = np.stack(vectors)
    lab = np.array(labels)
    sims = emb @ emb.T
    upper = np.triu_indices(len(lab), k=1)
    same = lab[upper[0]] == lab[upper[1]]
    pos, neg = sims[upper][same], sims[upper][~same]

    t_high = float(np.quantile(neg, 1 - FPR_HIGH))
    t_low = float(np.quantile(neg, 1 - FPR_LOW))
    report = {
        "images": len(lab),
        "paires_meme_personne": int(pos.size),
        "paires_differentes": int(neg.size),
        "t_high": round(t_high, 4),
        "t_low": round(t_low, 4),
        "rappel_a_t_high": round(float((pos >= t_high).mean()), 4),
        "rappel_a_t_low": round(float((pos >= t_low).mean()), 4),
    }
    print(yaml.safe_dump(report, allow_unicode=True, sort_keys=False))

    if args.write:
        doc = {
            engine.model_version: {
                "t_high": report["t_high"],
                "t_low": report["t_low"],
                "provisional": True,
                "source": (
                    f"LFW ({report['images']} images, {report['paires_differentes']} paires "
                    f"différentes) : FPR {FPR_HIGH:.1%} / {FPR_LOW:.0%}. "
                    "À remplacer par le benchmark de l'étape 5."
                ),
                "recall_at_t_high": report["rappel_a_t_high"],
                "recall_at_t_low": report["rappel_a_t_low"],
                "calibrated_on": dt.date.today().isoformat(),
            }
        }
        header = (
            "# Seuils de similarité cosinus, par version de modèle (docs/SPEC.md C.4).\n"
            "# Généré par benchmark/calibrate_lfw.py — ne pas éditer à la main.\n"
        )
        Path(THRESHOLDS_PATH).write_text(
            header + yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8"
        )
        print(f"écrit : {THRESHOLDS_PATH}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
