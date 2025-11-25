import pika
import time

credentials = pika.PlainCredentials('admin', 'admin')

# Retry connexion RabbitMQ
for i in range(10):
    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(host='localhost', credentials=credentials)
        )
        print("Connexion à RabbitMQ réussie")
        break
    except pika.exceptions.AMQPConnectionError:
        print("RabbitMQ non prêt, attente 2s...")
        time.sleep(2)
else:
    raise Exception("Impossible de se connecter à RabbitMQ après 10 essais")

channel = connection.channel()

exchange_name = "notifications"
channel.exchange_declare(exchange=exchange_name, exchange_type="direct", durable=True)

messages = [
    ("email.info", "Email : Bienvenue utilisateur!"),
    ("sms.warning", "SMS : Problème détecté"),
    ("email.error", "Email : Problème serveur")
]

for routing_key, message in messages:
    channel.basic_publish(
        exchange=exchange_name,
        routing_key=routing_key,
        body=message.encode(),
        properties=pika.BasicProperties(delivery_mode=2)
    )
    print(f"[x] Sent '{message}' with routing_key='{routing_key}'")
    time.sleep(1)

connection.close()
print("Messages envoyés")
