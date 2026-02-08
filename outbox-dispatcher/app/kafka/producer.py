import os
from confluent_kafka import Producer
from ..config import settings

KAFKA_BOOTSTRAP_SERVERS = settings.KAFKA_BOOTSTRAP_SERVERS
KAFKA_TOPIC = settings.KAFKA_TOPIC

producer = Producer({
    'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS
})

def publish_event(event, headers=None):
    producer.produce(KAFKA_TOPIC, value=event, headers=headers)
    producer.flush()
