import pika
import json
import time
from datetime import datetime

def connect_rabbitmq():
    credentials = pika.PlainCredentials('admin', 'admin')
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host='localhost',
            credentials=credentials
        )
    )
    return connection

def send_task(task_id, duration=2):
    connection= connect_rabbitmq()
    channel = connection.channel()
    
    queue_name = 'task_queue'
    channel.queue_declare(queue=queue_name, durable=True)

    task = {
        'task_id': task_id,
        'duration': duration,
        'created_at': datetime.now().isoformat(),
        'type': 'processing_task'
    }

    channel.basic_publish(
        exchange='',
        routing_key=queue_name,
        body=json.dumps(task),
        properties=pika.BasicProperties(
            delivery_mode=2
        )
    )

    print(f"Sent task: {task_id} (duration: {duration} seconds)")
    connection.close()

def main():
    print ("Producer starting...")
    
    tasks = [
        ("task_1", 3),
        ("task_2", 1),
        ("task_3", 4),
        ("task_4", 2),
        ("task_5", 1),
    ]

    for task_id, duration in tasks:
        send_task(task_id, duration)
        time.sleep(0.5)

    print("All tasks sent")


if __name__ == '__main__':
    main()


