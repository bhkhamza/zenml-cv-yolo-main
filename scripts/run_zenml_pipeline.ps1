# Script pour lancer le pipeline ZenML baseline sur Windows

$ErrorActionPreference = "Stop"

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "🚀 ZenML Pipeline Baseline (Windows)" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan

# Vérifier que Python et ZenML sont disponibles
try {
    zenml --version | Out-Null
} catch {
    Write-Host "❌ ZenML non trouvé. Installer: pip install zenml" -ForegroundColor Red
    exit 1
}

# Vérifier que MLflow est accessible
Write-Host "📡 Vérification de MLflow..." -ForegroundColor Yellow
$MLFLOW_URI = $env:MLFLOW_TRACKING_URI
if (-not $MLFLOW_URI) {
    $MLFLOW_URI = "http://localhost:5000"
}

# Lancer le pipeline baseline
Write-Host "▶️  Lancement du pipeline baseline..." -ForegroundColor Yellow
python -m src.zenml_pipelines.run_yolo_pipeline_baseline

Write-Host ""
Write-Host "✅ Pipeline baseline terminé!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Consultez les résultats:" -ForegroundColor Green
Write-Host "  - MLflow: $MLFLOW_URI"
Write-Host "  - ZenML: http://localhost:8080"
