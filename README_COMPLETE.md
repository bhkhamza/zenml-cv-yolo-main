# 🚀 MLOps Mini-Projet : Détection d'objets YOLO avec ZenML

> **Projet complet** utilisant Git, DVC, Docker Compose, MLflow, ZenML et FastAPI pour un workflow MLOps reproductible.

---

## 📋 Table des matières

1. [Architecture](#-architecture)
2. [Installation](#-installation)
3. [Configuration DVC](#-configuration-dvc)
4. [Exécution du pipeline](#-exécution-du-pipeline)
5. [API d'inférence](#-api-dinférence)
6. [Validation complète](#-validation-complète)
7. [Commandes utiles](#-commandes-utiles)

---

## 🏗️ Architecture

Le projet utilise :

| Composant | Rôle |
|-----------|------|
| **Git** | Versioning du code + branches (main/dev) + tag v1.0 |
| **DVC** | Versioning des données (pas dans Git) + remote local |
| **Docker Compose** | Stack complète reproductible |
| **MLflow** | Suivi des runs, paramètres, métriques et artefacts |
| **ZenML** | Orchestration des pipelines : ingest → preprocess → train → evaluate |
| **FastAPI** | API d'inférence pour prédictions en temps réel |
| **YOLO v8** | Modèle de détection d'objets (tiny sur dataset COCO person) |

### Services Docker

```
docker-compose up -d
├── mlflow       (port 5000)  - UI tracking
├── minio        (ports 9000, 9001) - Stockage S3 (artifacts)
├── zenml-db     (port 3306)  - Base données ZenML
├── zenml-server (port 8080)  - UI ZenML
└── yolo-api     (port 8000)  - API d'inférence FastAPI
```

---

## 🔧 Installation

### Prérequis

- Python 3.10+ ou 3.11+
- Docker & Docker Compose
- Git
- DVC
- pip

### 1. Cloner et configurer

```bash
# Cloner le repo
git clone <repo-url>
cd zenml-cv-yolo-main

# Vérifier les branches
git branch -a

# Créer un environnement virtuel
python -m venv .venv

# Activer l'environnement
# Linux/Mac:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

# Installer les dépendances
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Démarrer l'infrastructure Docker

```bash
# Lancer tous les services
docker-compose up -d

# Vérifier le statut
docker-compose ps
```

Services disponibles :
- **MLflow UI** : http://localhost:5000
- **MinIO Console** : http://localhost:9001 (user: minio, pass: minio12345)
- **ZenML Server** : http://localhost:8080
- **API Inference** : http://localhost:8000

### 3. Initialiser ZenML

```bash
# Connecter le repo au serveur ZenML
zenml connect http://localhost:8080

# Initialiser ZenML (si pas déjà fait)
zenml init

# Vérifier la stack
zenml stack set mlflow_stack
zenml stack describe
```

---

## 💾 Configuration DVC

### Initialiser DVC et configurer le remote

```bash
# Configuration automatique
python scripts/setup_dvc.py

# Ou manuellement :
dvc init
dvc remote add -d local .dvc_remote
dvc remote list
```

### Créer le dataset

```bash
# Créer le tiny COCO dataset (person)
python tools/make_tiny_person_from_coco128.py

# Ajouter à DVC
dvc add data/tiny_coco

# Commiter les fichiers .dvc
git add data/tiny_coco.dvc .gitignore
git commit -m "Add tiny COCO dataset to DVC"

# Pusher les données
dvc push
```

### Vérifier la reproductibilité

```bash
# Pull les données (après suppression du dossier local par exemple)
dvc pull

# Vérifier l'intégrité
dvc status
```

---

## 🔄 Exécution du Pipeline

### Pipeline Baseline (configuration par défaut)

```bash
# Exécution simple
python -m src.zenml_pipelines.run_yolo_pipeline_baseline

# Ou via le script shell
bash scripts/run_zenml_pipeline.sh
```

**Paramètres par défaut :**
- `epochs`: 3
- `imgsz`: 320
- `exp_name`: zenml_yolo_tiny_baseline

### Pipeline avec variation (Grid Search)

```bash
# Lancer plusieurs runs avec des hyperparamètres différents
python -m src.zenml_pipelines.run_yolo_pipeline_grid

# Ou via le script shell
bash scripts/run_zenml_grid.sh
```

**Variations lancées :**
- epochs: [3, 5]
- imgsz: [320, 416]

### Monitorer les runs

1. **ZenML Server** (http://localhost:8080)
   - Vue "Pipelines" : définition du pipeline
   - Vue "Runs" : liste des exécutions
   - Vue "Stacks" : configuration utilisée

2. **MLflow UI** (http://localhost:5000)
   - Projet `cv_yolo_tiny`
   - Runs avec paramètres et métriques
   - Artefacts : modèles, graphiques, confusion matrix

---

## 🤖 API d'Inférence

### Endpoints disponibles

#### `GET /health`
Vérifier l'état de l'API et du modèle chargé.

```bash
curl http://localhost:8000/health
```

#### `GET /`
Information sur l'API.

```bash
curl http://localhost:8000/
```

#### `POST /predict`
Prédiction sur une image encodée en base64.

```bash
# Créer une image test
python -c "
from PIL import Image
import base64
import io

img = Image.new('RGB', (320, 320), color=(100, 100, 100))
img_bytes = io.BytesIO()
img.save(img_bytes, format='PNG')
img_b64 = base64.b64encode(img_bytes.getvalue()).decode()

import json
import requests

payload = {'image_base64': img_b64, 'conf_threshold': 0.5}
response = requests.post('http://localhost:8000/predict', json=payload)
print(json.dumps(response.json(), indent=2))
"
```

#### `POST /predict_file`
Prédiction sur un fichier image uploadé.

```bash
# Avec une image locale
curl -X POST -F "file=@/path/to/image.jpg" \
     -F "conf_threshold=0.5" \
     http://localhost:8000/predict_file
```

#### `POST /reload_model`
Recharger le modèle depuis MLflow.

```bash
curl -X POST http://localhost:8000/reload_model?exp_name=zenml_yolo_tiny_baseline
```

---

## 🧪 Tests et Validation

### Test de l'API

```bash
# Tests complets de l'API
python tests/test_api.py

# Tests sur un serveur spécifique
python tests/test_api.py http://localhost:8000
```

### Validation complète du projet

```bash
# Valide Git, DVC, Docker, structure, dépendances
python scripts/validate_project.py
```

**Vérifie :**
- ✓ Dépôt Git initialisé + branches + tags
- ✓ DVC configuré + remote + fichiers .dvc
- ✓ Docker & docker-compose installés
- ✓ Structure du code (src/, scripts/, tests/, etc.)
- ✓ Tous les steps ZenML présents
- ✓ Services MLflow et API dans docker-compose.yml
- ✓ Dépendances Python (mlflow, dvc, zenml, fastapi, etc.)

---

## 📊 Workflow Complet

### 1. Préparation

```bash
# Configuration Git (si nouveau repo)
git init
git add .
git commit -m "Initial commit"
git branch dev
git tag v1.0

# Configuration DVC
python scripts/setup_dvc.py
python tools/make_tiny_person_from_coco128.py
dvc add data/tiny_coco
dvc push

# Démarrer Docker
docker-compose up -d
```

### 2. Entraînement (Baseline)

```bash
# Lancer le pipeline baseline
python -m src.zenml_pipelines.run_yolo_pipeline_baseline

# Vérifier dans MLflow (http://localhost:5000)
```

### 3. Entraînement (Variations)

```bash
# Lancer une grille d'expériences
python -m src.zenml_pipelines.run_yolo_pipeline_grid

# Comparer les runs dans MLflow
```

### 4. Validation d'inférence

```bash
# Tester l'API d'inférence
python tests/test_api.py

# Ou avec curl
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"image_base64":"...", "conf_threshold":0.5}'
```

### 5. Validation reproductibilité

```bash
# Simuler un re-clone
mkdir /tmp/test_clone
cd /tmp/test_clone
git clone <repo-url> .

# Récupérer les données
dvc pull

# Relancer l'entraînement
python -m src.zenml_pipelines.run_yolo_pipeline_baseline

# Vérifier les résultats dans MLflow
```

---

## 📁 Structure du Projet

```
.
├── src/
│   ├── __init__.py
│   ├── train_cv.py                 # Script d'entraînement YOLO
│   ├── inference_api.py            # API FastAPI
│   ├── zenml_pipelines/
│   │   ├── yolo_training_pipeline.py
│   │   ├── run_yolo_pipeline_baseline.py
│   │   └── run_yolo_pipeline_grid.py
│   └── zenml_steps/
│       ├── data_steps.py           # Step: préparation données
│       ├── train_steps.py          # Step: entraînement
│       └── eval_steps.py           # Step: évaluation
├── configs/
│   └── tiny_coco.yaml              # Config YOLO pour tiny COCO
├── data/
│   ├── coco128/                    # Dataset original
│   ├── tiny_coco/                  # Mini dataset (DVC tracked)
│   └── tiny_coco.yaml
├── scripts/
│   ├── setup_dvc.py                # Configuration DVC
│   ├── validate_project.py         # Validation globale
│   ├── run_zenml_pipeline.sh       # Bash: lancer baseline
│   ├── run_zenml_grid.sh           # Bash: lancer grid
│   └── ...
├── tests/
│   └── test_api.py                 # Tests API
├── Dockerfile                      # Container image
├── docker-compose.yml              # Stack complète
├── requirements.txt                # Dépendances Python
├── dvc.yaml                        # Pipeline DVC
├── README.md                       # Ce fichier
└── .gitignore, .dvcignore, etc.
```

---

## 🔐 Variables d'environnement

### Pour l'API d'inférence

```bash
# Dans docker-compose.yml ou lors du démarrage local
export MLFLOW_TRACKING_URI=http://localhost:5000
export YOLO_EXP_NAME=zenml_yolo_tiny_baseline
export API_HOST=0.0.0.0
export API_PORT=8000
```

### Pour DVC

```bash
# Pour utiliser un remote spécifique
export DVC_REMOTE=local
```

---

## 📚 Commandes Utiles

### Git

```bash
# Statut et branches
git status
git branch -a
git log --oneline

# Commit et push
git add .
git commit -m "message"
git push origin main

# Tags
git tag v1.0
git push origin v1.0
```

### DVC

```bash
# Status
dvc status
dvc remote list

# Push/Pull
dvc push
dvc pull

# Voir les fichiers tracked
dvc dag
```

### Docker

```bash
# Logs
docker-compose logs -f mlflow
docker-compose logs -f yolo-api

# Lister services
docker-compose ps

# Arrêter
docker-compose down
docker-compose down -v  # Supprime aussi les volumes
```

### MLflow

```bash
# Lancer MLflow localement (alternative)
mlflow ui --host 0.0.0.0 --port 5000

# Voir les runs
mlflow runs search --experiment-name cv_yolo_tiny
```

### ZenML

```bash
# Lister les stacks
zenml stack list

# Lister les runs
zenml pipeline runs list

# Voir les détails d'un run
zenml pipeline runs describe <run_id>
```

---

## ✅ Checklist de Livraison

- [ ] Dépôt Git avec branches (main + dev) et tag v1.0
- [ ] DVC initialisé, remote configuré, données versionées
- [ ] Au moins 2 runs MLflow (baseline + variation) avec métriques et artefacts
- [ ] Pipeline ZenML avec 4 steps : ingest, preprocess, train, evaluate
- [ ] Dockerfile et docker-compose.yml avec tous les services
- [ ] API d'inférence FastAPI avec endpoint /predict fonctionnel
- [ ] Tests API (test_api.py) et validation (validate_project.py)
- [ ] README complet avec toutes les instructions
- [ ] Preuve de reproductibilité (dvc pull + relance = mêmes résultats)

---

## 🐛 Dépannage

### Docker ne démarre pas

```bash
# Vérifier les logs
docker-compose logs

# Reconstruire les images
docker-compose up -d --build
```

### MLflow ne trouve pas les runs

```bash
# Vérifier l'URI
echo $MLFLOW_TRACKING_URI

# Réinitialiser la config MLflow
mlflow experiments list
```

### API ne démarre pas

```bash
# Logs du container
docker-compose logs yolo-api

# Relancer l'API
docker-compose restart yolo-api
```

### DVC ne peut pas pusher

```bash
# Vérifier le remote
dvc remote list

# Créer le dossier remote s'il n'existe pas
mkdir -p .dvc_remote
dvc push
```

---

## 📖 Ressources

- [ZenML Documentation](https://docs.zenml.io)
- [MLflow Documentation](https://mlflow.org/docs)
- [DVC Documentation](https://dvc.org/doc)
- [YOLO Documentation](https://docs.ultralytics.com)
- [FastAPI Documentation](https://fastapi.tiangolo.com)

---

## 👨‍💼 Auteur

Projet MLOps mini - Dr. Salah Gontara, 2025-26

---

**Dernière mise à jour** : 22 janvier 2026
