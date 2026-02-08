from motor.motor_asyncio import AsyncIOMotorClient

async def run_transaction(client: AsyncIOMotorClient, coro):
    async with await client.start_session() as session:
        async with session.start_transaction():
            return await coro(session)
