import json
import os
import time

import pika


def _connection_params() -> pika.ConnectionParameters:
    return pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "rabbitmq"),
        credentials=pika.PlainCredentials(
            os.getenv("RABBITMQ_USER", "admin"),
            os.getenv("RABBITMQ_PASSWORD", "admin"),
        ),
    )


def connect_with_retry(retries: int = 10, delay: float = 3.0) -> pika.BlockingConnection:
    for attempt in range(retries):
        try:
            return pika.BlockingConnection(_connection_params())
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(delay)
            else:
                raise e
    raise RuntimeError("Failed to connect to RabbitMQ after all retries")


def publish(queue: str, body: dict) -> None:
    connection = pika.BlockingConnection(_connection_params())
    channel = connection.channel()
    channel.queue_declare(queue=queue, durable=True)
    channel.basic_publish(
        exchange="",
        routing_key=queue,
        body=json.dumps(body),
        properties=pika.BasicProperties(delivery_mode=2),
    )
    connection.close()
