import pika, json, random, time

credentials = pika.PlainCredentials('admin', 'password')
connection_params = pika.ConnectionParameters(host="localhost", port=5672, credentials=credentials)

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

exchange_topic = "order_topic"

channel.queue_declare(queue="dlq_orders")

channel.queue_declare(
    queue="payment_retry_queue",
    arguments={
        "x-dead-letter-exchange": "",
        "x-dead-letter-routing-key": "payment_queue",
        "x-message-ttl": 5000
    }
)

channel.queue_declare(
    queue="payment_queue",
    arguments={
        "x-dead-letter-exchange": "",
        "x-dead-letter-routing-key": "dlq_orders"
    }
)

channel.exchange_declare(exchange=exchange_topic, exchange_type="topic")

channel.queue_bind(exchange=exchange_topic, queue="payment_queue", routing_key="order.paid")
channel.queue_bind(exchange=exchange_topic, queue="payment_queue", routing_key="order.failed.*")

print("[Payment] Waiting...")

def callback(ch, method, properties, body):
    data = json.loads(body)
    order_id = data["order_id"]
    print(f"[Payment] Processing  {method.routing_key} - Order {order_id}")

    if random.choice([True, False]):
        print("[Payment] ERROR -> sending to retry queue")
        ch.basic_publish(exchange="", routing_key="payment_retry_queue", body=body)
    else:
        print("[Payment] SUCCESS")
    
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_consume(queue="payment_queue", on_message_callback=callback)
channel.start_consuming()