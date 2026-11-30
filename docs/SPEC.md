# Plateforme photos d'événements par reconnaissance faciale — Spec complète

Nov 30, 2026 · @Aymen Kamel

## Résumé et positionnement

Le produit : un photographe uploade les photos d'un événement, chaque invité scanne un QR code, prend un selfie et reçoit uniquement ses photos en quelques secondes. Le positionnement : l'outil de livraison et de vente de photos d'événements pensé pour la Tunisie (paiement en dinar, livraison WhatsApp, interface arabe/français), face à des concurrents internationaux génériques.

Ce document est la spec de référence. Il est écrit pour être donné tel quel à Claude Code, section par section (voir « Plan de build »).

### Proposition de valeur

| Acteur | Problème aujourd'hui | Ce que le produit apporte | Paie ? |
| --- | --- | --- | --- |
| Photographe / studio | Tri manuel, envoi par Drive/WhatsApp, clients qui réclament leurs photos pendant des semaines | Livraison automatique, galerie à sa marque, vente de photos, statistiques | Oui (abonnement ou par événement) |
| Organisateur (mariage, université, tournoi) | Les invités ne récupèrent jamais leurs photos, aucune visibilité sur les réseaux | QR code sur place, photos partagées le jour même, image de marque | Parfois (via le photographe) |
| Invité | Faire défiler 2 000 photos pour en trouver 5 | Selfie → ses photos en quelques secondes, sans compte | Non, sauf achat de photos HD |

### Principes de conception

1. Celui qui paie est le photographe ou l'organisateur, jamais l'invité par défaut.
2. Privacy by design : consentement, selfie supprimé après la recherche, événements isolés.
3. Licence commerciale propre dès le premier jour : aucun modèle « non-commercial » en production.
4. Web d'abord (PWA) : aucune installation d'app pour l'invité.
5. Tout tourne d'abord sur le PC local (RTX 3050 Ti), puis bascule vers le cloud quand les clients paient.

### Cibles du MVP

Ces valeurs sont des objectifs à valider par le benchmark, pas des mesures.

