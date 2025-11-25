import pika
import json
import os
import time

connection_params = pika.ConnectionParameters(
    host=os.getenv('RABBITMQ_HOST', 'localhost'),
    port=5672,
    credentials=pika.PlainCredentials('admin', 'password')
)

def callback(ch, method, properties, body):
    try:
        message = json.loads(body)
        print(f"  [x] Message reçu: {message}")

        time.sleep(1)
        print("  [x] Traitement terminé")

        ch.basic_ack(delivery_tag=method.delivery_tag)
    except json.JSONDecodeError:
        print("  [x] Message texe reçu: {body.decode()}")

def start_consumer():
    try:
        connection = pika.BlockingConnection(connection_params)
        channel = connection.channel()

        channel.queue_declare(queue='hello')

        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(
            queue='hello', 
            on_message_callback=callback,
            auto_ack=False
        )

        print('  [x] En attente des messages. Appuyez Ctrl+C pour quitter.')
        channel.start_consuming()
    except Exception as e:
        print(f"  [x] Error: {e}")

if __name__ == "__main__":
    start_consumer()
        
        