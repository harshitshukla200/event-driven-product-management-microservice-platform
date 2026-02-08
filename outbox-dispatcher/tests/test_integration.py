import os
import pytest
from testcontainers.mongodb import MongoDbContainer
from testcontainers.redis import RedisContainer
from testcontainers.kafka import KafkaContainer

@pytest.mark.asyncio
async def test_outbox_dispatcher():
    with MongoDbContainer('mongo:6.0') as mongo, \
         RedisContainer('redis:7.2') as redis, \
         KafkaContainer('bitnami/kafka:3.6.0') as kafka:
        os.environ['MONGO_URI'] = mongo.get_connection_url()
        os.environ['REDIS_URI'] = f"redis://{redis.get_container_host_ip()}:{redis.get_exposed_port(6379)}/0"
        os.environ['KAFKA_BOOTSTRAP_SERVERS'] = kafka.get_bootstrap_server()
        # Start dispatcher here (mock or subprocess)
        # Insert event in outbox, verify publish and cache invalidation
        # ...
