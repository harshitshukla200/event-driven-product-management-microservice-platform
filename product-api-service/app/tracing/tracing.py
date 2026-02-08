from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
import os

JAEGER_HOST = os.getenv("JAEGER_HOST", "jaeger")
JAEGER_PORT = int(os.getenv("JAEGER_PORT", "6831"))

provider = TracerProvider(
    resource=Resource.create({SERVICE_NAME: "product-api-service"})
)
jaeger_exporter = JaegerExporter(
    collector_endpoint=f"http://{JAEGER_HOST}:14268/api/traces"
)
span_processor = BatchSpanProcessor(jaeger_exporter)
provider.add_span_processor(span_processor)
trace.set_tracer_provider(provider)

tracer = trace.get_tracer(__name__)

def start_trace_span(request):
    return tracer.start_as_current_span(f"{request.method} {request.url.path}")

def inject_trace_headers(headers, request):
    # OpenTelemetry propagator for HTTP headers
    from opentelemetry.propagate import inject
    inject(headers)
# Instrument FastAPI and HTTPX
FastAPIInstrumentor().instrument()
HTTPXClientInstrumentor().instrument()
