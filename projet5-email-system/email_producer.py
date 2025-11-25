import pika, json, time, random, os
from datetime import datetime

def get_connection():
    credentials = pika.PlainCredentials('admin', 'admin')
    connection = pika.BlockingConnection(pika.ConnectionParameters(
        host= 'rabbitmq',
        port= 5672,
        credentials = credentials
    ))
    return connection

def generate_email_message():
    subjects = [
        "Welcome to our service", 
        "Your order has been processed", 
        "Your password has been reset", 
        "Newsletter subscription confirmation", 
        "Special offer"
    ]
    recepients = [
        "user1@example.com", 
        "user2@example.com", 
        "user3@example.com", 
        "admin@example.com"
    ]

    return {
        'id': random.randint(1000, 9999),
        'to': random.choice(recepients),
        'subject': random.choice(subjects),
        'body': f"This is a test email body generated at {datetime.now().isoformat()}",
        'priority': random.choice(["low", 'normal', 'high']),
        'timestamp': datetime.now().isoformat()
    }

def send_emails():
    connection = get_connection()
    channel = connection.channel()

    #Déclarer la queue
    channel.queue_declare(queue="email_queue", durable=True)

    print("Démarrage de l'envoi des emails...")

    for i in range(20):
        email = generate_email_message()
        channel.basic_publish(
            exchange='',
            routing_key='email_queue',
            body=json.dumps(email),
            properties=pika.BasicProperties(
                delivery_mode=2
            )
        )

        print(f"Email {i+1} envoyé à {email['to']} - {email['subject']}")
        time.sleep(0.5)

    connection.close()

if __name__ == '__main__':
    send_emails()