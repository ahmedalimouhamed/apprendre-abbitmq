import pika
import time
import json

def connect_rabbitmq():
    credentials = pika.PlainCredentials('admin', 'admin')
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host='localhost',
            credentials=credentials
        )
    )
    
    return connection

def main():
    print("Worker starting...")
    
    connection = connect_rabbitmq()
    channel = connection.channel()
    
    queue_name = 'task_queue'
    channel.queue_declare(queue=queue_name, durable=True)

    print(f"Worker connected. waiting for tasks in queue: {queue_name}")

    def process_task(ch, method, properties, body):
        try:
            task_data = json.loads(body.decode())
            task_id = task_data.get('task_id')
            duration = task_data.get('duration', 1)

            print(f"Prcessint task {task_id} (will take {duration} seconds)...")
            time.sleep(duration)
            print(f"Task {task_id} completed")

            #confirmer la récéption
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            print(f"Error Processing task: {e}")
    
    channel.basic_qos(prefetch_count=1)
    
    channel.basic_consume(
        queue=queue_name,
        on_message_callback=process_task,
        auto_ack=False
    )

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print("Worker stopped")
    finally:
        connection.close()

if __name__ == '__main__':
    main()
