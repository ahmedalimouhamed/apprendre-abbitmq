# Utilise une image Python légère
FROM python:3.11-slim

# Définit le répertoire de travail
WORKDIR /app

# Copie requirements si présent
COPY requirements.txt .

# Installation des dépendances (ignore erreur si requirements n'existe pas)
RUN pip install --no-cache-dir -r requirements.txt || true

# Copie tout le projet
COPY . .

# Commande par défaut (sera remplacée par docker-compose)
CMD ["python", "email_producer.py"]
