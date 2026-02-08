

import asyncio
from fastapi import FastAPI
from .consumer.consumer import consume_events
from app.bridge.logging_config import setup_logging

logger = setup_logging(__name__)

app = FastAPI(title="Inventory Service")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/ready")
def ready():
    return {"status": "ready"}

async def main():
    logger.info("Inventory Service starting...")
    await consume_events()

if __name__ == "__main__":
    asyncio.run(main())
