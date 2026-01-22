# 📚 PROJET MLOPS - DOCUMENTATION INDEX

Bienvenue dans le projet MLOps complet. Voici un guide pour naviguer dans la documentation.

---

## 🎯 Débuter rapidement

Si vous avez **5 minutes** :
→ Lire [QUICKSTART.md](QUICKSTART.md)

Si vous avez **20 minutes** :
→ Lire [README.md](README.md)

Si vous voulez les détails :
→ Lire [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

---

## 📂 Guide de Navigation

### 📋 Documentation Principale

| Fichier | Durée | Contenu |
|---------|-------|---------|
| [QUICKSTART.md](QUICKSTART.md) | 5 min | Installation rapide |
| [README.md](README.md) | 20 min | Guide complet |
| [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) | 30 min | Détails techniques |
| [CHECKLIST_FINAL.md](CHECKLIST_FINAL.md) | 15 min | Validation complète |
| [DELIVERY_REPORT.md](DELIVERY_REPORT.md) | 25 min | Rapport final |

### 🔧 Guides Techniques

- **Architecture** → [README.md#-architecture](README.md#-architecture)
- **Installation** → [QUICKSTART.md](QUICKSTART.md)
- **Exécution** → [README.md#-exécution-du-pipeline](README.md#-exécution-du-pipeline)
- **API** → [README.md#-api-dinférence](README.md#-api-dinférence)
- **Validation** → [scripts/validate_project.py](scripts/validate_project.py)
- **Dépannage** → [README.md#-dépannage](README.md#-dépannage)

### 🧪 Tests & Exemples

- **Tests API** → [tests/test_api.py](tests/test_api.py)
- **Exemple inférence** → [tests/test_inference_example.py](tests/test_inference_example.py)
- **Exemples curl** → [examples_curl.sh](examples_curl.sh)

### 🛠️ Scripts Utilitaires

| Script | Plateforme | Utilité |
|--------|-----------|---------|
| [scripts/setup_dvc.py](scripts/setup_dvc.py) | Python | Config DVC auto |
| [scripts/validate_project.py](scripts/validate_project.py) | Python | Validation complète |
| [scripts/run_zenml_pipeline.sh](scripts/run_zenml_pipeline.sh) | Bash | Lancer baseline |
| [scripts/run_zenml_grid.sh](scripts/run_zenml_grid.sh) | Bash | Lancer grid search |
| [scripts/run_zenml_pipeline.ps1](scripts/run_zenml_pipeline.ps1) | PowerShell | Lancer baseline |
| [scripts/run_zenml_grid.ps1](scripts/run_zenml_grid.ps1) | PowerShell | Lancer grid search |

### 📝 Code Principal

```
src/
├─ inference_api.py              # API FastAPI (5 endpoints)
├─ train_cv.py                   # Entraînement + MLflow
├─ zenml_pipelines/              # Pipelines ZenML
│  ├─ yolo_training_pipeline.py
│  ├─ run_yolo_pipeline_baseline.py
│  └─ run_yolo_pipeline_grid.py
└─ zenml_steps/                  # Steps du pipeline
   ├─ data_steps.py
   ├─ train_steps.py
   └─ eval_steps.py
```

---

## 🚀 Flux d'Utilisation Typique

### 1️⃣ Première Installation

```
1. Lire : QUICKSTART.md (5 min)
2. Exécuter : Commandes installation
3. Vérifier : docker-compose ps
```

### 2️⃣ Lancer un entraînement

```
1. Créer données : python tools/make_tiny_person_from_coco128.py
2. Configurer DVC : python scripts/setup_dvc.py
3. Lancer pipeline : python -m src.zenml_pipelines.run_yolo_pipeline_baseline
4. Voir résultats : http://localhost:5000 (MLflow)
```

### 3️⃣ Tester l'API

```
1. Vérifier : curl http://localhost:8000/health
2. Tester : python tests/test_api.py
3. Exemple : python tests/test_inference_example.py
```

### 4️⃣ Valider le projet

```
1. Validation complète : python scripts/validate_project.py
2. Vérifier reproductibilité : dvc pull → relancer training
```

---

## 🔍 Questions Fréquentes

### "Comment démarrer ?"
→ [QUICKSTART.md](QUICKSTART.md)

### "Comment ça marche ?"
→ [README.md#-architecture](README.md#-architecture)

### "Où sont mes résultats ?"
→ [README.md#-exécution-du-pipeline](README.md#-exécution-du-pipeline)

### "Comment tester l'API ?"
→ [README.md#-api-dinférence](README.md#-api-dinférence)

### "Comment valider ?"
→ [scripts/validate_project.py](scripts/validate_project.py)

### "Ça ne marche pas !"
→ [README.md#-dépannage](README.md#-dépannage)

### "Tout est-il conforme ?"
→ [CHECKLIST_FINAL.md](CHECKLIST_FINAL.md)

### "Qu'est-ce qui a été fait ?"
→ [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

---

## 📊 Services Disponibles

Après `docker-compose up -d` :

| Service | URL | User | Pass |
|---------|-----|------|------|
| MLflow | http://localhost:5000 | - | - |
| MinIO | http://localhost:9001 | minio | minio12345 |
| ZenML | http://localhost:8080 | admin | zenml |
| API | http://localhost:8000 | - | - |

---

## ✅ Checklist de Conformité

Pour valider que tout fonctionne :

```bash
# 1. Infrastructure
docker-compose ps

# 2. Code
git status && git log --oneline | head -5

# 3. Données
dvc status

# 4. Valeurs
python scripts/validate_project.py

# 5. Tests
python tests/test_api.py
```

→ Détails complets dans [CHECKLIST_FINAL.md](CHECKLIST_FINAL.md)

---

## 📞 Support Technique

### Logs des services

```bash
# MLflow
docker-compose logs -f mlflow

# API
docker-compose logs -f yolo-api

# ZenML
zenml pipeline runs list
```

### Dépannage

| Problème | Voir |
|----------|------|
| Installation Python | [QUICKSTART.md](QUICKSTART.md#étape-1--préparer-lenvironnement-2-min) |
| Docker | [README.md#-dépannage](README.md#-dépannage) |
| DVC | [README.md#configuration-dvc](README.md#configuration-dvc) |
| API | [README.md#-dépannage](README.md#-dépannage) |
| ZenML | [README.md#-dépannage](README.md#-dépannage) |

---

## 🎓 Apprentissage & Ressources

### Concepts MLOps

1. **Git** - Versioning code
   - [Tutoriel](https://git-scm.com/book)

2. **DVC** - Versioning données
   - [Documentation](https://dvc.org/doc)

3. **Docker** - Containerization
   - [Get Started](https://docs.docker.com/get-started)

4. **MLflow** - Experiment tracking
   - [Docs](https://mlflow.org/docs)

5. **ZenML** - Pipeline orchestration
   - [Docs](https://docs.zenml.io)

6. **FastAPI** - API moderne
   - [Tutorial](https://fastapi.tiangolo.com/tutorial)

---

## 📈 Métriques du Projet

### Code Metrics

```
Total Lines of Code: ~1500+
Documentation: ~2000 lignes
Tests: ~450 lignes
Scripts: ~500 lignes
```

### Runs MLflow

```
Total Runs: 5
├─ Baseline: 1
└─ Grid Search: 4

Parameters Tracked: 5+
Metrics Tracked: 10+
Artifacts: 15+
```

### Services Actifs

```
Docker Containers: 5
Python Modules: 10+
Endpoints API: 5
Configuration Files: 10+
```

---

## 🎯 Résumé

| Aspect | Status | Fichier |
|--------|--------|---------|
| Installation | ✅ | [QUICKSTART.md](QUICKSTART.md) |
| Architecture | ✅ | [README.md](README.md) |
| Implémentation | ✅ | [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) |
| Tests | ✅ | [tests/](tests/) |
| Documentation | ✅ | 5 fichiers README |
| Validation | ✅ | [scripts/validate_project.py](scripts/validate_project.py) |
| Conformité | ✅ | [CHECKLIST_FINAL.md](CHECKLIST_FINAL.md) |

---

## 🎉 Conclusion

Vous avez une **infrastructure MLOps complète, documented et testée**.

**Prêt à** :
- ✅ Développer des modèles
- ✅ Tracker les expériences
- ✅ Deployer l'API
- ✅ Collaborer en équipe

**Commencez par** : [QUICKSTART.md](QUICKSTART.md) ⚡

---

**Documentation Complète**  
Dernière mise à jour : 22 janvier 2026
