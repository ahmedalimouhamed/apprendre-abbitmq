import pika
import time
import json
import os

rabbit_host = "rabbitmq"

credentials = pika.PlainCredentials('admin', 'password')
connection_params = pika.ConnectionParameters(host=rabbit_host, port=5672, credentials=credentials)

for attempt in range(10):
    try:
        connection = pika.BlockingConnection(connection_params)
        print("Connected to RabbitMQ")
        break
    except pika.exceptions.AMQPConnectionError:
        print("RabbitMQ not ready, retrying in 5 seconds...")
        time.sleep(5)
else:
    raise Exception("Could not connect to RabbitMQ after several attempts")

channel = connection.channel()

# Déclaration des exchanges
exchange_topic = "orders_topic"
exchange_fanout = "orders_fanout"
channel.exchange_declare(exchange=exchange_topic, exchange_type='topic')
channel.exchange_declare(exchange=exchange_fanout, exchange_type='fanout')

# Messages
messages = [
    ("order.created", {"order_id": 1001, "customer": "Alice"}),
    ("order.paid", {"order_id": 1001, "amount": 210}),
    ("order.failed.payment", {"order_id": 1002}),
    ("order.shipped", {"order_id": 1001, "tracking": "XY-1293"})
]

for routing_key, data in messages:
    body = json.dumps(data)
    channel.basic_publish(exchange=exchange_topic, routing_key=routing_key, body=body)
    if routing_key == "order.created":
        channel.basic_publish(exchange=exchange_fanout, routing_key="", body=body)
    print(f"[x] Sent {routing_key}: {body}")
    time.sleep(1)

connection.close()
