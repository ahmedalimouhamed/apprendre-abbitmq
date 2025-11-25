import pika

credentials = pika.PlainCredentials('admin', 'admin')
connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost', credentials=credentials)
)
channel = connection.channel()

exchange_name = "notifications"
channel.exchange_declare(exchange=exchange_name, exchange_type="direct", durable=True)

# Queue temporaire
result = channel.queue_declare(queue='', exclusive=True)
queue_name = result.method.queue

# Bind sur email.*
channel.queue_bind(exchange=exchange_name, queue=queue_name, routing_key="email.*")

print(" [*] Waiting for messages email.*. To exit press CTRL+C")

def callback(ch, method, properties, body):
    print(f" [x] Received {body.decode()} (routing_key={method.routing_key})")
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_consume(queue=queue_name, on_message_callback=callback)
channel.start_consuming()
