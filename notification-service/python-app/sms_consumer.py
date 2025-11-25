import pika

credentials = pika.PlainCredentials('admin', 'admin')
connection = pika.BlockingConnection(
    pika.ConnectionParameters(host="localhost", credentials=credentials)
)

channel = connection.channel()

exchange_name = "notifications"
queue_name = "sms_queue"

channel.exchange_declare(exchange=exchange_name, exchange_type="direct", durable=True)
channel.queue_declare(queue=queue_name)

channel.queue_bind(exchange=exchange_name, queue=queue_name, routing_key="sms.warning")

print("[*] Waiting for messages...")

def callback(ch, method, properties, body):
    print(f"[SMS] Received ({method.routing_key}): {body.decode()}")

channel.basic_consume(
    queue=queue_name,
    on_message_callback=callback,
    auto_ack=True
)

channel.start_consuming()