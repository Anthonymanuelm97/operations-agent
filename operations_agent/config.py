from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    groq_api_key: SecretStr = Field(..., min_length=1)
    model: str = Field(default="openai/gpt-oss-120b")
    max_quantity_per_item: int = Field(default=20, ge=1)
    minimum_order_amount: float = Field(default=0, ge=0)

    # Additional business rules
    max_distinct_products: int = Field(default=3, ge=1)
    maximum_order_amount: float = Field(default=200, gt=0)

    timeout_seconds: float = Field(default=30.0, gt=0)
    max_attempts: int = Field(default=3, ge=1)
    base_delay: float = Field(default=1.0, ge=0)
    max_delay: float = Field(default=20.0, ge=0)


def load_settings() -> Settings:
    return Settings()