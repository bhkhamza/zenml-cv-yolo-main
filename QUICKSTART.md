## 🚀 QUICK START - 5 minutes

Ce guide vous aide à démarrer le projet en 5 minutes.

### Étape 1 : Préparer l'environnement (2 min)

```bash
# Cloner le repo
git clone <repo-url>
cd zenml-cv-yolo-main

# Créer venv et installer dépendances
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Étape 2 : Démarrer Docker (1 min)

```bash
docker-compose up -d
docker-compose ps
```

✓ MLflow : http://localhost:5000
✓ API : http://localhost:8000
✓ ZenML : http://localhost:8080

### Étape 3 : Configurer ZenML (1 min)

```bash
zenml connect http://localhost:8080
zenml init
zenml stack set mlflow_stack
```

### Étape 4 : Créer les données + Lancer pipeline (1 min)

```bash
# Créer dataset
python tools/make_tiny_person_from_coco128.py
dvc add data/tiny_coco && dvc push

# Lancer baseline
python -m src.zenml_pipelines.run_yolo_pipeline_baseline

# Voir résultats dans MLflow (http://localhost:5000)
```

---

## 📊 Vérification

```bash
# Health check API
curl http://localhost:8000/health

# Tests complets
python tests/test_api.py
python scripts/validate_project.py
```

---

## 🔄 Prochaines étapes

1. **Lancer une grille d'expériences** :
   ```bash
   python -m src.zenml_pipelines.run_yolo_pipeline_grid
   ```

2. **Comparer les runs** dans MLflow (http://localhost:5000)

3. **Tester l'inférence** :
   ```bash
   python tests/test_inference_example.py
   ```

4. **Valider la reproductibilité** :
   ```bash
   dvc pull
   python -m src.zenml_pipelines.run_yolo_pipeline_baseline
   ```

---

## 🐛 Problèmes courants

| Problème | Solution |
|----------|----------|
| `ModuleNotFoundError` | Vérifier venv activé + `pip install -r requirements.txt` |
| Docker ne démarre | `docker-compose up -d --build` |
| API timeout | Vérifier docker: `docker-compose logs yolo-api` |
| Pas de runs MLflow | Attendre l'entraînement + vérifier http://localhost:5000 |

---

**Plus d'infos** : voir [README.md](README.md)
