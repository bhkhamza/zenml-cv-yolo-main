"""
FastAPI inference service pour modèles YOLO entraînés.

Cette API :
- Charge un modèle YOLO entraîné depuis les artefacts MLflow
- Expose un endpoint /predict pour l'inférence
- Supporte les images en base64 ou via fichier
"""

import base64
import io
import os
from pathlib import Path
from typing import Optional

import mlflow
import numpy as np
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from PIL import Image
from pydantic import BaseModel
from ultralytics import YOLO

app = FastAPI(
    title="YOLO Inference API",
    description="API d'inférence pour modèles YOLO entraînés avec MLflow",
    version="1.0.0"
)

# Variable globale pour le modèle
loaded_model: Optional[YOLO] = None
model_path: Optional[str] = None


class PredictionRequest(BaseModel):
    """Requête de prédiction avec image en base64."""
    image_base64: str
    conf_threshold: float = 0.5


class PredictionResponse(BaseModel):
    """Réponse de prédiction."""
    success: bool
    detections: int
    classes_found: list
    confidence_scores: list
    image_shape: list


def load_model_from_mlflow(exp_name: str = "zenml_yolo_tiny_baseline", run_id: Optional[str] = None) -> YOLO:
    """
    Charge le modèle YOLO depuis les artefacts MLflow.
    
    Args:
        exp_name: Nom de l'expérience MLflow
        run_id: ID du run spécifique (optionnel, sinon prend le dernier)
    
    Returns:
        Modèle YOLO chargé
    """
    mlflow_uri = os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000")
    mlflow.set_tracking_uri(mlflow_uri)
    
    try:
        # Chercher l'expérience
        exp = mlflow.get_experiment_by_name(exp_name)
        if exp is None:
            # Chercher dans les runs locaux
            print(f"Expérience '{exp_name}' non trouvée, utilisation d'un modèle par défaut...")
            return YOLO("yolov8n.pt")
        
        # Si run_id non spécifié, prendre le dernier run
        if run_id is None:
            runs = mlflow.search_runs(experiment_ids=[exp.experiment_id])
            if len(runs) == 0:
                print(f"Aucun run trouvé pour l'expérience '{exp_name}'")
                return YOLO("yolov8n.pt")
            run_id = runs.iloc[0].run_id
        
        # Charger le modèle depuis l'artefact
        model_uri = f"runs:/{run_id}/model"
        model_path = mlflow.artifacts.download_artifacts(artifact_uri=model_uri)
        
        # Le modèle YOLO est sauvegardé comme .pt
        model_file = Path(model_path) / "model.pt"
        if not model_file.exists():
            # Chercher le fichier .pt
            pt_files = list(Path(model_path).glob("*.pt"))
            if pt_files:
                model_file = pt_files[0]
            else:
                print(f"Aucun fichier .pt trouvé dans {model_path}")
                return YOLO("yolov8n.pt")
        
        model = YOLO(str(model_file))
        print(f"Modèle chargé depuis {model_file}")
        return model
        
    except Exception as e:
        print(f"Erreur lors du chargement du modèle depuis MLflow: {e}")
        print("Utilisation du modèle par défaut yolov8n.pt")
        return YOLO("yolov8n.pt")


def load_model_from_disk(model_path: str) -> YOLO:
    """Charge un modèle YOLO depuis un chemin local."""
    if not Path(model_path).exists():
        raise FileNotFoundError(f"Modèle non trouvé: {model_path}")
    return YOLO(model_path)


@app.on_event("startup")
async def startup_event():
    """Initialise le modèle au démarrage."""
    global loaded_model, model_path
    
    # Chercher le modèle en priorité:
    # 1. Variable d'environnement YOLO_MODEL_PATH
    # 2. MLflow avec exp_name de l'env
    # 3. Modèle par défaut
    
    model_path = os.environ.get("YOLO_MODEL_PATH")
    exp_name = os.environ.get("YOLO_EXP_NAME", "zenml_yolo_tiny_baseline")
    
    if model_path and Path(model_path).exists():
        print(f"Chargement du modèle depuis: {model_path}")
        loaded_model = load_model_from_disk(model_path)
    else:
        print(f"Tentative de chargement depuis MLflow (exp: {exp_name})")
        loaded_model = load_model_from_mlflow(exp_name=exp_name)


