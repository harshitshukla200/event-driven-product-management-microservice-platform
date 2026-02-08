import os
import pytest
from testcontainers.kafka import KafkaContainer

@pytest.mark.asyncio
async def test_inventory_consumer():
    with KafkaContainer('bitnami/kafka:3.6.0') as kafka:
        os.environ['KAFKA_BOOTSTRAP_SERVERS'] = kafka.get_bootstrap_server()
        # Start inventory service here (mock or subprocess)
        # Publish event to Kafka, verify consumer receives and processes
        # ...
