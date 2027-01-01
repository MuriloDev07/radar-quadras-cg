import json
import os
import uuid

import pika

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
REPORTS_QUEUE = "reports_queue"
REPORTS_DLX = "reports_dlx"
REPORTS_DLQ = "reports_dlq"


def publish_report_created(report_id: int, court_id: int):
    params = pika.URLParameters(RABBITMQ_URL)
    connection = pika.Connection(params)

    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "report.created",
        "payload": {"report_id": report_id, "court_id": court_id},
        "attempts": 0,
        "max_attempts": 3,
    }

    try:
        channel = connection.channel()
        channel.exchange_declare(
            exchange=REPORTS_DLX, exchange_type="direct", durable=True
        )
        channel.queue_declare(queue=REPORTS_DLQ, durable=True)
        channel.queue_bind(
            queue=REPORTS_DLQ, exchange=REPORTS_DLX, routing_key=REPORTS_DLQ
        )
        channel.queue_declare(
            queue=REPORTS_QUEUE,
            durable=True,
            arguments={
                "x-dead-letter-exchange": REPORTS_DLX,
                "x-dead-letter-routing-key": REPORTS_DLQ,
            },
        )
        channel.basic_publish(
            exchange="",
            routing_key=REPORTS_QUEUE,
            body=json.dumps(event),
            properties=pika.BasicProperties(delivery_mode=2),
        )
    finally:
        connection.close()
