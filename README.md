# find_me

Plateforme photos d'événements par reconnaissance faciale : le photographe uploade, l'invité
fait un selfie et reçoit seulement ses photos. Spec de référence : [docs/SPEC.md](docs/SPEC.md).
Règles pour Claude Code : [CLAUDE.md](CLAUDE.md).

## Structure

```
apps/web               Next.js (dashboard + pages invité)
apps/api               FastAPI
apps/worker            jobs arq (Redis)
packages/face_engine   YuNet + AuraFace v1 (ONNX Runtime)
benchmark              évaluation du modèle (données hors git)
infra                  docker-compose.yml, Dockerfiles
tests/integration      vérification des services Docker
```

## Prérequis

- Docker Desktop
- [uv](https://docs.astral.sh/uv/) (installe Python 3.12 tout seul)
- GPU NVIDIA (optionnel) : `uv sync --extra gpu`, puis `make models`
- Node.js 22

## Démarrer

Linux / macOS / CI :

```sh
make install   # uv sync + npm ci
make up        # postgres+pgvector, redis, s3 (RustFS), api, worker, web
make test      # pytest + vitest
make lint
```

Windows (sans make), mêmes cibles :

```powershell
.\make.ps1 install
.\make.ps1 up
.\make.ps1 test
```

Une fois lancé :

| Service | URL |
| --- | --- |
| Web | http://localhost:3000 |
| API (OpenAPI) | http://localhost:8000/docs |
| Console S3 | http://localhost:9001 |

Les identifiants locaux sont dans `.env` (copié depuis `.env.example`). Ne jamais committer `.env`.
