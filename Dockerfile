# Dockerfile pour ZenML + YOLO + MLflow + API
FROM python:3.11-slim

# Définir le répertoire de travail
WORKDIR /app

# Installer les dépendances système requises pour OpenCV et YOLO
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    curl \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libc6 \
    libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

# Copier les dépendances
COPY requirements.txt .

# Installer les dépendances Python
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copier le code source
COPY . .

# Exposer les ports
EXPOSE 5000 8000 8080

# Variables d'environnement par défaut
ENV MLFLOW_TRACKING_URI=http://localhost:5000
ENV YOLO_EXP_NAME=zenml_yolo_tiny_baseline
ENV API_HOST=0.0.0.0
ENV API_PORT=8000

# Commande par défaut : API d'inférence
# Cette commande peut être surchargée par docker-compose
CMD ["python", "-m", "uvicorn", "src.inference_api:app", "--host", "0.0.0.0", "--port", "8000"]
