import asyncio
from .dispatcher.dispatcher import poll_outbox
from .tracing.tracing import tracer
from app.bridge.logging_config import setup_logging

logger = setup_logging(__name__)

async def main():
    logger.info("Outbox Dispatcher service starting...")
    await poll_outbox()

if __name__ == "__main__":
    asyncio.run(main())
