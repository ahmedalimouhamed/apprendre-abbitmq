import pika, json, time, random, os, time, argparse, logging
from datetime import datetime

def setup_args():
    parser = argparse.ArgumentParser(description='Log Producer')
    parser.add_argument('--app-name', required=True, help="Nom de l'application")
    parser.add_argument('--log-level', default='info', choices=['debug', 'info', 'warning', 'error'], help="Niveau de log par defaut")
    return parser.parse_args()

class LgProducer:
    def __init__(self, app_name):
        self.app_name = app_name
        self.credentials = pika.PlainCredentials('admin', 'password')
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(
            host='localhost',
            port=5672,
            credentials=self.credentials
        ))

        self.channel = self.connection.channel()
        self.channel.exchange_declare(exchange='logs', exchange_type='fanout')

    def send_logs(self, level, message):
        log_entry = {
            'app': self.app_name,
            'level': level,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'pid': os.getpid()
        }

        self.channel.basic_publish(
            exchange='logs',
            routing_key='',
            body=json.dumps(log_entry)
        )

        print(f"[{log_entry['level'].upper()}] {log_entry['app']} : {message}")

    def generate_logs(self, default_level='info'):
        levels = ['debug', 'info', 'warning', 'error']
        messages = {
            'debug': [
                "debug message",
                "Processing data",
                "cache hit",
                "cache miss"
            ],
            "info": [
                "Application started",
                "User logged in",
                "Application stopped",
                "Data saved"
                "Application paused"
            ],
            "warning": [
                "High memory usage",
                "Disk space low",
                "Slow response time",
                "Retry attempt failed"
            ],
            "error": [
                "Database connection failed",
                "File not found",
                "External service failed",
                "Authentication failed"
            ]
        }

        print(f"{self.app_name} démarre la génération de logs...")

        for i in range(20):
            if random.random() < 0.6:
                level = default_level
            else:
                level = random.choice(levels)

            message = random.choice(messages[level])
            self.send_logs(level, f"{message} #{i+1}")
            time.sleep(random.uniform(1, 3))

    def close(self):
        self.connection.close()


if __name__ == '__main__':
    args = setup_args()
    producer = LgProducer(app_name=args.app_name)
    
    try:
        producer.generate_logs(args.log_level)
    finally:
        producer.close()

            
        