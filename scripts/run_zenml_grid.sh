#!/bin/bash

# Script pour lancer une grille de runs du pipeline ZenML

set -e

echo "=================================="
echo "🔬 ZenML Pipeline Grid Search"
echo "=================================="

# Vérifier que Python et ZenML sont disponibles
if ! command -v zenml &> /dev/null; then
    echo "❌ ZenML non trouvé. Installer: pip install zenml"
    exit 1
fi

# Vérifier que MLflow est accessible
echo "📡 Vérification de MLflow..."
MLFLOW_URI="${MLFLOW_TRACKING_URI:-http://localhost:5000}"

# Lancer la grille d'expériences
echo "▶️  Lancement de la grille de runs (epochs x imgsz)..."
python -m src.zenml_pipelines.run_yolo_pipeline_grid

echo ""
echo "✅ Grid search terminée!"
echo ""
echo "📊 Consultez les résultats:"
echo "  - MLflow: $MLFLOW_URI"
echo "  - ZenML: http://localhost:8080"
echo ""
echo "💡 Les runs lancés :"
echo "  - epochs=3, imgsz=320"
echo "  - epochs=5, imgsz=320"
echo "  - epochs=3, imgsz=416"
echo "  - epochs=5, imgsz=416"
