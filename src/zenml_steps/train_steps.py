import subprocess
from pathlib import Path
from typing import Optional
from zenml import step


@step
def train_yolo_tiny(
    epochs: int = 3,
    imgsz: int = 320,
    exp_name: str = "zenml_yolo_tiny",
) -> Optional[str]:
    """Lance l'entraînement YOLO tiny en appelant src/train_cv.py.

    Les métriques et artefacts sont loggés dans MLflow (comme au TP4).
    Ce step renvoie le nom de l'expérience MLflow utilisée.
    """
    cmd = [
        "python",
        "-m",
        "src.train_cv",
        "--epochs",
        str(epochs),
        "--imgsz",
        str(imgsz),
        "--exp-name",
        exp_name,
    ]

    print(f"[train_yolo_tiny] Commande : {' '.join(cmd)}")
    result = subprocess.run(cmd, check=False)

    if result.returncode != 0:
        print("[train_yolo_tiny] Entraînement YOLO tiny terminé avec une ERREUR.")
    else:
        print("[train_yolo_tiny] Entraînement YOLO tiny terminé avec SUCCÈS.")
        
        # Chercher le modèle entraîné et le log comme artefact
        run_dir = Path("runs/train") / exp_name
        if run_dir.exists():
            best_model = run_dir / "weights" / "best.pt"
            if best_model.exists():
                print(f"[train_yolo_tiny] Modèle trouvé: {best_model}")
            else:
                print(f"[train_yolo_tiny] Répertoire trouvé: {run_dir}")

    return exp_name

