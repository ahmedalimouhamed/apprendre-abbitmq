FROM python:3.10-slim

WORKDIR /app
COPY producer.py .
COPY requirement.txt .

RUN pip install --no-cache-dir -r requirement.txt

CMD ["python", "producer.py"]