| Indicateur | Cible |
| --- | --- |
| Rappel (l'invité retrouve ses photos) | ≥ 95 % sur visages ≥ 80 px de large |
| Précision (pas de photos d'autres personnes) | ≥ 98 % dans les résultats « sûrs » |
| Temps de recherche après selfie | < 3 s |
| Traitement d'un événement de 1 000 photos | < 20 min sur le PC local |

Nom du produit : à définir. Ne pas reprendre « Moment Finder » ni son design.

## Marché et concurrents

Le selfie → ses photos est devenu un standard : une dizaine d'acteurs le proposent déjà. La différence se fait sur la livraison en direct, la vente de photos, la marque blanche, WhatsApp et le prix local. Aucun acteur trouvé n'est pensé pour la Tunisie (paiement en dinar, Konnect/Flouci), ce qui est l'angle d'attaque.

| Concurrent | Points forts | Modèle de prix observé |
| --- | --- | --- |
| [Kamero](https://kamero.ai/sell-photos) | Synchronisation FTP caméra → cloud en direct, marque blanche, vente de photos avec lots et remises | Vente : plan Starter 200 commandes/an à 100 $/an ; plus abonnement ou paiement par événement |
| [Cliqora](https://cliqora.com/compare/kamero-alternative) | Tri IA des photos, highlight reels, app desktop, FTP, livraison WhatsApp | 5 $ par événement ou à partir de 9 $/mois (selon leur page comparative) |
| [RealTime.Photos](https://slashdot.org/software/comparison/Instaproofs-vs-RealTime.Photos/) | Galerie en direct pendant l'événement | Par événement, de 49 € à 399 € |
| [Imagen](https://imagen-ai.com/valuable-tips/ai-facial-recognition-event-photography-delivery-2026/) | Paiement à l'usage | 0,32 $ par photo |
| [OPIC](https://creati.ai/fr/ai-tools/opic/) | Lien ou QR, selfie, crédits WhatsApp | Plan gratuit avec 5 Go et 5 crédits WhatsApp |
| [Fullfoto](https://www.getapp.com/all-software/a/fullfoto/) | E-commerce intégré, déploiement cloud ou réseau local | Non relevé |
| [SnapSeek](https://www.capterra.co.uk/software/1102338/SnapSeek) | Aucun téléchargement ni inscription pour l'invité | Non relevé |

### Ce que disent les chiffres de vente

Kamero, sur sa propre page, annonce que 10 à 25 % des invités achètent des photos quand la vente est promue, et que 30 à 40 % des ventes ont lieu dans les 48 h après l'événement ([source](https://amore-moments.kamero.ai/resources/instant-photo-sales-events)). Ce sont des chiffres d'éditeur, en Inde : à vérifier en Tunisie pendant les pilotes.

### Opportunité Tunisie

- Paiement : Konnect et Flouci acceptent cartes, e-DINAR et wallets en dinar ; aucun concurrent international ne les propose.
- Langue et canal : interface arabe/français, livraison WhatsApp (le canal que les Tunisiens utilisent déjà pour s'envoyer des photos).
- Prix : un prix par événement en dinar, adapté au budget d'un photographe local.
- Lien HeroScore : tournois de padel = premier terrain de test, avec photos + stats du match au même endroit.

Question ouverte : combien un photographe tunisien paierait-il par événement ? Hypothèse de départ à tester : 50 à 150 DT.

## Utilisateurs et parcours

Trois rôles : le photographe crée et alimente l'événement, l'invité retrouve ses photos, l'organisateur suit et partage. Un admin plateforme (nous) gère comptes et facturation.

### Photographe (compte requis)

1. S'inscrit (email + téléphone), configure sa marque : logo, couleurs, watermark, sous-domaine `studio.plateforme.tn`.
2. Crée un événement : nom, date, lieu, type (mariage, corporate, sport…), durée de conservation, visibilité (QR public, code d'accès, ou liste d'invités).
3. Uploade les photos : glisser-déposer web (reprise après coupure), ou dossier synchronisé / FTP pendant l'événement (mode live, phase 2).
4. Suit le traitement : photos reçues, visages détectés, personnes distinctes, erreurs.
5. Télécharge le QR code (affiche A4/A5 à sa marque) et le lien.
6. Optionnel : active la vente (prix par photo, lots, photo HD sans watermark après paiement).
7. Consulte les stats : visiteurs, selfies, téléchargements, ventes, revenus.

### Invité (aucun compte)

1. Scanne le QR → page de l'événement à la marque du photographe.
2. Lit et accepte le consentement (une phrase claire + lien vers la politique).
3. Prend un selfie via la caméra en direct (pas d'import depuis la galerie). Guidage à l'écran : visage centré, bonne lumière ; option : 2e prise légèrement de profil.
4. Voit « Tes photos » (sûres) et « C'est peut-être toi » (à confirmer d'un tap). Ses confirmations améliorent les résultats.
5. Télécharge (une photo ou un zip), partage, ou achète les versions HD.
6. Optionnel : laisse son numéro WhatsApp pour être notifié quand de nouvelles photos arrivent.
7. Peut demander à être retiré de la galerie (opt-out).

### Organisateur (accès invité par le photographe)

- Voit la galerie complète, les statistiques de participation, peut télécharger le pack complet.
- Peut afficher un mur de photos en direct (écran sur place, phase 3).

### Cas limites à gérer dès le MVP

- Selfie sans visage, plusieurs visages, visage trop sombre ou flou → message clair, nouvelle prise.
- Aucune photo trouvée → proposer une 2e prise et afficher le nombre de photos encore en traitement.
- Enfants : un parent cherche les photos de son enfant → à décider (voir Risques).
- Lunettes de soleil, masque, maquillage de mariée : le rappel baisse, la zone « peut-être » compense.

## Choix des modèles IA

Décision : YuNet pour la détection + AuraFace v1 pour la reconnaissance, les deux sous licence commerciale. Le meilleur modèle open source (InsightFace buffalo\_l) est plus précis, mais ses poids ne sont pas utilisables commercialement sans licence payée. On compense l'écart par le pipeline (clustering, multi-selfie, zone « peut-être »).

Règle n°1 : en reconnaissance faciale, la licence compte plus que le benchmark. Le code d'InsightFace est sous MIT, mais ses modèles pré-entraînés (buffalo\_l, antelopev2…) demandent une licence commerciale séparée ([InsightFace](https://www.insightface.ai/en/solutions/face-recognition-licensing)).

### Détection de visages

| Modèle | Licence des poids | Points clés | Verdict |
| --- | --- | --- | --- |
| [YuNet](https://huggingface.co/opencv/face_detection_yunet) (OpenCV Zoo) | MIT | Très léger, 5 points de repère (alignement), WIDER Face AP easy/medium/hard 0,884 / 0,866 / 0,750 | Production |
| SCRFD (InsightFace) | Non commercial sans licence | Plus précis sur petits visages | Benchmark seulement |
| RetinaFace (réimplémentations) | Variable selon le dépôt | Précis mais plus lourd | À vérifier au cas par cas |

Attention : le pack AuraFace embarque le détecteur SCRFD d'InsightFace ; il faut le remplacer par YuNet avant tout usage commercial ([Mixpeek](https://mixpeek.com/models/auraface-v1.md)).

Pour les petits visages (photos de groupe), YuNet détecte d'environ 10×10 à 300×300 px : on fait donc tourner la détection en tuiles sur les photos haute résolution (voir Pipeline).

### Reconnaissance (embedding)

| Option | Précision | Licence | Coût | Verdict |
| --- | --- | --- | --- | --- |
| [AuraFace v1](https://huggingface.co/fal/AuraFace-v1) (ResNet100, ArcFace) | Recall@1 0,927 contre 0,976 pour buffalo\_l sur le même jeu ([Mixpeek](https://mixpeek.com/models/auraface-v1.md)) ; 512 dimensions | Apache 2.0 | Gratuit | Production v1 |
| InsightFace buffalo\_l / antelopev2 | La référence open source | Licence commerciale à acheter (prix non public) | ? | Comparaison benchmark ; achat si l'écart est critique |
| InsightFace modèles fermés | Plus précis que l'open source selon l'éditeur | Commerciale | ? | Option quand le CA le justifie |
| AWS Rekognition / Face++ | Très haute | Commerciale | Payé par image | Option si on veut sous-traiter le ML (attention : données hors Tunisie) |
| SFace (OpenCV Zoo) | Plus faible | Licence à vérifier | Gratuit | Repli CPU très léger |
| AdaFace | Excellent sur visages flous | Poids non commerciaux | — | Exclu |

AuraFace s'utilise comme un pack InsightFace (même interface `FaceAnalysis`, même vecteur 512-d), donc changer de modèle plus tard = changer un fichier de config, à condition de recalculer les embeddings.

### Liveness (anti-usurpation du selfie)

Objectif : empêcher quelqu'un de chercher les photos d'une autre personne avec une photo d'écran.

- MVP : capture caméra en direct uniquement (`getUserMedia`, pas d'input fichier) + 2 images prises à \~1 s d'intervalle avec un léger mouvement demandé. Simple, sans modèle.
- Phase 2 : modèle anti-spoofing passif (ex. Silent-Face-Anti-Spoofing, licence à vérifier) ou service commercial (AWS Liveness).

### Architecture d'abstraction

Coder une interface `FaceEngine` avec trois implémentations interchangeables : `AuraFaceEngine` (prod), `InsightFaceEngine` (benchmark local uniquement, désactivé en prod par variable d'env) et `RekognitionEngine` (optionnel). Chaque embedding stocké porte le nom et la version du modèle.

## Pipeline IA détaillé

Deux flux : l'indexation (chaque photo uploadée) et la recherche (chaque selfie). La qualité vient surtout de trois choses : détection en tuiles pour les petits visages, clustering par événement, et recherche exacte (pas approximative) limitée à l'événement.

### A. Indexation d'une photo

1. **Réception** : l'original va dans R2 à `events/{event_id}/orig/{photo_id}.jpg`. Correction de l'orientation EXIF. Hash SHA-256 pour ignorer les doublons. Lecture de la date de prise de vue (EXIF) pour le tri.
2. **Variantes** : miniature 400 px WebP, aperçu 1600 px WebP avec watermark du photographe. L'original n'est jamais servi sans autorisation (achat ou option « téléchargement libre »).
3. **Détection** :
   - Passe principale : image redimensionnée à 1920 px de côté long.
   - Passe en tuiles si l'image dépasse 3000 px : 2×2 tuiles avec 15 % de recouvrement, pour attraper les petits visages des photos de groupe.
   - Fusion des détections par NMS. Seuil de score de détection : à calibrer (départ 0,6).
4. **Alignement** : transformation de similarité sur les 5 points de repère vers le gabarit ArcFace 112×112.
5. **Score de qualité** (0 à 1) par visage, combinaison de : taille du visage en px, netteté (variance du Laplacien sur le crop aligné), pose estimée depuis les repères (lacet), score du détecteur. Les visages < 40 px sont stockés mais marqués `low_quality`.
6. **Embedding** : AuraFace en ONNX Runtime (CUDA), par lots de 32 à 64 crops, en FP16. Moyenne de l'embedding du crop et de son miroir horizontal (flip TTA), puis normalisation L2.
7. **Stockage** : une ligne `faces` par visage (photo, bbox, repères, qualité, vecteur 512, version du modèle).

### B. Clustering par événement

But : regrouper tous les visages d'une même personne, pour qu'un selfie qui trouve 3 photos de face récupère aussi ses photos de profil ou floues.

1. Déclenchement : 2 minutes après la dernière photo reçue (debounce), puis à la clôture de l'événement.
2. Les visages de bonne qualité forment les noyaux : HDBSCAN sur distance cosinus, `min_cluster_size = 2`.
3. Les visages de faible qualité sont rattachés au cluster le plus proche seulement si la similarité au centroïde dépasse un seuil strict ; sinon ils restent seuls.
4. Contrôle de pureté : un cluster dont deux visages sont trop dissemblables est scindé (agglomératif). Risque connu : à un événement, deux personnes proches peuvent être fusionnées ([arXiv 2309.01092](https://arxiv.org/pdf/2309.01092)). On reste donc conservateur.
5. Les nouvelles photos arrivant ensuite sont rattachées aux clusters existants par centroïde ; reclustering complet à la clôture.

### C. Recherche par selfie

1. **Contrôle du selfie** : exactement un visage dominant, ≥ 120 px, qualité suffisante ; sinon refus avec la raison (trop sombre, flou, plusieurs visages).
2. **Vecteur requête** : embedding (avec flip TTA) ; s'il y a 2 ou 3 selfies, moyenne puis normalisation.
3. **Recherche exacte dans l'événement** : `WHERE event_id = $1 ORDER BY embedding <=> $q LIMIT 500`, avec index B-tree sur `event_id` et sans index HNSW. Sans index vectoriel, pgvector fait une recherche exacte à rappel parfait ([pgvector](https://pgxn.org/dist/vector/0.7.0/)), et un HNSW combiné à un filtre fait baisser le rappel ([démonstration](https://dev.to/mongodb/no-pre-filtering-in-pgvector-means-reduced-ann-recall-1aa1)). Un événement dépasse rarement quelques dizaines de milliers de visages : le scan exact reste rapide.
4. **Deux seuils** sur la similarité cosinus : `t_high` (sûr) et `t_low` (peut-être). Valeurs calibrées sur le benchmark : `t_high` au point où le taux de faux positifs atteint 0,1 %, `t_low` à 1 %. Ne pas inventer de valeurs avant le benchmark.
5. **Expansion par cluster** : si au moins 2 visages d'un cluster sont « sûrs », toutes les photos du cluster passent en « sûr » ; si un seul, en « peut-être ».
6. **Expansion de requête** : moyenne du selfie et des 5 meilleurs résultats sûrs, puis 2e recherche. Aide pour les photos de profil.
7. **Retour de l'invité** : chaque « oui c'est moi » ajoute ce visage à la requête ; chaque « non » l'exclut. Stocké dans la session.
8. **Résultat** : photos dédupliquées, triées par heure de prise de vue, deux sections (sûres / peut-être).
9. **Effacement** : l'image du selfie est supprimée dès que l'embedding est calculé. L'embedding requête reste en session 24 h (ou jusqu'à la fin de l'événement si l'invité a demandé les notifications WhatsApp), puis il est supprimé.

### D. Fonctions IA des phases suivantes

- **Co-occurrence** : les personnes souvent photographiées avec l'invité aident à classer les cas « peut-être ».
- **Tri automatique** (culling) : signaler les photos floues et les yeux fermés au photographe.
- **OCR de dossard** pour les courses et tournois (ex. PaddleOCR, licence à vérifier) : recherche par numéro en plus du selfie.
- **Mur live** : affichage des nouvelles photos sur un écran pendant l'événement.

## Architecture système et stack technique

Un monorepo, trois services (web, API, worker IA) et trois briques gérées (Postgres, Redis, R2). Le worker IA tire ses jobs de Redis : il peut donc tourner sur le PC local (RTX 3050 Ti) sans ouvrir de port, puis sur un GPU cloud plus tard sans changer le code.

&#91;embedded content: architecture · 9 composants\]

Les photos montent directement du navigateur vers R2 par URL signée ; l'API ne fait que créer le job. La recherche selfie est synchrone (< 3 s), l'indexation est asynchrone.

### Stack

| Couche | Choix | Raison |
| --- | --- | --- |
| Frontend | Next.js (App Router), TypeScript, Tailwind, PWA, next-intl (français + arabe RTL) | Une seule base pour dashboard et page invité ; pas d'app store |
| API | FastAPI, Python 3.12, Pydantic v2, SQLAlchemy 2, Alembic | Le ML est en Python ; typage fort |
| Jobs | Redis + arq (Celery en alternative) | Async, simple, retries |
| IA | onnxruntime-gpu, OpenCV (YuNet), NumPy, scikit-learn (HDBSCAN) | Tout en ONNX, portable CPU/GPU |
| Base de données | Postgres 16 + pgvector (Supabase en prod, Docker en local) | Données + vecteurs au même endroit, multi-tenant |
| Stockage | Cloudflare R2 (API S3, boto3), MinIO en local | Pas de frais de sortie, crucial pour des photos |
| Images | pyvips ou Pillow, sortie WebP | Variantes rapides |
| Auth | Supabase Auth pour les photographes ; session anonyme signée pour les invités | Pas de compte invité |
| Paiement | Konnect + Flouci (REST + webhook) | Dinar, cartes locales, e-DINAR, wallets |
| Messages | WhatsApp Cloud API (templates utility) | Canal habituel des invités |
| Observabilité | Sentry, logs JSON structurés | Débogage en prod |

### Structure du dépôt

```
/apps/web            Next.js (dashboard + pages invité)
/apps/api            FastAPI (routes, modèles, migrations)
/apps/worker         jobs arq : index_photo, cluster_event, purge
/packages/face_engine  interface FaceEngine + AuraFaceEngine, YuNet, qualité
/benchmark           scripts d'évaluation + jeu de test annoté (hors git)
/infra               docker-compose.yml, Dockerfiles, .env.example
```

### Environnements

- **Local** : `docker compose up` lance Postgres+pgvector, Redis, MinIO, API, worker (GPU via NVIDIA Container Toolkit ou worker lancé hors Docker sous Windows) et le web.
- **Pilotes** : web sur Vercel, API sur un petit VPS, base Supabase, R2, worker sur le PC local.
- **Croissance** : worker sur GPU serverless (Modal ou RunPod), plusieurs workers en parallèle.

## Modèle de données et API

Neuf tables. Toute table liée à un événement porte `event_id`, et chaque requête filtre dessus : c'est la garantie d'isolation entre clients. Les vecteurs restent dans Postgres (pgvector), les fichiers dans R2.

### Schéma SQL (Postgres 16 + pgvector)

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE studios (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  owner_user_id uuid NOT NULL,            -- Supabase auth.users
  name text NOT NULL,
  slug text UNIQUE NOT NULL,              -- sous-domaine
  logo_key text, primary_color text, watermark_key text,
  plan text NOT NULL DEFAULT 'free',
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE events (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  studio_id uuid NOT NULL REFERENCES studios(id),
  name text NOT NULL, event_date date, venue text, kind text,
  public_code text UNIQUE NOT NULL,       -- dans l'URL du QR
  access_mode text NOT NULL DEFAULT 'qr', -- qr | code | guest_list
  access_pin text,
  status text NOT NULL DEFAULT 'draft',   -- draft | live | closed | purged
  retention_days int NOT NULL DEFAULT 60,
  sales_enabled bool NOT NULL DEFAULT false,
  price_per_photo_millimes int, bundle_price_millimes int,
  free_download bool NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  purge_at timestamptz
);

CREATE TABLE photos (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id uuid NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  sha256 text NOT NULL,
  orig_key text NOT NULL, thumb_key text, preview_key text,
  width int, height int, taken_at timestamptz,
  status text NOT NULL DEFAULT 'uploaded', -- uploaded | processing | indexed | failed
  face_count int, error text,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (event_id, sha256)
);
CREATE INDEX ON photos (event_id, status);

CREATE TABLE clusters (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id uuid NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  centroid vector(512) NOT NULL,
  size int NOT NULL,
  model_version text NOT NULL
);
CREATE INDEX ON clusters (event_id);

CREATE TABLE faces (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id uuid NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  photo_id uuid NOT NULL REFERENCES photos(id) ON DELETE CASCADE,
  bbox real[4] NOT NULL, landmarks real[10] NOT NULL,
  det_score real NOT NULL, quality real NOT NULL,
  low_quality bool NOT NULL DEFAULT false,
  embedding vector(512) NOT NULL,         -- normalisé L2
  model_version text NOT NULL,            -- ex. 'auraface-v1'
  cluster_id uuid REFERENCES clusters(id) ON DELETE SET NULL,
  hidden bool NOT NULL DEFAULT false      -- opt-out
);
CREATE INDEX ON faces (event_id);         -- pas d'index HNSW : recherche exacte par événement
CREATE INDEX ON faces (cluster_id);

CREATE TABLE guest_sessions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id uuid NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  consent_at timestamptz NOT NULL,
  query_embedding vector(512),            -- jamais l'image du selfie
  confirmed_face_ids uuid[] NOT NULL DEFAULT '{}',
  rejected_face_ids uuid[] NOT NULL DEFAULT '{}',
  whatsapp_e164 text,                     -- seulement si opt-in
  expires_at timestamptz NOT NULL
);

CREATE TABLE orders (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id uuid NOT NULL REFERENCES events(id),
  session_id uuid REFERENCES guest_sessions(id),
  photo_ids uuid[] NOT NULL,
  amount_millimes int NOT NULL,
  provider text NOT NULL,                 -- konnect | flouci
  provider_ref text, status text NOT NULL DEFAULT 'pending', -- pending | paid | failed | refunded
  buyer_phone text, buyer_email text,
  created_at timestamptz NOT NULL DEFAULT now(), paid_at timestamptz
);

CREATE TABLE optout_requests (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id uuid NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  face_ids uuid[] NOT NULL, created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE audit_log (
  id bigserial PRIMARY KEY, actor text NOT NULL, action text NOT NULL,
  event_id uuid, details jsonb, created_at timestamptz NOT NULL DEFAULT now()
);
```

Montants en millimes (entier) : 1 DT = 1 000 millimes, comme l'API Flouci. Requête de recherche type :

```sql
SELECT f.id, f.photo_id, f.cluster_id, 1 - (f.embedding <=> $2) AS sim
FROM faces f
WHERE f.event_id = $1 AND NOT f.hidden
ORDER BY f.embedding <=> $2
LIMIT 500;
```

### API REST (préfixe /v1)

| Méthode et route | Rôle | Accès |
| --- | --- | --- |
| `POST /studios` · `PATCH /studios/me` | Créer / modifier son studio et sa marque | Photographe |
| `POST /events` · `GET /events` · `PATCH /events/{id}` | Gérer ses événements | Photographe |
| `POST /events/{id}/uploads` | Demander N URLs d'upload signées (R2) | Photographe |
| `POST /events/{id}/uploads/complete` | Confirmer les fichiers uploadés → jobs d'indexation | Photographe |
| `GET /events/{id}/progress` | Photos reçues, indexées, en erreur, visages, personnes | Photographe |
| `GET /events/{id}/qr` | QR code PNG/PDF à la marque | Photographe |
| `GET /events/{id}/stats` | Visites, selfies, téléchargements, ventes | Photographe |
| `POST /events/{id}/close` | Clôturer → reclustering final | Photographe |
| `GET /e/{public_code}` | Infos publiques de l'événement (nom, marque) | Public |
| `POST /e/{public_code}/sessions` | Créer une session invité avec consentement | Public |
| `POST /sessions/{id}/selfie` | Envoyer 1 à 3 images → résultats sûrs / peut-être | Session |
| `POST /sessions/{id}/feedback` | « C'est moi » / « Ce n'est pas moi » | Session |
| `GET /sessions/{id}/photos` | Résultats courants (URLs signées courte durée) | Session |
| `POST /sessions/{id}/download` | Zip des photos autorisées | Session |
| `POST /sessions/{id}/notify` | Opt-in WhatsApp | Session |
| `POST /sessions/{id}/optout` | Demander le retrait de ses visages | Session |
| `DELETE /sessions/{id}` | Effacer immédiatement sa session | Session |
| `POST /orders` | Créer une commande → URL de paiement Konnect ou Flouci | Session |
| `POST /webhooks/konnect` · `POST /webhooks/flouci` | Confirmation de paiement (vérifiée côté serveur) | Fournisseur |

Règles : limite de débit sur `/selfie` (ex. 10 par session et par heure), URLs de fichiers signées avec expiration de quelques minutes, jamais d'ID d'événement interne exposé publiquement (seulement `public_code`).

## Frontend : pages et écrans

Deux espaces dans la même app Next.js : le dashboard photographe (desktop d'abord) et la page invité (mobile d'abord, à la marque du studio). Toute l'interface existe en français et en arabe (RTL) dès le MVP.

### Dashboard photographe

| Route | Contenu |
| --- | --- |
| `/login`, `/signup` | Email + mot de passe ou lien magique |
| `/studio/settings` | Nom, logo, couleur, watermark (aperçu en direct), sous-domaine |
| `/events` | Liste des événements : statut, nombre de photos, visites, ventes |
| `/events/new` | Formulaire : nom, date, lieu, type, accès, conservation, vente |
| `/events/[id]` | Onglets : Upload · Photos · Personnes (clusters) · QR · Ventes · Stats · Réglages |
| `/events/[id]/upload` | Glisser-déposer de centaines de fichiers, uploads parallèles (4 à 6), reprise après coupure, barre de progression par fichier et totale |
| `/billing` | Plan, factures, paiements reçus |

### Page invité (`/e/[code]`)

1. **Accueil** : bannière et logo du studio, nom de l'événement, bouton « Trouver mes photos », choix de langue.
2. **Consentement** : texte court, case à cocher, lien vers la politique.
3. **Caméra** : flux `getUserMedia` caméra frontale, ovale de cadrage, détection côté client légère pour guider (visage centré, lumière), capture automatique quand c'est bon.
4. **Recherche** : animation d'attente (< 3 s visées).
5. **Résultats** : grille « Tes photos », puis « C'est peut-être toi ? » avec boutons oui/non ; sélection multiple ; télécharger, partager, acheter.
6. **Visionneuse** : plein écran, swipe, téléchargement de la photo.
7. **Panier et paiement** (si vente active) : récapitulatif, redirection Konnect/Flouci, retour avec téléchargement HD.
8. **Notifications** : « Préviens-moi sur WhatsApp quand il y a de nouvelles photos ».
9. **Mes données** : supprimer ma session, demander mon retrait de la galerie.

### Exigences UX

- Page invité utilisable sur un Android d'entrée de gamme en 4G : images en WebP, chargement progressif, poids initial < 300 Ko.
- Pas de compte, pas d'app : du QR aux résultats en moins de 30 secondes.
- Messages d'erreur humains en français et en arabe (« Trop sombre, rapproche-toi d'une lumière »).
- Accessibilité : contrastes AA, boutons de 44 px minimum.

## Design et expérience

Le produit doit paraître simple, calme et sûr : beaucoup d'espace blanc, une seule couleur d'accent, des textes courts et concrets. Les photos des clients sont la vedette, l'interface s'efface.

### Principes

1. Une action principale par écran, un seul bouton plein.
2. Les photos prennent toute la place ; l'interface reste neutre (blanc, gris, une couleur d'accent).
3. Chaque texte dit ce qui se passe ou quoi faire, en moins de 12 mots.
4. Tout fonctionne d'une main sur téléphone pour l'invité, au clavier sur ordinateur pour le photographe.
5. Français et arabe au même niveau de qualité (RTL réel, pas un miroir approximatif).

### Fondations visuelles

| Élément | Choix |
| --- | --- |
| Composants | shadcn/ui (Radix) + Tailwind, personnalisés, jamais laissés par défaut |
| Typographie | Inter (latin) + IBM Plex Sans Arabic (arabe) ; tailles 14 / 16 / 20 / 28 / 40 |
| Couleurs | Fond blanc et gris très clair, texte presque noir, une couleur d'accent (à choisir avec la marque) ; mode sombre automatique |
| Arrondis | 12 px cartes et boutons, 16 px feuilles mobiles, photos 8 px |
| Espacement | Grille de 4 px, sections aérées (32 à 64 px) |
| Icônes | Lucide, trait fin, toujours avec un libellé si l'action n'est pas évidente |
| Mouvement | Transitions courtes (150 à 200 ms), apparition progressive des photos trouvées ; respecter « réduire les animations » |
| Marque du studio | Logo et couleur d'accent du photographe appliqués à la page invité |

### À éviter (anti « AI slop »)

- Dégradés violet-bleu, effets de verre, blobs 3D, étoiles « ✨ IA ».
- Accroches vides (« Libérez la puissance de l'IA », « Révolutionnez vos événements »).
- Emojis dans l'interface, majuscules partout, trois icônes en cartes identiques sur la page d'accueil.
- Textes générés non relus : chaque libellé est écrit et relu en français et en arabe.
- Chiffres inventés sur la landing (« 10 000 photographes nous font confiance »).

### États à dessiner pour chaque écran

Vide, chargement, succès, erreur, hors ligne. Exemple page invité : « Aucune photo de toi pour l'instant. 340 photos sont encore en traitement, reviens dans 10 minutes. »

### Landing page

Une seule page : titre concret (« Vos invités retrouvent leurs photos avec un selfie »), démo animée réelle du parcours, trois étapes, prix en dinar, bouton « Créer un événement gratuit », FAQ confidentialité.

## Privacy, sécurité, conformité

Les données faciales sont des données biométriques : c'est le premier risque juridique et le premier argument de confiance. Règle : on garde le minimum, le moins longtemps possible, et l'invité contrôle.

### Cadre légal (à valider avec un juriste)

- **Tunisie** : la loi organique n° 2004-63 du 27 juillet 2004 reste le texte en vigueur ([Tunisie Numérique](https://www.tunisienumerique.com/protection-des-donnees-personnelles/)). Un nouveau projet de loi organique a été déposé en juillet 2025 et était encore examiné au Parlement en février 2026 ([Business News](https://businessnews.com.tn/2026/02/27/donnees-personnelles-le-parlement-se-penche-sur-la-modernisation-de-la-legislation-tunisienne/1390118/)) ; il prévoit des amendes allant jusqu'à 200 000 DT ([AllAfrica](https://fr.allafrica.com/stories/202508050456.html)). Point à clarifier : déclaration ou autorisation préalable auprès de l'INPDP pour un traitement biométrique.
- **Clients européens plus tard** : RGPD, article 9 (données biométriques) → consentement explicite, analyse d'impact (AIPD).
- **Rôles** : le photographe est responsable du traitement pour ses événements, la plateforme est sous-traitante. À écrire dans les CGU et un contrat de traitement.

### Mesures techniques

- [ ] Selfie : capture caméra en direct uniquement, image supprimée dès le calcul de l'embedding, jamais écrite sur disque ni dans R2.
- [ ] Consentement horodaté dans `guest_sessions` avant tout traitement du selfie.
- [ ] Embedding requête : expiration 24 h par défaut (job de purge horaire).
- [ ] Isolation : aucune recherche hors de l'événement ; aucun endpoint « rechercher partout ».
- [ ] Purge automatique de l'événement à `purge_at` : photos R2, visages, clusters, sessions.
- [ ] Opt-out : l'invité masque ses visages ; ses photos disparaissent de la recherche des autres.
- [ ] URLs de fichiers signées, expiration courte ; buckets R2 privés.
- [ ] Limite de débit sur le selfie et sur la création de sessions (anti-scraping).
- [ ] Option « code d'accès » ou liste d'invités pour les événements privés.
- [ ] Chiffrement au repos (Supabase et R2 le font par défaut) et en transit (TLS partout).
- [ ] Journal d'audit : création, purge, export, opt-out.
- [ ] Secrets uniquement en variables d'environnement, jamais dans le dépôt.

### Mineurs

Les mariages et événements scolaires contiennent des enfants. Décision à prendre avant les pilotes : option par événement « pas de recherche faciale » (galerie classique), et texte de consentement adapté quand un parent cherche pour son enfant.

### Documents à rédiger

- Politique de confidentialité (français + arabe) et texte de consentement de l'écran invité.
- CGU photographe avec contrat de sous-traitance.
- Affiche QR avec mention légale courte (« Recherche par reconnaissance faciale, selfie supprimé immédiatement »).

## Paiements, WhatsApp et coûts

Le MVP coûte presque 0 $ en local ; une fois en vente, compter environ 35 à 70 $ par mois d'infrastructure fixe, plus un coût GPU et WhatsApp proportionnel à l'usage.

### Paiement en dinar

Implémenter une interface `PaymentProvider` (`create_payment`, `verify_payment`, `handle_webhook`) avec deux implémentations :

| Fournisseur | Ce qu'il accepte | Intégration |
| --- | --- | --- |
| [Konnect](https://github.com/machour/konnect) | Cartes bancaires, wallet, e-DINAR ; licence de facilitateur de paiement de la Banque centrale | `init-payment` renvoie une `payUrl` + `paymentRef`, webhook de confirmation, sandbox disponible |
| [Flouci](https://docs.flouci.com/) | Wallets Flouci et autres wallets agréés, cartes bancaires, cartes postales ; facilitateur agréé par la Banque centrale | API REST, authentification par clés publique/privée, compte développeur avec sandbox |

Règles : ne jamais débloquer les photos HD sur la seule redirection de succès, toujours vérifier le paiement côté serveur (webhook ou appel `verify`). Modèle économique à tester : le photographe fixe le prix, la plateforme prend une commission.

### Livraison WhatsApp

- WhatsApp Cloud API, messages « utility » sur template approuvé : « 12 nouvelles photos de toi sont disponibles : \[lien\] ».
- Facturation par message livré, selon le pays et la catégorie ([Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)). Depuis le 1er octobre 2026, les messages utility sont facturés même dans la fenêtre de service de 24 h ([SleekFlow](https://help.sleekflow.io/en_US/daftar-harga)).
- Le tarif exact pour la Tunisie est à relever sur la grille Meta avant de fixer les prix. Pour limiter le coût : un seul message par invité et par événement, envoyé groupé.

### Coûts d'infrastructure

| Poste | Local / démo | Pilotes et vente (par mois) |
| --- | --- | --- |
| Base Supabase | 0 $ (Docker local) | À partir de 25 $ (Pro), plus usage ([Supabase](https://supabase.com/pricing)) |
| Stockage R2 | 0 $ (MinIO) | 10 Go gratuits, puis 0,015 $/Go-mois, sortie gratuite ([Cloudflare](https://developers.cloudflare.com/r2/pricing/)) |
| GPU | 0 $ (RTX 3050 Ti) | Modal : T4 0,59 $/h, L4 0,80 $/h, facturé à la seconde, 30 $ de crédits offerts par mois sur Starter ([Modal](https://modal.com/pricing)) |
| API + Redis | 0 $ | VPS ou Railway : environ 10 à 40 $ (estimation) |
| Web | 0 $ | Vercel gratuit au début |
| Domaine | — | Environ 10 à 20 $ par an |

Exemple de calcul GPU : si un événement de 1 000 photos prend 15 minutes sur un T4 (à mesurer), le coût est d'environ 0,15 $. Le coût marginal par événement est donc dominé par le stockage et WhatsApp, pas par l'IA.

## Évaluation et benchmark du modèle

Le benchmark se fait avant tout le reste : il décide si AuraFace suffit et fixe les seuils `t_high` / `t_low`. Sans lui, les seuils seraient inventés.

### Jeu de test

- 2 à 3 vrais événements tunisiens (mariage, soirée universitaire, tournoi de padel), 500 à 1 500 photos chacun, avec l'accord du photographe et des personnes annotées.
- 30 à 50 personnes annotées par événement : pour chacune, la liste exacte des photos où elle apparaît (outil d'annotation simple : clusters proposés automatiquement, correction à la main).
- Pour chaque personne annotée : 2 à 3 selfies pris au téléphone dans des conditions différentes de l'événement.
- Conditions à couvrir : intérieur sombre, flash, groupe, profil, lunettes, hijab, maquillage de mariée, enfants (si autorisé).
- Données hors git, chiffrées, supprimées après le benchmark.

### Métriques

| Métrique | Définition | Cible |
| --- | --- | --- |
| Rappel par personne | Photos trouvées / photos où elle apparaît | ≥ 95 % (visages ≥ 80 px) |
| Précision « sûres » | Photos correctes / photos affichées en « sûres » | ≥ 98 % |
| Taux de « peut-être » utiles | Part des « peut-être » qui sont vraiment la personne | Mesurée, sans cible |
| Pureté des clusters | Part des clusters qui ne contiennent qu'une personne | ≥ 97 % |
| Débit d'indexation | Photos par minute sur RTX 3050 Ti puis T4 | Mesuré |
| Latence de recherche | Selfie reçu → résultats, p95 | < 3 s |

Les résultats sont découpés par taille de visage (< 40 px, 40–80 px, > 80 px) et par condition.

### Expériences à lancer

1. YuNet + AuraFace, recherche simple (référence).
2. - détection en tuiles.
3. - flip TTA.
4. - expansion par cluster.
5. - expansion de requête.
6. - multi-selfie (2 puis 3).
7. Comparaison avec buffalo\_l (InsightFace) sur le même pipeline, en local, pour mesurer l'écart réel.

### Décision après le benchmark

- AuraFace + pipeline atteint les cibles → on construit dessus.
- Écart > 3 points de rappel avec buffalo\_l sur visages ≥ 80 px → demander un devis de licence InsightFace, ou tester AWS Rekognition.
- Les seuils retenus sont écrits dans la config, versionnés avec le nom du modèle.

Livrable : un script `benchmark/run.py` qui produit un rapport (tableau + courbes rappel/précision par seuil) et le fichier `thresholds.yaml`.

## Extension : « Trouve-moi dans ce lien »

Un invité a reçu les photos d'un événement par un lien (Google Drive, Dropbox, WeTransfer…). Il colle le lien sur la plateforme, prend un selfie, et reçoit seulement ses photos. Le photographe n'a rien à faire : c'est le mode « invité d'abord », et un canal d'acquisition (chaque lien collé est un photographe à convertir).

### Parcours

1. L'invité colle le lien et accepte le consentement.
2. Selfie en direct (même contrôle que la page événement).
3. La plateforme reconnaît la source, liste les images du dossier et les analyse.
4. Les résultats arrivent au fil de l'eau (« 12 photos trouvées, 640 / 1 200 analysées »).
5. L'invité télécharge ses photos (zip) ou les enregistre dans son propre Drive.
6. Les photos sans son visage ne sont ni copiées ni gardées : elles restent dans le lien d'origine.

### Sources prises en charge

| Source | Accès | Priorité |
| --- | --- | --- |
| Dossier Google Drive partagé « toute personne disposant du lien » | Drive API avec clé API : lister les fichiers du dossier (`'<folderId>' in parents`, `mimeType contains 'image/'`), puis les télécharger. Pas d'OAuth utilisateur. À valider sur un dossier test. | MVP de l'extension |
| Dossier Drive restreint à des personnes nommées | Connexion Google de l'invité + Google Picker (`drive.file`) pour sélectionner le dossier partagé avec lui ; éviter `drive.readonly` (scope restreint, vérification + audit de sécurité) | Phase suivante |
| Lien Dropbox partagé | API Dropbox des liens partagés (application Dropbox à créer) | Phase suivante |
| WeTransfer, autres services de transfert | Pas d'API officielle connue pour le destinataire (à vérifier) ; lien souvent temporaire. Repli : l'invité télécharge le zip puis le dépose sur la plateforme | Repli |
| Zip ou dossier depuis le téléphone | Upload direct, ou analyse sur l'appareil plus tard | Repli universel |
| Album partagé Google Photos | Pas d'accès API aux albums d'autres personnes | Non supporté |

Règle : ne jamais contourner une protection (scraping de page, lien expiré, mot de passe). Si la source ne s'ouvre pas par une voie officielle, proposer le repli zip.

### Traitement

- Job `scan_link` dans la file Redis, worker GPU identique à l'indexation (même `FaceEngine`, mêmes seuils).
- Analyse sur une version réduite (environ 1 024 px côté long, miniature de la source si disponible) ; le fichier original n'est récupéré que pour les photos trouvées.
- Images traitées en mémoire, jamais écrites sur disque ni dans R2 quand elles ne contiennent pas l'invité.
- Résultats poussés au navigateur (Server-Sent Events) pendant l'analyse ; limite par lien (ex. 5 000 images) et par invité.

### Cache par dossier (décision à prendre)

Si 50 invités du même mariage collent le même lien, refaire 50 fois l'analyse coûte cher et lent. Option : garder l'index du dossier (embeddings + identifiants de fichiers, pas les photos) 7 jours, clé = identifiant du dossier. Le premier invité attend quelques minutes, les suivants ont leurs résultats en secondes. Contrepartie : on garde temporairement des données faciales de personnes qui n'ont rien demandé. À trancher avec l'avis juridique ; par défaut, pas de cache.

### Boucle de croissance

Quand un même dossier est utilisé par plusieurs invités, la page de résultats propose : « Tu es le photographe ? Crée ton événement officiel gratuitement. » Le photographe récupère alors un événement à sa marque, avec les stats, et le cache devient légitime (il est responsable du traitement).

### Modèle de données et API

```sql
CREATE TABLE link_scans (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source text NOT NULL,              -- gdrive_public | gdrive_picker | dropbox | zip
  source_ref text NOT NULL,          -- identifiant du dossier, jamais le lien complet en clair dans les logs
  session_id uuid NOT NULL,
  status text NOT NULL DEFAULT 'queued', -- queued | scanning | done | failed
  total int, scanned int NOT NULL DEFAULT 0,
  matched_file_ids text[] NOT NULL DEFAULT '{}',
  error text,
  created_at timestamptz NOT NULL DEFAULT now(),
  expires_at timestamptz NOT NULL
);
```

| Route | Rôle |
| --- | --- |
| `POST /link-sessions` | Consentement + lien → session invité, source détectée |
| `POST /link-sessions/{id}/selfie` | Selfie → lance `scan_link` |
| `GET /link-sessions/{id}/stream` | Progression et résultats en direct (SSE) |
| `POST /link-sessions/{id}/download` | Zip des photos trouvées |
| `DELETE /link-sessions/{id}` | Tout effacer immédiatement |

### Tâches (phase 2b, après le MVP)

- [ ] Parseur de liens (Drive dossier/fichier, Dropbox, WeTransfer → message de repli).
- [ ] Client Drive public par clé API + test sur un dossier de 1 000 photos.
- [ ] Job `scan_link` + SSE + page de résultats.
- [ ] Repli upload zip.
- [ ] Écran « Tu es le photographe ? ».

Acceptation : un dossier Drive public de 1 000 photos est analysé en moins de 15 minutes sur le PC local (à mesurer), avec les mêmes rappel et précision que le benchmark ; après `DELETE`, plus aucune donnée liée à la session n'existe.

## Extension : dossier local sur le PC

Quelqu'un a déjà un dossier de milliers de photos sur son PC et veut en extraire toutes celles où il apparaît. Décision : l'analyse tourne sur son PC, pas sur nos serveurs. Les photos ne quittent jamais la machine : zéro upload, zéro coût serveur, et le problème de données biométriques de tiers disparaît presque.

### Parcours

1. L'utilisateur ouvre la page « Mes photos sur mon PC » et fait son selfie.
2. Il choisit le dossier source (sous-dossiers inclus) et un dossier de destination.
3. L'analyse tourne localement, avec progression et premiers résultats en direct.
4. Il vérifie les « peut-être », puis valide.
5. Les photos trouvées sont copiées dans le dossier de destination (ex. `Mes photos - Aymen`). Les originaux ne sont ni déplacés ni modifiés.

### Deux versions

| Version | Comment | Avantages | Limites |
| --- | --- | --- | --- |
| Web, dans le navigateur | File System Access API (`showDirectoryPicker`) pour lire le dossier et écrire le dossier de destination ; ONNX Runtime Web avec WebGPU pour YuNet + AuraFace | Aucune installation, même code que la page invité | Chrome et Edge sur ordinateur uniquement ; modèle à télécharger la première fois (ResNet100 : environ 130 Mo en FP16, à mesurer) ; plus lent qu'en natif |
| App desktop | Tauri (ou Electron) + moteur Python/ONNX Runtime GPU, réutilise `packages/face_engine` | Rapide sur GPU, gère des dizaines de milliers de photos, peut surveiller le dossier | Installation, build Windows/macOS à maintenir |

Ordre conseillé : prototype en script Python local (réutilise le code du benchmark), puis version web, puis app desktop si la demande existe.

### Traitement

- Formats : JPEG, PNG, HEIC (conversion), WebP ; ignorer vidéos et fichiers système.
- Analyse sur une version réduite à 1 600 px côté long (détection en tuiles au-delà si l'image est très grande), copie de l'original seulement en cas de correspondance.
- Index local (SQLite ou IndexedDB) : chemin, date de modification, embeddings. Au prochain lancement, seules les nouvelles photos sont analysées.
- Clustering local du dossier, comme pour un événement : il récupère les photos de profil et floues.
- Bonus possible : « trier tout le dossier par personne », puisque les clusters existent déjà.
- Aucune donnée envoyée au serveur, sauf télémétrie anonyme opt-in (nombre de photos, durée).

### Tâches

- [ ] Script CLI `face_engine find --selfie moi.jpg --src D:/Photos --dst D:/Mes_photos` (prototype, phase 0 ou 1).
- [ ] Export des modèles en ONNX compatible WebGPU, test de vitesse dans Chrome sur la RTX 3050 Ti et sur un PC sans GPU dédié.
- [ ] Page web locale avec `showDirectoryPicker`, index IndexedDB, copie vers le dossier de destination.
- [ ] App desktop (plus tard, si la version web est trop lente).

Acceptation : sur un dossier de 5 000 photos, le script trouve les photos de l'utilisateur avec le rappel et la précision du benchmark, ne modifie aucun original, et une 2e exécution n'analyse que les nouveaux fichiers.

## Plan de build pour Claude Code

Cinq phases, chacune découpée en tâches qu'on donne une par une à Claude Code, avec des critères d'acceptation vérifiables. On ne passe à la phase suivante qu'une fois la porte franchie. Durées indicatives, à temps partiel.

&#91;embedded content: feuille de route · 5 phases, 3 portes\]

La phase 0 est accentuée : elle décide du modèle et des seuils dont dépend tout le reste.

### Phase 0 — Benchmark

- [ ] `packages/face_engine` : interface `FaceEngine` (`detect`, `align`, `embed`, `quality`), implémentation YuNet + AuraFace en ONNX Runtime GPU.
- [ ] Détection en tuiles + NMS, flip TTA, score de qualité.
- [ ] Outil d'annotation minimal (Streamlit ou page locale) : clusters proposés, correction manuelle, export JSON.
- [ ] `benchmark/run.py` : les 7 expériences de la section Évaluation, rapport HTML + `thresholds.yaml`.

Acceptation : le rapport affiche rappel et précision par expérience et par taille de visage ; un test unitaire vérifie qu'un même visage donne une similarité > celle de deux personnes différentes sur 20 paires connues.

### Phase 1 — Fondations et indexation

- [ ] Monorepo, `docker-compose.yml` (Postgres+pgvector, Redis, MinIO), `.env.example`, Makefile.
- [ ] API FastAPI : config, migrations Alembic du schéma complet, auth Supabase pour les photographes.
- [ ] Endpoints studios et événements ; URLs d'upload signées ; `uploads/complete`.
- [ ] Worker arq `index_photo` : téléchargement R2, EXIF, variantes WebP + watermark, détection, embeddings, insertion `faces`, statut photo.
- [ ] Worker `cluster_event` (debounce 2 min + clôture) ; `purge` horaire.
- [ ] Tests : pytest sur l'API (base de test), test d'intégration upload → indexé avec 10 photos d'exemple.

Acceptation : uploader 200 photos via l'API, toutes passent à `indexed` sans erreur, `GET /progress` est juste, relancer le worker ne crée pas de doublons.

### Phase 2 — MVP invité et dashboard

- [ ] Next.js : i18n français/arabe (RTL), thème à la marque du studio.
- [ ] Dashboard : liste et création d'événements, page upload (parallèle, reprise), progression, QR (PNG + PDF A5), réglages de marque.
- [ ] Page invité : accueil, consentement, caméra en direct avec guidage, résultats sûrs / peut-être, feedback, visionneuse, téléchargement et zip.
- [ ] Endpoint `/selfie` complet : contrôle, recherche exacte, seuils de `thresholds.yaml`, expansion cluster et requête.
- [ ] Effacement du selfie, limite de débit, opt-out, suppression de session.
- [ ] Tests end-to-end Playwright : parcours invité avec une image de test injectée dans la caméra.

Acceptation (porte « MVP complet ») : sur un événement de test de 500 photos, un invité obtient ses photos en < 3 s après le selfie depuis un téléphone Android en 4G ; les cibles du benchmark sont tenues ; aucune image de selfie ne subsiste sur disque ou dans R2.

### Phase 3 — Pilotes

- [ ] Déploiement : web sur Vercel, API sur VPS, Supabase, R2, worker sur le PC local.
- [ ] Sentry, sauvegardes de la base, page de statut simple.
- [ ] Stats photographe (visites, selfies, téléchargements).
- [ ] Formulaire de feedback dans la page invité (« Il manque des photos ? »).

Acceptation (porte « clients payants ») : 3 à 5 événements réels traités, au moins 2 à 3 photographes prêts à payer le prix testé.

### Phase 4 — Vente et croissance

- [ ] `PaymentProvider` Konnect + Flouci, panier, webhooks, déblocage HD.
- [ ] Notifications WhatsApp (template utility).
- [ ] Mode live : dossier synchronisé ou FTP → indexation au fil de l'eau.
- [ ] Worker GPU serverless (Modal) en plus du PC local.
- [ ] Ensuite : tri automatique, OCR de dossard, mur live, intégration HeroScore.

## Étapes Claude Code, pas à pas

Le projet est découpé en 18 étapes. Une étape = une session Claude Code = une PR, avec ses tests. On ne lance l'étape suivante que quand la précédente est « terminée » selon sa colonne de fin, CI au vert.

| # | Étape | Livrable | Tests exigés | Terminée quand |
| --- | --- | --- | --- | --- |
| 1 | Socle du dépôt | Monorepo, Docker Compose, Makefile, CI GitHub Actions (lint + tests), CLAUDE.md, docs/SPEC.md | CI tourne sur une PR vide | `make up` et `make test` passent |
| 2 | Modèles IA | `scripts/download_models.py` : YuNet (OpenCV Zoo) et le fichier de reconnaissance AuraFace v1 (Hugging Face `fal/AuraFace-v1`, sans le détecteur SCRFD) ; empreintes SHA-256 ; `MODELS.md` avec licences | Le script refuse un fichier dont l'empreinte ne correspond pas | Modèles en place, licences documentées |
| 3 | `face_engine` | detect, align, embed, quality, tuiles, flip TTA ; interface `FaceEngine` | Unitaires : 20 paires même personne / personnes différentes, visage absent, plusieurs visages | Tous les tests verts sur CPU et GPU |
| 4 | Outil local « trouve-moi » | CLI `face_engine find --selfie --src --dst`, index SQLite incrémental | Dossier de test : bons fichiers copiés, originaux intacts, 2e passage incrémental | Aymen retrouve ses photos sur son PC |
| 5 | Benchmark | Outil d'annotation, `benchmark/run.py`, rapport, `thresholds.yaml` | Mini jeu de régression en CI : échec si le rappel baisse | Cibles atteintes ou décision licence |
| 6 | Clustering | Module HDBSCAN + contrôle de pureté | Jeu synthétique : pureté ≥ 97 % | Intégré au CLI et au worker |
| 7 | Base et API | Schéma, migrations, auth Supabase, endpoints studios/événements | pytest sur chaque endpoint, isolation entre studios | Doc OpenAPI complète |
| 8 | Upload et indexation | URLs signées R2/MinIO, worker `index_photo`, variantes, progression | Intégration : 200 photos indexées, pas de doublon | Critère de la phase 1 |
| 9 | Recherche selfie | Sessions, consentement, `/selfie`, seuils, expansions, feedback, opt-out | Test vie privée : aucun fichier selfie sur disque ni R2 ; limite de débit | p95 < 3 s sur 500 photos |
| 10 | Design system web | Tokens, composants shadcn personnalisés, i18n fr/ar RTL, mode sombre | Captures Playwright fr et ar, contrôle accessibilité (axe) | Page de référence des composants validée |
| 11 | Dashboard photographe | Événements, upload, progression, QR, marque, stats | E2E : créer un événement et uploader 50 photos | Parcours complet sans erreur |
| 12 | Page invité | Accueil, consentement, caméra, résultats, visionneuse, zip | E2E avec fausse caméra Chrome (vidéo de test) | Du QR aux photos en < 30 s |
| 13 | Mise en ligne pilotes | Vercel, VPS, Supabase, R2, worker local, Sentry, sauvegardes | Test de fumée après déploiement, test de charge sur `/selfie` | Premier événement réel traité |
| 14 | Extension lien partagé | Drive public, SSE, repli zip, écran « Tu es le photographe ? » | Dossier Drive test de 1 000 photos | Critère de la section extension |
| 15 | Extension dossier PC (web) | `showDirectoryPicker`, ONNX Runtime Web + WebGPU, IndexedDB | Mêmes résultats que le CLI sur le même dossier | Fonctionne dans Chrome et Edge |
| 16 | Paiements | `PaymentProvider` Konnect + Flouci, panier, webhooks, HD | Sandbox des deux fournisseurs, webhook rejoué sans double déblocage | Achat test de bout en bout |
| 17 | WhatsApp | Template utility, opt-in, envoi groupé | Envoi vers un numéro test | Notification reçue |
| 18 | Mode live et GPU cloud | Dossier synchronisé / FTP, worker Modal | Indexation au fil de l'eau sur 100 photos | Photos visibles pendant l'événement |

### Stratégie de test (toutes étapes)

- **Unitaires** : pytest (Python), Vitest (web).
- **Intégration** : services réels dans Docker (Postgres, Redis, MinIO), jamais de mocks pour la base.
- **IA** : jeu de régression figé (photos autorisées) ; la CI échoue si rappel ou précision baissent de plus d'un point.
- **Bout en bout** : Playwright, avec la fausse caméra de Chrome alimentée par une vidéo de selfie.
- **Vie privée** : tests qui vérifient l'effacement du selfie, la purge et l'isolation entre événements.
- **Visuel** : captures Playwright des écrans clés en français et en arabe, comparées à chaque PR.

### Prompt type pour chaque étape

```text
Lis CLAUDE.md et docs/SPEC.md.
On fait l'étape <numéro> — <nom> (section « Étapes Claude Code, pas à pas »).
1. Résume ce que tu vas livrer et la liste des fichiers. Attends mon OK.
2. Écris d'abord les tests de la colonne « Tests exigés », puis le code.
3. Lance tous les tests et corrige jusqu'au vert.
4. Pour une étape d'interface : respecte la section « Design et expérience », fais des captures en français et en arabe et montre-les moi.
5. Vérifie le critère « Terminée quand » et coche l'étape dans docs/SPEC.md.
Ne commence pas l'étape suivante.
```

Conseil : utiliser le mode Plan de Claude Code au début de chaque étape, et faire une revue de la PR (relire le diff, lancer l'app) avant de fusionner.

## Risques et décisions ouvertes

Le plus gros risque n'est pas technique : c'est que les photographes ne paient pas. Viennent ensuite le juridique (biométrie) et la qualité sur des photos difficiles.

| Risque | Impact | Parade |
| --- | --- | --- |
| Les photographes ne paient pas | Pas de business | Pilotes payants avant la phase 4 ; abandonner ou pivoter si moins de 2 clients |
| Cadre légal biométrique flou en Tunisie | Amende, blocage | Avis juridique avant lancement, privacy by design, consentement explicite |
| Rappel insuffisant (sombre, profil, flou) | Invités déçus | Benchmark, zone « peut-être », multi-selfie, licence InsightFace si besoin |
| Faux positif (photo d'une autre personne affichée) | Atteinte à la vie privée | Seuil « sûr » strict, clusters conservateurs, opt-out |
| Recherche des photos d'autrui | Atteinte à la vie privée | Caméra en direct, liveness, code d'accès, limite de débit |
| Saisonnalité (mariages en été) | Revenus irréguliers | Viser aussi corporate, universités, sport |
| PC local en panne pendant un événement | Retard de livraison | Worker cloud de secours dès les pilotes |
| Concurrent international qui baisse ses prix | Pression sur les marges | Local : dinar, WhatsApp, support, langue |

### Décisions à prendre

- [ ] Nom du produit et domaine.
- [ ] Prix de test : par événement, abonnement, ou commission sur les ventes.
- [ ] Politique pour les mineurs.
- [ ] Projet séparé ou module de HeroScore.
- [ ] Achat d'une licence InsightFace selon le résultat du benchmark.

## CLAUDE.md et prompt de démarrage

Mode d'emploi : exporter ce document en Markdown, le placer dans le dépôt sous `docs/SPEC.md`, créer le `CLAUDE.md` ci-dessous à la racine, puis donner à Claude Code une phase à la fois avec le prompt de démarrage.

### Contenu de CLAUDE.md

```markdown
# Plateforme photos d'événements (reconnaissance faciale)

Spec complète : docs/SPEC.md. La lire avant toute tâche. En cas de doute, la spec gagne.

## Stack
- apps/web : Next.js (App Router), TypeScript strict, Tailwind, next-intl (fr + ar RTL)
- apps/api : FastAPI, Python 3.12, Pydantic v2, SQLAlchemy 2, Alembic
- apps/worker : arq + Redis
- packages/face_engine : YuNet (OpenCV, MIT) + AuraFace v1 (Apache 2.0) en ONNX Runtime
- Postgres 16 + pgvector, Cloudflare R2 (MinIO en local)

## Règles non négociables
- Jamais de modèle à licence non commerciale dans le code de prod (InsightFace buffalo_l, SCRFD, AdaFace : benchmark local uniquement, derrière ENABLE_RESEARCH_MODELS=false).
- L'image du selfie n'est jamais écrite sur disque ni dans R2 : mémoire uniquement, supprimée après l'embedding.
- Toute requête sur faces, photos, clusters filtre par event_id.
- Recherche vectorielle exacte par événement, pas d'index HNSW sur faces.embedding.
- Les seuils viennent de config/thresholds.yaml, jamais codés en dur.
- Montants en millimes (int). Paiement débloqué uniquement après vérification serveur.
- Secrets uniquement via variables d'environnement.

## Commandes
- make up        # docker compose : postgres, redis, minio, api, worker, web
- make migrate   # alembic upgrade head
- make test      # pytest + vitest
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
- Windows, GPU RTX 3050 Ti (4 Go VRAM) : batch d'embedding ≤ 32, FP16.
```

### Prompt de démarrage (à adapter pour chaque phase)

```text
Lis CLAUDE.md et docs/SPEC.md en entier.
On travaille sur la Phase 0 — Benchmark (section « Plan de build »).
1. Propose un plan détaillé des fichiers à créer et attends ma validation.
2. Implémente tâche par tâche, avec tests, en respectant les règles non négociables.
3. À la fin, vérifie chaque critère d'acceptation de la phase et dis-moi lesquels passent.
Ne passe jamais à la phase suivante sans mon accord.
```

Pour les phases suivantes, remplacer « Phase 0 — Benchmark » par le nom de la phase. Donner à Claude Code les résultats du benchmark (`thresholds.yaml`) avant la phase 2.
