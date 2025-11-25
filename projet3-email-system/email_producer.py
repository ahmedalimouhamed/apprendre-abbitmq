import pika
import json
import os
import time
import random
from datetime import datetime


def get_connection():
    credentials = pika.PlainCredentials(
        os.getenv("RABBITMQ_DEFAULT_USER", "admin"),
        os.getenv("RABBITMQ_DEFAULT_PASS", "password")
    )
    return pika.BlockingConnection(
        pika.ConnectionParameters(
            host=os.getenv("RABBITMQ_HOST", "localhost"),
            credentials=credentials
        )
    )


def generate_email_message():
    subjects = [
        "Welcome to our service",
        "Order confirmation",
        "Password Reset",
        "Newsletter",
        "Special Offer"
    ]

    recipients = [
        "user1@example.com",
        "user2@example.com",
        "user3@example.com",
        "admin@example.com"
    ]

    priorities = ["low", "medium", "high"]

    return {
        "id": random.randint(1000, 9999),
        "to": random.choice(recipients),
        "subject": random.choice(subjects),
        "body": f"Test email sent at {datetime.now().isoformat()}",
        "priority": random.choice(priorities),
        "timestamp": datetime.now().isoformat()
    }


def send_emails():
    connection = get_connection()
    channel = connection.channel()

    channel.queue_declare(queue="email_queue", durable=True)

    print("🔵 Envoi des emails...")

    for i in range(20):
        email = generate_email_message()

        channel.basic_publish(
            exchange="",
            routing_key="email_queue",
            body=json.dumps(email),
            properties=pika.BasicProperties(delivery_mode=2)
        )

        print(f"Email {i+1} envoyé → {email['to']} | {email['subject']}")
        time.sleep(0.5)

    connection.close()
    print("✔️ Tous les emails ont été envoyés.")


if __name__ == "__main__":
    send_emails()
