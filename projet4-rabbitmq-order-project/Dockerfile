FROM python:3.12-slim

WORKDIR /app
COPY app /app/

RUN pip install --no-cache-dir -r requirements.txt

# Le CMD reste le même
CMD ["python", "producer_orders.py"]
