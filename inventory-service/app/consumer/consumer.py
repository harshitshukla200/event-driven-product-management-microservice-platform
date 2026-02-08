from confluent_kafka import Consumer
from ..tracing.tracing import continue_trace_span
from app.db.mongodb import processed_events_collection
from ..config import settings
from app.bridge.logging_config import setup_logging
import json
import asyncio

logger = setup_logging(__name__)

KAFKA_BOOTSTRAP_SERVERS = settings.KAFKA_BOOTSTRAP_SERVERS
KAFKA_TOPIC = settings.KAFKA_TOPIC

consumer = Consumer({
    'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS,
    'group.id': 'inventory-service',
    'auto.offset.reset': 'earliest'
})
consumer.subscribe([KAFKA_TOPIC])

async def consume_events():
    logger.info(f"Subscribed to topic: {KAFKA_TOPIC}")
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            await asyncio.sleep(0.1)
            continue
        if msg.error():
            logger.error(f"Kafka error: {msg.error()}")
            continue
        
        payload = msg.value().decode('utf-8')
        headers = dict(msg.headers() or [])
        
        with continue_trace_span("InventoryService.ConsumeEvent", headers):
            try:
                event = json.loads(payload)
                event_id = event.get("id") or str(event)
                
                if await processed_events_collection.find_one({"event_id": event_id}):
                    logger.info(f"Skipping duplicate event: {event_id}")
                    continue

                logger.info(f"Processing event: {event_id}")
                
                await processed_events_collection.insert_one({"event_id": event_id})
                
            except Exception as e:
                logger.error(f"Event processing failed: {e}")
