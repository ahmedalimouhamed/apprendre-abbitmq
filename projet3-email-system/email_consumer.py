import pika
import json
import os
import time
import random


class EmailConsumer:
    def __init__(self, name):
        self.name = name
        
        credentials = pika.PlainCredentials(
            os.getenv("RABBITMQ_DEFAULT_USER", "admin"),
            os.getenv("RABBITMQ_DEFAULT_PASS", "password")
        )
        
        self.connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=os.getenv("RABBITMQ_HOST", "localhost"),
                credentials=credentials
            )
        )

        self.channel = self.connection.channel()
    
    def process_email(self, email):
        print(f"{self.name} traite l'email : {email['subject']}")
        time.sleep(random.uniform(0.5, 3.0))

        if random.random() < 0.05:
            raise Exception("Erreur lors du traitement")
    
    def callback(self, ch, method, properties, body):
        try:
            email = json.loads(body)
            self.process_email(email)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            print(f"{self.name} a échoué : {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

    def start_consuming(self):
        self.channel.queue_declare(queue='email_queue', durable=True)
        self.channel.basic_qos(prefetch_count=1)

        self.channel.basic_consume(
            queue='email_queue',
            on_message_callback=self.callback
        )

        print(f"{self.name} est prêt et attend des emails...")
        self.channel.start_consuming()


if __name__ == "__main__":
    consumer_name = os.getenv("CONSUMER_NAME", "Consumer")
    EmailConsumer(consumer_name).start_consuming()
