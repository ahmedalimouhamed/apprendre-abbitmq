import pika, json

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

exchange_name = "order_topic"
queue_name = "shipping_queue"


channel.exchange_declare(exchange=exchange_name, exchange_type="topic")
channel.queue_declare(queue=queue_name)

channel.queue_bind(exchange=exchange_name, queue=queue_name, routing_key="order.shipped")

print("[Shipping] Waiting...")

def callback(ch, method, properties, body):
    print(f"[Shipping] {method.routing_key}: {body.decode()}")

channel.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=True)
channel.start_consuming()