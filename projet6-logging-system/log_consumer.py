import pika, json, os
from datetime import datetime

class LogConsumer:
    def __init__(self):
        self.credentials = pika.PlainCredentials('admin', 'password')
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(
            host='localhost',
            port=5672,
            credentials=self.credentials
        ))
        self.channel = self.connection.channel()
        self.channel.exchange_declare(exchange='logs', exchange_type='fanout')

        result = self.channel.queue_declare(queue='', exclusive=True)
        self.queue_name = result.method.queue

        self.channel.queue_bind(exchange='logs', queue=self.queue_name)

    def callback(self, ch, method, properties, body):
        log_entry = json.loads(body)

        colors = {
            "debug": "\033[94m",
            "info": "\033[92m",
            "warning": "\033[93m",
            "error": "\033[91m"
        }

        reset_color = "\033[0m"

        color = colors.get(log_entry['level'], "\033[0m")

        print(f"{color}{log_entry['timestamp'][11:19]} [{log_entry['level'].upper():^7}] {log_entry['app']}: {log_entry['message']}{reset_color}")

        self.save_to_file(log_entry)

    def save_to_file(self, log_entry):
        log_dir = "./logs"
        os.makedirs(log_dir, exist_ok=True)
        filename = f"{log_dir}/application.log"
        
        with open(filename, 'a') as f:
            f.write(f"{log_entry['timestamp']} {log_entry['level'].upper():7} {log_entry['app']:10} {log_entry['message']}\n")

    def start_consuming(self):
        print("consumer de logs démarré...")
        print("En attente de logs (Ctrl+c pour arrêter)")
        print("-"*50)

        self.channel.basic_consume(
            queue=self.queue_name,
            on_message_callback=self.callback,
            auto_ack=True
        )
        self.channel.start_consuming()


if __name__ == '__main__':
    consumer = LogConsumer()
    consumer.start_consuming()


