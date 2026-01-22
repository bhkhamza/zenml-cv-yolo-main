#!/usr/bin/env python3
"""
Script de validation complète du projet MLOps.

Vérifie tous les composants: Git, DVC, Docker, MLflow, ZenML, API.
"""

import json
import os
import subprocess
import sys
from pathlib import Path


class ValidationReport:
    """Génère un rapport de validation."""
    
    def __init__(self):
        self.tests = {}
        self.passed = 0
        self.failed = 0
    
    def add_test(self, name: str, passed: bool, message: str = ""):
        """Ajoute un test au rapport."""
        self.tests[name] = {"passed": passed, "message": message}
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def print_summary(self):
        """Affiche un résumé."""
        print("\n" + "="*70)
        print("📊 RÉSUMÉ DE VALIDATION")
        print("="*70)
        
        for test_name, result in self.tests.items():
            status = "✓ PASS" if result["passed"] else "✗ FAIL"
            print(f"{status}: {test_name}")
            if result["message"]:
                print(f"    └─ {result['message']}")
        
        total = self.passed + self.failed
        pct = int(100 * self.passed / total) if total > 0 else 0
        
        print("\n" + "="*70)
        print(f"Résultat: {self.passed}/{total} tests réussis ({pct}%)")
        print("="*70)
        
        return self.failed == 0


def check_git_setup():
    """Vérifie la configuration Git."""
    report = ValidationReport()
    project_root = Path(__file__).parent.parent
    
    # Vérifier que c'est un repo Git
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--git-dir"],
            cwd=project_root,
            capture_output=True,
            check=True
        )
        report.add_test(
            "Git repo initialisé",
            True,
            f"Git directory: {result.stdout.decode().strip()}"
        )
    except Exception as e:
        report.add_test("Git repo initialisé", False, str(e))
    
    # Vérifier les branches
    try:
        result = subprocess.run(
            ["git", "branch", "-a"],
            cwd=project_root,
            capture_output=True,
            check=True
        )
        branches = result.stdout.decode().strip().split('\n')
        report.add_test(
            "Branches Git existentes",
            True,
            f"Branches: {', '.join(b.strip() for b in branches)}"
        )
    except Exception as e:
        report.add_test("Branches Git", False, str(e))
    
    # Vérifier les tags
    try:
        result = subprocess.run(
            ["git", "tag"],
            cwd=project_root,
            capture_output=True,
            check=True
        )
        tags = result.stdout.decode().strip().split('\n')
        has_v1 = any("v1" in t for t in tags if t)
        report.add_test(
            "Tag v1.0 ou similaire",
            has_v1,
            f"Tags: {', '.join(tags) if tags and tags[0] else 'Aucun'}"
        )
    except Exception as e:
        report.add_test("Tags Git", False, str(e))
    
    return report


def check_dvc_setup():
    """Vérifie la configuration DVC."""
    report = ValidationReport()
    project_root = Path(__file__).parent.parent
    
    # Vérifier que DVC est initialisé
    if (project_root / ".dvc").exists():
        report.add_test("DVC initialisé", True)
    else:
        report.add_test("DVC initialisé", False, ".dvc directory not found")
    
    # Vérifier les fichiers .dvc
    dvc_files = list(project_root.glob("**/*.dvc"))
    has_dvc_files = len(dvc_files) > 0
    report.add_test(
        "Fichiers .dvc existants",
        has_dvc_files,
        f"Trouvés {len(dvc_files)} fichiers .dvc"
    )
    
    # Vérifier un remote DVC
    try:
        result = subprocess.run(
            ["dvc", "remote", "list"],
            cwd=project_root,
            capture_output=True,
            check=True
        )
        has_remote = len(result.stdout.decode().strip()) > 0
        report.add_test(
            "Remote DVC configuré",
            has_remote,
            result.stdout.decode().strip() if has_remote else "Aucun remote"
        )
    except Exception as e:
        report.add_test("Remote DVC", False, str(e))
    
    return report


def check_docker_setup():
    """Vérifie Docker et docker-compose."""
    report = ValidationReport()
    project_root = Path(__file__).parent.parent
    
    # Vérifier Docker
    try:
        subprocess.run(
            ["docker", "--version"],
            capture_output=True,
            check=True
        )
        report.add_test("Docker installé", True)
    except Exception as e:
        report.add_test("Docker installé", False, str(e))
    
    # Vérifier docker-compose
    try:
        subprocess.run(
            ["docker-compose", "--version"],
            capture_output=True,
            check=True
        )
        report.add_test("docker-compose installé", True)
    except Exception as e:
        report.add_test("docker-compose installé", False, str(e))
    
    # Vérifier Dockerfile
    if (project_root / "Dockerfile").exists():
        report.add_test("Dockerfile existant", True)
    else:
        report.add_test("Dockerfile existant", False)
    
    # Vérifier docker-compose.yml
    if (project_root / "docker-compose.yml").exists():
        report.add_test("docker-compose.yml existant", True)
    else:
        report.add_test("docker-compose.yml existant", False)
    
    return report


