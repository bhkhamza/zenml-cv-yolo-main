#!/usr/bin/env python3
"""
Script de test pour l'API d'inférence YOLO.

Teste les endpoints de l'API et valide les réponses.
"""

import base64
import json
import sys
from pathlib import Path

import requests
from PIL import Image


def test_health(api_url: str = "http://localhost:8000") -> bool:
    """Test l'endpoint /health."""
    try:
        response = requests.get(f"{api_url}/health", timeout=5)
        print(f"✓ Health check: {response.status_code}")
        print(f"  Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False


def test_root(api_url: str = "http://localhost:8000") -> bool:
    """Test l'endpoint /."""
    try:
        response = requests.get(f"{api_url}/", timeout=5)
        print(f"✓ Root endpoint: {response.status_code}")
        print(f"  Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"✗ Root endpoint failed: {e}")
        return False


def create_test_image(width: int = 320, height: int = 320) -> Image.Image:
    """Crée une image de test (simple rectangle RGB)."""
    img = Image.new('RGB', (width, height), color=(73, 109, 137))
    return img


def test_predict_base64(api_url: str = "http://localhost:8000") -> bool:
    """Test l'endpoint /predict avec image en base64."""
    try:
        # Créer une image de test
        img = create_test_image()
        
        # Convertir en base64
        import io
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_base64 = base64.b64encode(img_bytes.getvalue()).decode()
        
        # Envoyer la requête
        payload = {
            "image_base64": img_base64,
            "conf_threshold": 0.5
        }
        
        response = requests.post(
            f"{api_url}/predict",
            json=payload,
            timeout=30
        )
        
        print(f"✓ Predict (base64): {response.status_code}")
        result = response.json()
        print(f"  Response: {json.dumps(result, indent=2)}")
        
        return response.status_code == 200 and result.get("success", False)
        
    except Exception as e:
        print(f"✗ Predict (base64) failed: {e}")
        return False


def test_predict_file(api_url: str = "http://localhost:8000", image_path: str = None) -> bool:
    """Test l'endpoint /predict_file avec fichier image uploadé."""
    try:
        # Utiliser une image existante ou créer une de test
        if image_path and Path(image_path).exists():
            file_path = image_path
        else:
            # Créer une image de test
            img = create_test_image()
            file_path = "/tmp/test_image.png"
            img.save(file_path)
        
        # Envoyer la requête
        with open(file_path, 'rb') as f:
            files = {"file": f}
            response = requests.post(
                f"{api_url}/predict_file",
                files=files,
                timeout=30
            )
        
        print(f"✓ Predict (file): {response.status_code}")
        result = response.json()
        print(f"  Response: {json.dumps(result, indent=2)}")
        
        return response.status_code == 200 and result.get("success", False)
        
    except Exception as e:
        print(f"✗ Predict (file) failed: {e}")
        return False


def test_api(api_url: str = "http://localhost:8000") -> bool:
    """Lance tous les tests."""
    print(f"Testing API at {api_url}\n")
    
    results = {
        "health": test_health(api_url),
        "root": test_root(api_url),
        "predict_base64": test_predict_base64(api_url),
        "predict_file": test_predict_file(api_url),
    }
    
    print("\n" + "="*60)
    print("Test Results:")
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}: {test_name}")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    print(f"\nTotal: {passed}/{total} tests passed")
    print("="*60)
    
    return all(results.values())


if __name__ == "__main__":
    api_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    success = test_api(api_url)
    sys.exit(0 if success else 1)
