import pika
import json
import time
import os

connection_params = pika.ConnectionParameters(
    host=os.getenv("RABBITMQ_HOST", "localhost"),
    port=5672,
    credentials=pika.PlainCredentials('admin', 'password')
)

def send_message():
    try:
        connection = pika.BlockingConnection(connection_params)
        channel = connection.channel()

        channel.queue_declare(queue='hello')

        message = {
            "id": 1,
            "text": "Bonjour RabbitMQ",
            "timestamp": time.time()
        }

        channel.basic_publish(
            exchange='',
            routing_key='hello',
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2
            )
        )
        print("[x] Sent %r" % message)
    except Exception as e:
        print("[x] Error: %r" % e)
    finally:
        connection.close()

if __name__ == "__main__":
    send_message()