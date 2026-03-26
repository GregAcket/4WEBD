import json
import os
import time

import pika


def _connection_params() -> pika.ConnectionParameters:
    return pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "rabbitmq"),
        credentials=pika.PlainCredentials(
            username=os.getenv("RABBITMQ_USER", "guest"),
            password=os.getenv("RABBITMQ_PASSWORD", "guest"),
        ),
    )


def publish(queue: str, body: dict) -> None:
    params = _connection_params()
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue=queue, durable=True)
    channel.basic_publish(
        exchange="",
        routing_key=queue,
        body=json.dumps(body),
        properties=pika.BasicProperties(delivery_mode=2),
    )
    connection.close()


def connect_with_retry(max_attempts: int = 0) -> pika.BlockingConnection:
    attempt = 0
    while True:
        try:
            return pika.BlockingConnection(_connection_params())
        except Exception:
            attempt += 1
            if max_attempts and attempt >= max_attempts:
                raise
            time.sleep(5)