@app.get("/health")
async def health():
    """Health check."""
    return {
        "status": "healthy",
        "model_loaded": loaded_model is not None,
        "model_path": str(model_path) if model_path else "unknown"
    }


@app.get("/")
async def root():
    """API info."""
    return {
        "name": "YOLO Inference API",
        "version": "1.0.0",
        "endpoints": ["/health", "/predict", "/predict_file"],
        "model_info": "YOLO tiny trained on COCO person detection"
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """
    Effectue une prédiction sur une image en base64.
    
    Args:
        request: PredictionRequest avec image_base64 et conf_threshold
    
    Returns:
        PredictionResponse avec détections
    """
    if loaded_model is None:
        raise HTTPException(status_code=500, detail="Modèle non chargé")
    
    try:
        # Décoder l'image base64
        image_data = base64.b64decode(request.image_base64)
        image = Image.open(io.BytesIO(image_data)).convert("RGB")
        
        # Convertir en array numpy
        img_array = np.array(image)
        
        # Prédiction
        results = loaded_model.predict(
            img_array,
            conf=request.conf_threshold,
            verbose=False
        )
        
        # Extraire les résultats
        result = results[0]
        detections = len(result.boxes)
        
        classes_found = []
        confidence_scores = []
        
        for box in result.boxes:
            class_id = int(box.cls[0])
            conf = float(box.conf[0])
            class_name = loaded_model.names[class_id]
            
            classes_found.append(class_name)
            confidence_scores.append(round(conf, 4))
        
        return PredictionResponse(
            success=True,
            detections=detections,
            classes_found=classes_found,
            confidence_scores=confidence_scores,
            image_shape=list(image.size)
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erreur lors de la prédiction: {str(e)}")


@app.post("/predict_file")
async def predict_file(
    file: UploadFile = File(...),
    conf_threshold: float = 0.5
):
    """
    Effectue une prédiction sur un fichier image uploadé.
    
    Args:
        file: Fichier image
        conf_threshold: Seuil de confiance
    
    Returns:
        Résultats de prédiction en JSON
    """
    if loaded_model is None:
        raise HTTPException(status_code=500, detail="Modèle non chargé")
    
    try:
        # Lire le fichier
        content = await file.read()
        image = Image.open(io.BytesIO(content)).convert("RGB")
        
        # Prédiction
        results = loaded_model.predict(
            np.array(image),
            conf=conf_threshold,
            verbose=False
        )
        
        result = results[0]
        detections = len(result.boxes)
        
        classes_found = []
        confidence_scores = []
        
        for box in result.boxes:
            class_id = int(box.cls[0])
            conf = float(box.conf[0])
            class_name = loaded_model.names[class_id]
            
            classes_found.append(class_name)
            confidence_scores.append(round(conf, 4))
        
        return JSONResponse({
            "success": True,
            "detections": detections,
            "classes_found": classes_found,
            "confidence_scores": confidence_scores,
            "image_shape": list(image.size)
        })
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erreur lors de la prédiction: {str(e)}")


@app.post("/reload_model")
async def reload_model(exp_name: Optional[str] = None):
    """Recharge le modèle depuis MLflow."""
    global loaded_model
    
    if exp_name is None:
        exp_name = os.environ.get("YOLO_EXP_NAME", "zenml_yolo_tiny_baseline")
    
    try:
        loaded_model = load_model_from_mlflow(exp_name=exp_name)
        return {"success": True, "message": f"Modèle rechargé (exp: {exp_name})"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.environ.get("API_HOST", "0.0.0.0"),
        port=int(os.environ.get("API_PORT", 8000))
    )
