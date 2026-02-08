
import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from .models.product import Product
from .crud.product_crud import get_product, create_product, update_product, delete_product
from .db.mongodb import client
from .cache.redis_cache import get_product_cache, set_product_cache, delete_product_cache
from .outbox.transactional_outbox import run_transaction
from .tracing.tracing import FastAPIInstrumentor, start_trace_span
from app.bridge.logging_config import setup_logging
import json

logger = setup_logging(__name__)

app = FastAPI(title="Product Core Service")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception caught: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error"},
    )

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/ready")
def ready():
    return {"status": "ready"}

# Instrument FastAPI for tracing
FastAPIInstrumentor.instrument_app(app)

@app.get("/products/{product_id}")
async def read_product(product_id: str, request: Request):
    with start_trace_span(request):
        cached = await get_product_cache(product_id)
        if cached:
            return json.loads(cached)
        product = await get_product(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        await set_product_cache(product_id, product.json())
        return product.dict()

@app.post("/products")
async def create(product: Product, request: Request):
    async def txn(session):
        product_id = await create_product(product, session)
        return product_id
    with start_trace_span(request):
        product_id = await run_transaction(client, txn)
        await delete_product_cache(product_id)
        return {"id": product_id}

@app.put("/products/{product_id}")
async def update(product_id: str, product: Product, request: Request):
    async def txn(session):
        await update_product(product_id, product, session)
    with start_trace_span(request):
        await run_transaction(client, txn)
        await delete_product_cache(product_id)
        return {"id": product_id}

@app.delete("/products/{product_id}")
async def delete(product_id: str, request: Request):
    async def txn(session):
        await delete_product(product_id, session)
    with start_trace_span(request):
        await run_transaction(client, txn)
        await delete_product_cache(product_id)
        return {"id": product_id}
