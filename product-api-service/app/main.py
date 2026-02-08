
import os
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from .api.routes import router
from .tracing.tracing import FastAPIInstrumentor, HTTPXClientInstrumentor
from app.bridge.logging_config import setup_logging

logger = setup_logging(__name__)

app = FastAPI(title="Product API Gateway")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception caught: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error"},
    )

app.include_router(router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/ready")
def ready():
    return {"status": "ready"}
    
@app.get("/")
async def root():
     return {"message": "Event-Driven Product Management API. See /docs for OpenAPI."}

# Instrument FastAPI and HTTPX for tracing
FastAPIInstrumentor.instrument_app(app)
HTTPXClientInstrumentor().instrument()
