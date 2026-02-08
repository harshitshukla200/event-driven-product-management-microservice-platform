# Product CRUD Microservice Platform (Event-Driven Architecture)

## Overview
This project is an enterprise-grade, event-driven microservice ecosystem for managing Product data. It has been hardened for production with robust messaging, distributed tracing, and strict configuration management.

## Architecture Diagram
```mermaid
graph TD
    Client[Client] --> API[Product-API-Service]
    API --> Core[Product-Core-Service]
    Core -- "Transaction + Outbox" --> Mongo[(MongoDB)]
    Dispatcher[Outbox-Dispatcher] -- Polls + Backoff --> Mongo
    Dispatcher -- Publishes --> Kafka[(Kafka)]
    Dispatcher -- Invalidates --> Redis[(Redis Cache)]
    Inventory[Inventory-Service] -- Consumes + Idempotency --> Kafka
    
    subgraph Observability
        Jaeger[Jaeger]
        Logging[Structured Logging]
        API --- Jaeger
        Core --- Logging
        Dispatcher --- Logging
        Inventory --- Jaeger
    end
```

## Resilience & Quality Features
- **Transactional Outbox**: Guaranteed atomicity between database updates and event publishing.
- **Robust Dispatching**: Outbox Dispatcher features **Exponential Backoff** and **Dead Letter Queue (DLQ)** for failed Kafka messages.
- **Message Idempotency**: Inventory Service ensures "Exactly-Once" processing by tracking processed event IDs.
- **Configuration Hardening**: Strict environment validation using **Pydantic Settings**.
- **Shared Bridge**: Centralized models and logging configuration in the `/bridge` directory.
- **Global Error Handling**: Unified exception management across all FastAPI services.

## Services
- **Product-API-Service**: API Gateway, JWT validation, distributed tracing, and global error handling.
- **Product-Core-Service**: CRUD logic, MongoDB transactions, transactional outbox, and Redis caching.
- **Outbox-Dispatcher**: Polls outbox, manages retries with backoff, and publishes to Kafka.
- **Inventory-Service**: Idempotent Kafka consumer for downstream event processing.

## Tech Stack
- **Python**: FastAPI (Asynchronous)
- **Database**: MongoDB (Motor async driver)
- **Caching**: Redis (aioredis)
- **Messaging**: Apache Kafka (confluent-kafka)
- **Observability**: Jaeger (OpenTelemetry) & Structured Logging
- **Configuration**: Pydantic Settings
- **Infrastructure**: Docker Compose & Kubernetes

## Folder Structure
- `/product-api-service`: Gateway service.
- `/product-core-service`: Core domain logic and persistence.
- `/outbox-dispatcher`: Reliability layer for event delivery.
- `/inventory-service`: Downstream consumer.
- `/bridge`: Shared models and logging logic.
- `/k8s`: Kubernetes manifests with resource limits and probes.

## Project Structure
```text
.
+---bridge                      # Shared libraries
|       logging_config.py
|       models.py
+---inventory-service           # Downstream consumer
|   \---app
|       +---consumer
|       +---db
|       \---tracing
+---outbox-dispatcher           # Reliability layer
|   \---app
|       +---cache
|       +---db
|       +---dispatcher
|       +---kafka
|       \---tracing
+---product-api-service         # Gateway
|   \---app
|       +---api
|       +---core
|       \---tracing
+---product-core-service        # Core domain
|   \---app
|       +---cache
|       +---crud
|       +---db
|       +---models
|       +---outbox
|       \---tracing
\---k8s                         # Orchestration
```

## Event Flow Diagram
Detailed sequence of a product creation event:

```mermaid
sequenceDiagram
    participant User
    participant Gateway as Product-API-Service
    participant Core as Product-Core-Service
    participant DB as MongoDB
    participant Dispatcher as Outbox-Dispatcher
    participant Kafka
    participant Inventory as Inventory-Service

    User->>Gateway: POST /api/v1/products
    Gateway->>Gateway: Validate JWT
    Gateway->>Core: POST /products
    Core->>DB: Start Transaction
    Core->>DB: Insert Product
    Core->>DB: Insert Outbox Event
    Core->>DB: Commit Transaction
    Core-->>Gateway: 201 Created
    Gateway-->>User: product_id

    loop Every 2 Seconds
        Dispatcher->>DB: Poll unpublished events
        DB-->>Dispatcher: Event list
        Dispatcher->>Kafka: Publish Event (with retry)
        Kafka-->>Dispatcher: ACK
        Dispatcher->>DB: Mark as Published
        Dispatcher->>Redis: Invalidate Cache
    end

    Kafka->>Inventory: Consume Event
    Inventory->>DB: Check Idempotency (Processed ID)
    Inventory->>DB: Update Local State
    Inventory->>DB: Mark ID as Processed
```

## Setup Instructions
### 1. Docker Compose (Local Development)
```sh
docker-compose up --build
```
- **Access API**: http://localhost:8000
- **Jaeger Dashboard**: http://localhost:16686
- **API Docs (Swagger)**: http://localhost:8000/docs

### 2. Kubernetes (Production)
Apply manifests in the `k8s/` folder:
```sh
kubectl apply -f k8s/
```

## Observability
- **Distributed Tracing**: Enabled across all services with Jaeger.
- **Structured Logging**: Standardized logs for ELK/EFK integration.
- **Health Probes**: Liveness and Readiness probes configured for all services.

---
For any questions or contributions, please open an issue or pull request.
