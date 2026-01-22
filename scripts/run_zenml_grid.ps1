# Script pour lancer une grille de runs du pipeline ZenML sur Windows

$ErrorActionPreference = "Stop"

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "🔬 ZenML Pipeline Grid Search (Windows)" -ForegroundColor Cyan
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

# Lancer la grille d'expériences
Write-Host "▶️  Lancement de la grille de runs (epochs x imgsz)..." -ForegroundColor Yellow
python -m src.zenml_pipelines.run_yolo_pipeline_grid

Write-Host ""
Write-Host "✅ Grid search terminée!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Consultez les résultats:" -ForegroundColor Green
Write-Host "  - MLflow: $MLFLOW_URI"
Write-Host "  - ZenML: http://localhost:8080"
Write-Host ""
Write-Host "💡 Les runs lancés :" -ForegroundColor Cyan
Write-Host "  - epochs=3, imgsz=320"
Write-Host "  - epochs=5, imgsz=320"
Write-Host "  - epochs=3, imgsz=416"
Write-Host "  - epochs=5, imgsz=416"
