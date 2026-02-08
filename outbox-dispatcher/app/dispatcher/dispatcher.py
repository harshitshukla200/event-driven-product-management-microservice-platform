import asyncio
import time
from ..db.mongodb import outbox_collection, client
from ..kafka.producer import publish_event
from ..cache.redis_cache import delete_product_cache
from ..tracing.tracing import start_trace_span
from app.bridge.logging_config import setup_logging
from bson import ObjectId
import json

logger = setup_logging(__name__)

MAX_ATTEMPTS = 5
INITIAL_BACKOFF = 1  # seconds

async def poll_outbox():
    while True:
        # Find unpublished events that haven't reached max attempts
        # and are ready to be retried (current time > last_attempt + backoff)
        async for event in outbox_collection.find({"published": False}):
            event_id = str(event["_id"])
            payload = event["payload"]
            attempts = event.get("attempts", 0)
            last_attempt = event.get("last_attempt", 0)
            
            # Simple exponential backoff: retry after 2^attempts seconds
            wait_time = INITIAL_BACKOFF * (2 ** attempts)
            if time.time() < last_attempt + wait_time:
                continue

            trace_headers = event.get("trace_headers", {})
            with start_trace_span("OutboxDispatcher.PublishEvent"):
                try:
                    publish_event(payload, headers=[(k, v) for k, v in trace_headers.items()])
                    await outbox_collection.update_one({"_id": ObjectId(event_id)}, {"$set": {"published": True}})
                    product_id = json.loads(payload).get("id")
                    if product_id:
                        await delete_product_cache(product_id)
                except Exception as e:
                    new_attempts = attempts + 1
                    logger.error(f"Failed to publish event {event_id} (Attempt {new_attempts}): {e}")
                    
                    if new_attempts >= MAX_ATTEMPTS:
                        logger.warning(f"Moving event {event_id} to DLQ after {MAX_ATTEMPTS} failed attempts")
                        await outbox_collection.update_one(
                            {"_id": ObjectId(event_id)}, 
                            {"$set": {"status": "DLQ", "error": str(e), "published": False, "attempts": new_attempts}}
                        )
                    else:
                        await outbox_collection.update_one(
                            {"_id": ObjectId(event_id)}, 
                            {"$set": {"attempts": new_attempts, "last_attempt": time.time()}}
                        )
        await asyncio.sleep(2)
