import pika
import time


credentials = pika.PlainCredentials('admin', 'admin')

# Retry loop pour connecter au RabbitMQ
for attempt in range(10):
    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host='localhost',  # identique au producer
                credentials=credentials
            )
        )
        print("Consumer connected to RabbitMQ")
        break
    except Exception as e:
        print(f"Failed to connect to RabbitMQ: {e}")
        time.sleep(5)
else:
    raise Exception("Cannot connect to RabbitMQ after 10 attempts")

channel = connection.channel()

exchange_name = "notifications"
queue_name = "email_queue"

# Déclarer l'exchange identique au producer
channel.exchange_declare(exchange=exchange_name, exchange_type="direct", durable=True)

# Déclarer la queue (durable pour matcher le producer si nécessaire)
channel.queue_declare(queue=queue_name, durable=True)

# Lier la queue aux routing keys que le producer utilise pour les emails
routing_keys = ["email.info", "email.error", "sms.info", "sms.warning", "sms.error"]
for key in routing_keys:
    channel.queue_bind(queue=queue_name, exchange=exchange_name, routing_key=key)

print("[*] Waiting for messages...")

def callback(ch, method, properties, body):
    print(f"[Consumer] Received ({method.routing_key}): {body.decode()}")
    ch.basic_ack(delivery_tag=method.delivery_tag)  

channel.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=False)

try:
    channel.start_consuming()
except KeyboardInterrupt:
    print("Consumer stopped by user")
finally:
    channel.close()
    connection.close()
