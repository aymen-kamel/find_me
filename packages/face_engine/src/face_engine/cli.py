"""Ligne de commande : `face_engine find --selfie moi.jpg --src D:/Photos --dst D:/Mes_photos`."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from face_engine.engine import AuraFaceEngine
from face_engine.find import MAYBE_DIRNAME, find_me
from face_engine.imageio import load_image
from face_engine.local_index import ScanStats
from face_engine.selfie import SelfieError, query_embedding
from face_engine.thresholds import Thresholds, load_thresholds


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="face_engine")
    sub = parser.add_subparsers(dest="command", required=True)

    find = sub.add_parser("find", help="copie les photos d'un dossier où tu apparais")
    find.add_argument(
        "--selfie",
        type=Path,
        action="append",
        required=True,
        help="photo de toi, de face (répétable jusqu'à 3 fois)",
    )
    find.add_argument(
        "--src", type=Path, required=True, help="dossier de photos (sous-dossiers inclus)"
    )
    find.add_argument("--dst", type=Path, required=True, help="dossier où copier tes photos")
    find.add_argument(
        "--no-maybe",
        action="store_true",
        help=f"ne pas copier les « peut-être » dans {MAYBE_DIRNAME}/",
    )
    find.add_argument("--dry-run", action="store_true", help="analyse et liste sans rien copier")
    find.add_argument("--index", type=Path, help="emplacement de l'index SQLite")
    find.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    find.add_argument("--t-high", type=float, help="remplace le seuil « sûr » de thresholds.yaml")
    find.add_argument("--t-low", type=float, help="remplace le seuil « peut-être »")
    return parser


def _progress(stats: ScanStats, path: Path) -> None:
    print(
        f"\r  {stats.analyzed} analysées ({stats.faces} visages) — {path.name[:40]:40}",
        end="",
        file=sys.stderr,
        flush=True,
    )


def run_find(args: argparse.Namespace) -> int:
    if not args.src.is_dir():
        print(f"Dossier introuvable : {args.src}", file=sys.stderr)
        return 2
    engine = AuraFaceEngine(device=args.device)
    base = load_thresholds(engine.model_version)
    thresholds = Thresholds(
        t_high=args.t_high if args.t_high is not None else base.t_high,
        t_low=args.t_low if args.t_low is not None else base.t_low,
        provisional=base.provisional,
        source=base.source,
    )
    if thresholds.provisional:
        print(f"Seuils provisoires ({thresholds.source})", file=sys.stderr)

    try:
        query = query_embedding(engine, [load_image(p) for p in args.selfie])
    except SelfieError as exc:
        print(f"Selfie refusé : {exc}", file=sys.stderr)
        return 3

    print(f"Analyse de {args.src} sur {engine.device}…", file=sys.stderr)
    start = time.perf_counter()
    result = find_me(
        engine,
        query,
        args.src,
        args.dst,
        thresholds,
        index_path=args.index,
        copy_maybe=not args.no_maybe,
        dry_run=args.dry_run,
        progress=_progress,
    )
    s = result.stats
    print(file=sys.stderr)
    print(
        f"{s.seen} images vues : {s.analyzed} analysées, {s.skipped} déjà indexées, "
        f"{s.errors} illisibles, {s.removed} retirées de l'index "
        f"({time.perf_counter() - start:.1f} s)."
    )
    print(f"Tes photos : {len(result.sure)} · peut-être : {len(result.maybe)}")
    if args.dry_run:
        for m in result.sure + result.maybe:
            print(f"  {'sûr' if m.sure else '???'}  {m.similarity:.3f}  {m.path}")
    else:
        print(f"{len(result.copied)} copiées dans {args.dst.resolve()}")
        if result.maybe and not args.no_maybe:
            print(f"Vérifie les « peut-être » dans {args.dst.resolve() / MAYBE_DIRNAME}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "find":
        return run_find(args)
    return 1  # pragma: no cover


if __name__ == "__main__":
    sys.exit(main())
