#!/bin/bash

# Script pour lancer le pipeline ZenML baseline

set -e

echo "=================================="
echo "🚀 ZenML Pipeline Baseline"
echo "=================================="

# Vérifier que Python et ZenML sont disponibles
if ! command -v zenml &> /dev/null; then
    echo "❌ ZenML non trouvé. Installer: pip install zenml"
    exit 1
fi

# Vérifier que MLflow est accessible
echo "📡 Vérification de MLflow..."
MLFLOW_URI="${MLFLOW_TRACKING_URI:-http://localhost:5000}"

# Lancer le pipeline baseline
echo "▶️  Lancement du pipeline baseline..."
python -m src.zenml_pipelines.run_yolo_pipeline_baseline

echo ""
echo "✅ Pipeline baseline terminé!"
echo ""
echo "📊 Consultez les résultats:"
echo "  - MLflow: $MLFLOW_URI"
echo "  - ZenML: http://localhost:8080"
