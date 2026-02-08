from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGO_URI: str = "mongodb+srv://Event-Driven-Product-Management-Microservice-Platform:Event%40123@cluster0.gzt9exc.mongodb.net/?appName=Cluster0"
    REDIS_URI: str = "redis://redis:6379/0"
    KAFKA_BOOTSTRAP_SERVERS: str = "kafka:9092"
    KAFKA_TOPIC: str = "product-events"
    JAEGER_HOST: str = "jaeger"
    JAEGER_PORT: int = 6831

    class Config:
        env_file = ".env"

settings = Settings()
