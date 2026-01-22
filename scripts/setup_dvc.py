#!/usr/bin/env python3
"""
Script de configuration DVC pour le projet MLOps.

Configure un remote local pour DVC et ajoute les données à la gestion de version.
"""

import os
import subprocess
import sys
from pathlib import Path


def run_cmd(cmd: list, description: str = "", check: bool = True) -> int:
    """Exécute une commande shell."""
    print(f"\n{'='*60}")
    if description:
        print(f"📋 {description}")
    print(f"$ {' '.join(cmd)}")
    print('='*60)
    
    result = subprocess.run(cmd, check=False)
    
    if result.returncode != 0 and check:
        print(f"❌ Erreur lors de l'exécution")
        sys.exit(1)
    
    return result.returncode


def setup_dvc_local_remote():
    """Configure un remote DVC local."""
    project_root = Path(__file__).parent.parent
    dvc_remote_path = project_root / ".dvc_remote"
    
    # Créer le dossier de remote
    dvc_remote_path.mkdir(exist_ok=True)
    print(f"✓ Dossier remote DVC créé: {dvc_remote_path}")
    
    # Configurer le remote
    run_cmd(
        ["dvc", "remote", "add", "-d", "local", str(dvc_remote_path)],
        "Ajout du remote DVC local",
        check=False
    )
    
    # Vérifier la config
    run_cmd(
        ["dvc", "remote", "list"],
        "Liste des remotes DVC"
    )


def add_data_to_dvc():
    """Ajoute les données à DVC si elles ne sont pas déjà suivies."""
    project_root = Path(__file__).parent.parent
    data_path = project_root / "data"
    
    # Les éléments à ajouter à DVC
    items_to_track = ["data/tiny_coco"]
    
    for item in items_to_track:
        item_path = project_root / item
        
        if not item_path.exists():
            print(f"⚠️  {item} n'existe pas encore, passage...")
            continue
        
        # Vérifier si déjà suivi par DVC
        dvc_file = f"{item}.dvc"
        if (project_root / dvc_file).exists():
            print(f"✓ {item} est déjà suivi par DVC")
            continue
        
        # Ajouter à DVC
        run_cmd(
            ["dvc", "add", item],
            f"Ajout de {item} à DVC"
        )


def push_data_to_remote():
    """Pousse les données vers le remote DVC."""
    run_cmd(
        ["dvc", "push"],
        "Push des données vers le remote DVC"
    )


def main():
    """Exécute la configuration DVC."""
    print("\n" + "="*60)
    print("🔧 Configuration DVC pour MLOps")
    print("="*60)
    
    # Vérifier que DVC est installé
    try:
        subprocess.run(["dvc", "--version"], check=True, capture_output=True)
        print("✓ DVC est installé")
    except FileNotFoundError:
        print("❌ DVC n'est pas installé. Installez-le avec: pip install dvc")
        sys.exit(1)
    
    # Changer vers le répertoire du projet
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    print(f"✓ Répertoire de travail: {os.getcwd()}")
    
    # Vérifier que DVC est initialisé
    if not (project_root / ".dvc").exists():
        print("Initialisation de DVC...")
        run_cmd(
            ["dvc", "init"],
            "Initialisation de DVC"
        )
    else:
        print("✓ DVC est déjà initialisé")
    
    # Configuration du remote
    setup_dvc_local_remote()
    
    # Ajouter les données
    add_data_to_dvc()
    
    # Push des données
    try:
        push_data_to_remote()
    except Exception as e:
        print(f"⚠️  Pas de données à pusher (normal si données pas encore créées): {e}")
    
    print("\n" + "="*60)
    print("✓ Configuration DVC terminée")
    print("="*60)
    print("\nProchaines étapes:")
    print("1. Créer les données: python tools/make_tiny_person_from_coco128.py")
    print("2. Commiter les fichiers .dvc: git add *.dvc && git commit")
    print("3. Push les données: dvc push")


if __name__ == "__main__":
    main()
