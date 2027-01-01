import json
import signal
import threading

import pika

from app.services.queue import RABBITMQ_URL, REPORTS_DLQ, REPORTS_DLX, REPORTS_QUEUE

stop_event = threading.Event()
params = pika.URLParameters(RABBITMQ_URL)
connection = pika.Connection(params)


def handle_shutdown(signum, frame):
    print("[worker] Sinal de parada recebido, encerrando...")
    stop_event.set()


def callback(ch, method, properties, body):
    try:
        event = json.loads(body)
        print(
            f"[worker] Report #{event['payload']['report_id']}"
            "recebido para quadra #{event['payload']['court_id']}"
        )
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as err:
        print(f"Falha no processamento! Erro: {err}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


signal.signal(signal.SIGTERM, handle_shutdown)
signal.signal(signal.SIGINT, handle_shutdown)

try:
    channel = connection.channel()
    channel.exchange_declare(exchange=REPORTS_DLX, exchange_type="direct", durable=True)
    channel.queue_declare(queue=REPORTS_DLQ, durable=True)
    channel.queue_declare(
        queue=REPORTS_QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": REPORTS_DLX,
            "x-dead-letter-routing-key": REPORTS_DLQ,
        },
    )
    channel.basic_qos(prefetch_count=1)
    channel.queue_bind(queue=REPORTS_DLQ, exchange=REPORTS_DLX, routing_key=REPORTS_DLQ)
    channel.basic_consume(
        queue=REPORTS_QUEUE, on_message_callback=callback, auto_ack=False
    )
    print("[worker] Aguardando mensagens...")
    stop_event.wait()
except KeyboardInterrupt:
    print("[worker] Encerrado!")
finally:
    connection.close()
