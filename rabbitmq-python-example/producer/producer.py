import pika
import time

credentials = pika.PlainCredentials('admin', 'admin')

for attempt in range(10):
    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host='localhost',
                credentials=credentials
            )
        )

        print("Producer connected to Rabbitmq")
        break
    
    except:
        print("Failed to connect to Rabbitmq")
        time.sleep(5)
else:
    raise Exception("Cannot connect to Rabbitmq")

channel = connection.channel()

exchange_name = "notifications"
channel.exchange_declare(exchange=exchange_name, exchange_type="direct", durable=True)

messages = [
    ("email.info", "Mail: welcome!"),
    ("email.error", "Mail: serveur error!"),
    ("sms.info", "SMS: welcome!"),
    ("sms.warning", "SMS: something wrong!"),
    ("sms.error", "SMS: serveur error!")
]

for key, msg in messages:
    channel.basic_publish(
        exchange=exchange_name,
        routing_key=key,
        body=msg.encode(),
        properties=pika.BasicProperties(delivery_mode=2)
    )
    print(f"[Producer] Sent '{msg}' with routing key '{key}'")
    time.sleep(1)

connection.close()


        