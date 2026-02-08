import os
import pytest
from testcontainers.mongodb import MongoDbContainer
from testcontainers.redis import RedisContainer
from testcontainers.kafka import KafkaContainer
import httpx

@pytest.mark.asyncio
async def test_product_lifecycle():
    with MongoDbContainer('mongo:6.0') as mongo, \
         RedisContainer('redis:7.2') as redis, \
         KafkaContainer('bitnami/kafka:3.6.0') as kafka:
        os.environ['MONGO_URI'] = mongo.get_connection_url()
        os.environ['REDIS_URI'] = f"redis://{redis.get_container_host_ip()}:{redis.get_exposed_port(6379)}/0"
        os.environ['KAFKA_BOOTSTRAP_SERVERS'] = kafka.get_bootstrap_server()
        # Start services here (mock or subprocess)
        # Create product via API
        async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
            resp = await client.post("/api/v1/products", json={"name": "Test", "price": 10.0, "stock": 5})
            assert resp.status_code == 200
            product_id = resp.json()["id"]
            # Read product (should hit cache)
            resp = await client.get(f"/api/v1/products/{product_id}")
            assert resp.status_code == 200
            # Update product
            resp = await client.put(f"/api/v1/products/{product_id}", json={"name": "Test2", "price": 12.0, "stock": 7})
            assert resp.status_code == 200
            # Delete product
            resp = await client.delete(f"/api/v1/products/{product_id}")
            assert resp.status_code == 200
