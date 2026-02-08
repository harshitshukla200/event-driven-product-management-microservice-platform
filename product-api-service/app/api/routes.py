from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import JSONResponse
from .jwt import verify_jwt
from ..core.client import core_service_request
from ..tracing.tracing import start_trace_span

router = APIRouter()

@router.get("/api/v1/products/{product_id}")
async def get_product(product_id: str, request: Request, token: str = Depends(verify_jwt)):
    with start_trace_span(request):
        response = await core_service_request("GET", f"/products/{product_id}", request)
        return JSONResponse(content=response)

@router.post("/api/v1/products")
async def create_product(request: Request, token: str = Depends(verify_jwt)):
    with start_trace_span(request):
        body = await request.json()
        response = await core_service_request("POST", "/products", request, json=body)
        return JSONResponse(content=response)

@router.put("/api/v1/products/{product_id}")
async def update_product(product_id: str, request: Request, token: str = Depends(verify_jwt)):
    with start_trace_span(request):
        body = await request.json()
        response = await core_service_request("PUT", f"/products/{product_id}", request, json=body)
        return JSONResponse(content=response)

@router.delete("/api/v1/products/{product_id}")
async def delete_product(product_id: str, request: Request, token: str = Depends(verify_jwt)):
    with start_trace_span(request):
        response = await core_service_request("DELETE", f"/products/{product_id}", request)
        return JSONResponse(content=response)
