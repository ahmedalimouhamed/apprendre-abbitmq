# Essayez ce Dockerfile modifié :
FROM python:3.10-slim

WORKDIR /app

# Copier requirements d'abord (meilleure pratique Docker)
COPY requirement.txt .

RUN pip install --no-cache-dir -r requirement.txt

# Puis copier le code
COPY consumer.py .

# Ajouter un echo pour debug
CMD ["sh", "-c", "echo 'Consumer starting...' && python consumer.py"]