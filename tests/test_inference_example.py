#!/usr/bin/env python3
"""
Exemple de test d'inférence pour l'API YOLO.

Crée une image de test et effectue une prédiction via l'API.
"""

import base64
import io
import json
import sys
from pathlib import Path

import requests
from PIL import Image, ImageDraw


def create_test_image(output_path: str = "test_image.jpg") -> str:
    """Crée une image de test avec du texte et des formes."""
    # Créer une image 640x640
    img = Image.new('RGB', (640, 640), color=(220, 220, 220))
    draw = ImageDraw.Draw(img)
    
    # Ajouter quelques formes et lignes
    draw.rectangle([50, 50, 200, 200], outline='blue', width=5)
    draw.ellipse([300, 300, 500, 500], outline='red', width=5)
    draw.line([0, 0, 640, 640], fill='green', width=3)
    
    # Ajouter du texte
    try:
        draw.text((10, 10), "Test Image for YOLO", fill='black')
    except:
        # Si la police par défaut ne fonctionne pas, ignorer
        pass
    
    # Sauvegarder l'image
    img.save(output_path, 'JPEG')
    print(f"✓ Image de test créée: {output_path}")
    
    return output_path


def test_predict_file(api_url: str = "http://localhost:8000", image_path: str = "test_image.jpg") -> dict:
    """Test l'endpoint /predict_file."""
    try:
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                f"{api_url}/predict_file",
                files=files,
                params={"conf_threshold": 0.5},
                timeout=30
            )
        
        if response.status_code == 200:
            result = response.json()
            print("✓ Prédiction réussie!")
            print(f"  Détections: {result.get('detections', 0)}")
            print(f"  Objets trouvés: {result.get('classes_found', [])}")
            print(f"  Confiances: {result.get('confidence_scores', [])}")
            return result
        else:
            print(f"✗ Erreur HTTP {response.status_code}: {response.text}")
            return {}
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return {}


def test_predict_base64(api_url: str = "http://localhost:8000", image_path: str = "test_image.jpg") -> dict:
    """Test l'endpoint /predict avec image en base64."""
    try:
        # Lire et encoder l'image
        with open(image_path, 'rb') as f:
            img_bytes = f.read()
        
        img_base64 = base64.b64encode(img_bytes).decode()
        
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
        
        if response.status_code == 200:
            result = response.json()
            print("✓ Prédiction (base64) réussie!")
            print(f"  Détections: {result.get('detections', 0)}")
            print(f"  Objets trouvés: {result.get('classes_found', [])}")
            print(f"  Confiances: {result.get('confidence_scores', [])}")
            return result
        else:
            print(f"✗ Erreur HTTP {response.status_code}: {response.text}")
            return {}
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return {}


def main():
    """Exécute les tests."""
    api_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    image_path = sys.argv[2] if len(sys.argv) > 2 else "test_image.jpg"
    
    print("\n" + "="*60)
    print("🧪 Test d'Inférence YOLO API")
    print("="*60)
    print(f"API URL: {api_url}\n")
    
    # Créer une image de test si elle n'existe pas
    if not Path(image_path).exists():
        create_test_image(image_path)
    else:
        print(f"✓ Utilisation de l'image existante: {image_path}")
    
    # Test 1: Health check
    print("\n📡 Health check...")
    try:
        response = requests.get(f"{api_url}/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            print(f"✓ API healthy: {health.get('status')}")
            print(f"  Modèle chargé: {health.get('model_loaded')}")
        else:
            print(f"✗ Health check échoué: {response.status_code}")
    except Exception as e:
        print(f"✗ Impossible de contacter l'API: {e}")
        sys.exit(1)
    
    # Test 2: Prédiction (fichier)
    print("\n🎯 Test prédiction (fichier)...")
    test_predict_file(api_url, image_path)
    
    # Test 3: Prédiction (base64)
    print("\n🎯 Test prédiction (base64)...")
    test_predict_base64(api_url, image_path)
    
    print("\n" + "="*60)
    print("✅ Tests terminés!")
    print("="*60)


if __name__ == "__main__":
    main()