def check_code_structure():
    """Vérifie la structure du code."""
    report = ValidationReport()
    project_root = Path(__file__).parent.parent
    
    # Vérifier les fichiers/dossiers clés
    required_items = {
        "src": "Source code directory",
        "src/zenml_pipelines": "ZenML pipelines",
        "src/zenml_steps": "ZenML steps",
        "src/train_cv.py": "Training script",
        "src/inference_api.py": "Inference API",
        "requirements.txt": "Python dependencies",
        "README.md": "Documentation",
    }
    
    for item, description in required_items.items():
        path = project_root / item
        exists = path.exists()
        report.add_test(f"{description} ({item})", exists)
    
    # Vérifier les steps ZenML
    steps_dir = project_root / "src" / "zenml_steps"
    if steps_dir.exists():
        steps = list(steps_dir.glob("*.py"))
        required_steps = {"data_steps.py", "train_steps.py", "eval_steps.py"}
        found_steps = {s.name for s in steps if s.name != "__init__.py"}
        has_all = required_steps.issubset(found_steps)
        report.add_test(
            "Tous les steps ZenML",
            has_all,
            f"Trouvés: {found_steps}"
        )
    
    return report


def check_mlflow_in_compose():
    """Vérifie que MLflow est dans docker-compose."""
    report = ValidationReport()
    project_root = Path(__file__).parent.parent
    
    compose_file = project_root / "docker-compose.yml"
    if compose_file.exists():
        content = compose_file.read_text()
        has_mlflow = "mlflow" in content
        has_api = "yolo-api" in content or "api" in content
        
        report.add_test(
            "Service MLflow dans docker-compose",
            has_mlflow
        )
        report.add_test(
            "Service API dans docker-compose",
            has_api
        )
    
    return report


def check_requirements():
    """Vérifie les dépendances Python."""
    report = ValidationReport()
    project_root = Path(__file__).parent.parent
    
    req_file = project_root / "requirements.txt"
    if not req_file.exists():
        report.add_test("requirements.txt existe", False)
        return report
    
    report.add_test("requirements.txt existe", True)
    
    content = req_file.read_text()
    
    required_packages = {
        "mlflow": "MLflow",
        "dvc": "DVC",
        "zenml": "ZenML",
        "ultralytics": "YOLO",
        "fastapi": "FastAPI",
        "docker": "Docker"
    }
    
    for pkg, name in required_packages.items():
        has_pkg = pkg.lower() in content.lower()
        report.add_test(f"Dépendance: {name}", has_pkg)
    
    return report


def main():
    """Exécute tous les tests."""
    print("\n" + "="*70)
    print("🔍 VALIDATION COMPLÈTE DU PROJET MLOPS")
    print("="*70)
    
    all_reports = []
    
    print("\n📦 Vérification de la structure du code...")
    all_reports.append(check_code_structure())
    
    print("\n📝 Vérification de Git...")
    all_reports.append(check_git_setup())
    
    print("\n💾 Vérification de DVC...")
    all_reports.append(check_dvc_setup())
    
    print("\n🐳 Vérification de Docker...")
    all_reports.append(check_docker_setup())
    
    print("\n🔗 Vérification docker-compose...")
    all_reports.append(check_mlflow_in_compose())
    
    print("\n📚 Vérification des dépendances...")
    all_reports.append(check_requirements())
    
    # Résumé global
    print("\n" + "="*70)
    print("📊 RÉSUMÉ GLOBAL")
    print("="*70)
    
    total_passed = sum(r.passed for r in all_reports)
    total_failed = sum(r.failed for r in all_reports)
    total_tests = total_passed + total_failed
    pct = int(100 * total_passed / total_tests) if total_tests > 0 else 0
    
    for i, report in enumerate(all_reports, 1):
        print(f"\n{i}. Groupe de tests:")
        for test_name, result in report.tests.items():
            status = "✓" if result["passed"] else "✗"
            print(f"   {status} {test_name}")
    
    print("\n" + "="*70)
    print(f"✓ Total: {total_passed}/{total_tests} tests réussis ({pct}%)")
    print("="*70)
    
    return total_failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
