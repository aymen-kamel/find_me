# Plateforme photos d'événements (reconnaissance faciale)

Spec complète : docs/SPEC.md. La lire avant toute tâche. En cas de doute, la spec gagne.

## Stack
- apps/web : Next.js (App Router), TypeScript strict, Tailwind, next-intl (fr + ar RTL)
- apps/api : FastAPI, Python 3.12, Pydantic v2, SQLAlchemy 2, Alembic
- apps/worker : arq + Redis
- packages/face_engine : YuNet (OpenCV, MIT) + AuraFace v1 (Apache 2.0) en ONNX Runtime
- Postgres 16 + pgvector, Cloudflare R2 (RustFS en local : les images MinIO ne sont plus publiées)
- Python géré par uv (workspace à la racine, `uv.lock`) ; Node 22 pour le web

## Règles non négociables
- Jamais de modèle à licence non commerciale dans le code de prod (InsightFace buffalo_l, SCRFD, AdaFace : benchmark local uniquement, derrière ENABLE_RESEARCH_MODELS=false).
- L'image du selfie n'est jamais écrite sur disque ni dans R2 : mémoire uniquement, supprimée après l'embedding.
- Toute requête sur faces, photos, clusters filtre par event_id.
- Recherche vectorielle exacte par événement, pas d'index HNSW sur faces.embedding.
- Les seuils viennent de config/thresholds.yaml, jamais codés en dur.
- Montants en millimes (int). Paiement débloqué uniquement après vérification serveur.
- Secrets uniquement via variables d'environnement.

## Commandes
Sous Windows sans make : `.\make.ps1 <cible>` (mêmes cibles).
- make up        # docker compose : postgres, redis, s3, api, worker, web
- make models    # télécharge YuNet + AuraFace, vérifie SHA-256 (voir MODELS.md)
- make migrate   # alembic upgrade head
- make test      # pytest + vitest (les tests `integration` exigent make up)
- make lint      # ruff, mypy, eslint, tsc
- make e2e       # playwright
- make bench     # python benchmark/run.py

## Conventions
- Python : ruff + mypy strict, tests pytest pour chaque endpoint et chaque job.
- TS : eslint, composants serveur par défaut, textes via next-intl (aucune chaîne en dur).
- Une PR par tâche de la spec ; cocher la tâche dans docs/SPEC.md.
- Chaque embedding stocké porte model_version.

## Design
- Suivre la section « Design et expérience » de la spec : simple, moderne, aéré, une couleur d'accent, pas de dégradés ni d'emojis.
- Chaque écran gère les états vide, chargement, succès, erreur.

## Machine de dev
- Windows, GPU RTX 3050 Laptop (6 Go VRAM, relevé par nvidia-smi) : batch d'embedding ≤ 32, FP16.
- Le worker GPU tourne hors Docker sous Windows ; le conteneur worker est CPU.
- GPU : `uv sync --extra gpu` installe CUDA 13 + cuDNN 9 par pip (pas de CUDA Toolkit). Sans cet extra, face_engine tourne sur CPU.
- Le disque C: est presque plein : surveiller l'espace avant les gros téléchargements.
