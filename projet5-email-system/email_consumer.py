import pika, json, time, os, random

class EmailConsumer:
    def __init__(self, name):
        self.name = name
        self.credentials = pika.PlainCredentials('admin', 'admin')
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(
            host='rabbitmq',
            port=5672,
            credentials=self.credentials
        ))
        self.channel = self.connection.channel()

    def process_email(self, email):
        print(f"{self.name} traite l'email: {email['subject']}")
        processing_time = random.uniform(0.5, 3.0)
        time.sleep(processing_time)

        if random.random() < 0.05:
            raise Exception("Erreur lors du traitement de l'email")

        print(f"{self.name} a terminé l'email {email['id']} en {processing_time:.2f} secondes")

    def callback(self, ch, method, properties, body):
        try:
            email = json.loads(body)
            self.process_email(email)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            print(f"{self.name} erreur avec l'email : {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

    def start_consuming(self):
        self.channel.queue_declare(queue='email_queue', durable=True)
        self.channel.basic_qos(prefetch_count=1)

        self.channel.basic_consume(
            queue='email_queue',
            on_message_callback=self.callback
        )

        print(f"{self.name} démarre et atted des emails...")
        self.channel.start_consuming()

if __name__ == '__main__':
    consumer_name = os.getenv('CONSUMER_NAME', 'Default-Consumer')
    consumer = EmailConsumer(name=consumer_name)
    consumer.start_consuming()
    