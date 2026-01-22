#!/bin/bash

# Exemples de commandes curl pour tester l'API YOLO
# Ces commandes peuvent être copiées et exécutées directement

API_URL="http://localhost:8000"

echo "=================================="
echo "🧪 Exemples d'utilisation de l'API"
echo "=================================="

# 1. Health check
echo ""
echo "1️⃣  Health Check"
echo "$ curl -X GET $API_URL/health"
curl -X GET "$API_URL/health" -s | jq .
echo ""

# 2. Root endpoint
echo "2️⃣  Info API"
echo "$ curl -X GET $API_URL/"
curl -X GET "$API_URL/" -s | jq .
echo ""

# 3. Prédiction avec fichier image
echo "3️⃣  Prédiction (avec fichier image)"
echo "Création d'une image test..."
python3 << 'EOF'
from PIL import Image
img = Image.new('RGB', (320, 320), color=(100, 100, 100))
img.save('/tmp/test_image.jpg')
print("✓ Image créée: /tmp/test_image.jpg")
EOF

echo "$ curl -X POST -F 'file=@/tmp/test_image.jpg' $API_URL/predict_file"
curl -X POST -F "file=@/tmp/test_image.jpg" \
     "$API_URL/predict_file" -s | jq .
echo ""

# 4. Prédiction avec base64 (si jq et base64 disponibles)
if command -v base64 &> /dev/null; then
    echo "4️⃣  Prédiction (avec image en base64)"
    
    # Créer l'image et la convertir en base64
    B64_IMG=$(python3 << 'EOF'
from PIL import Image
import base64
import io
img = Image.new('RGB', (320, 320), color=(100, 100, 100))
img_bytes = io.BytesIO()
img.save(img_bytes, format='PNG')
img_b64 = base64.b64encode(img_bytes.getvalue()).decode()
print(img_b64)
EOF
)
    
    echo "$ curl -X POST $API_URL/predict \\"
    echo "    -H 'Content-Type: application/json' \\"
    echo "    -d '{\"image_base64\": \"...\", \"conf_threshold\": 0.5}'"
    
    curl -X POST "$API_URL/predict" \
        -H "Content-Type: application/json" \
        -d "{\"image_base64\": \"$B64_IMG\", \"conf_threshold\": 0.5}" \
        -s | jq .
    echo ""
fi

# 5. Recharger le modèle
echo "5️⃣  Recharger le modèle"
echo "$ curl -X POST $API_URL/reload_model?exp_name=zenml_yolo_tiny_baseline"
curl -X POST "$API_URL/reload_model?exp_name=zenml_yolo_tiny_baseline" -s | jq .
echo ""

echo "=================================="
echo "✅ Exemples terminés"
echo "=================================="
