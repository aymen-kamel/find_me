# Modèles IA

Règle n°1 (docs/SPEC.md) : en reconnaissance faciale, la licence compte plus que le benchmark.
Seuls les modèles ci-dessous sont autorisés en production. Ils sont téléchargés dans `models/`
(hors git) par :

```sh
uv run python scripts/download_models.py           # télécharge ce qui manque
uv run python scripts/download_models.py --verify  # vérifie les empreintes
```

Chaque fichier est figé sur un commit Hugging Face et vérifié par SHA-256 ; un fichier dont
l'empreinte diffère est refusé et supprimé.

## Production

| Rôle | Modèle | Fichier | Licence des poids | Source (commit figé) | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| Détection + 5 repères | YuNet 2023mar (OpenCV Zoo) | `face_detection_yunet_2023mar.onnx` (0,2 Mo) | MIT | [opencv/face_detection_yunet@3cc26e7](https://huggingface.co/opencv/face_detection_yunet/tree/3cc26e7f1014a5ee5d74a42acee58bafc9d0a310) | `8f2383e4…2552fa4` |
| Reconnaissance (embedding 512-d) | AuraFace v1 (ResNet100, ArcFace) | `glintr100.onnx` (260,7 Mo) | Apache 2.0 | [fal/AuraFace-v1@af6d057](https://huggingface.co/fal/AuraFace-v1/tree/af6d057c9b0ec4071d4c49c80e3539258798b609) | `a7933ea5…ffe25c60` |

Empreintes complètes : `scripts/download_models.py`.

## Exclus du pack AuraFace

Le dépôt `fal/AuraFace-v1` contient d'autres fichiers qui ne sont **pas** téléchargés :

| Fichier | Raison |
| --- | --- |
| `scrfd_10g_bnkps.onnx` | Détecteur SCRFD d'InsightFace, licence non commerciale : remplacé par YuNet |
| `1k3d68.onnx`, `2d106det.onnx`, `genderage.onnx` | Inutiles au pipeline (repères denses, âge/genre) et d'origine InsightFace |

## Benchmark uniquement (jamais en prod)

InsightFace `buffalo_l` / `antelopev2`, SCRFD, AdaFace : poids non commerciaux. Utilisables
seulement en local pour la comparaison de l'étape 5, derrière `ENABLE_RESEARCH_MODELS=false`
par défaut, et jamais listés dans `scripts/download_models.py` (un test le vérifie).
