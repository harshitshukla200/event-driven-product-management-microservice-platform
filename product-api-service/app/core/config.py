from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    CORE_SERVICE_URL: str = "http://product-core-service:8000"
    JWT_SECRET: str = "changeme"
    JAEGER_HOST: str = "jaeger"
    JAEGER_PORT: int = 6831

    class Config:
        env_file = ".env"

settings = Settings()
