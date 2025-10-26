from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mongodb_uri: str = Field(default="mongodb://localhost:27018", alias="MONGODB_URI")
    mongodb_db: str = Field(default="cars_db", alias="MONGODB_DB")
    mongodb_collection_cars: str = Field(
        default="cars", alias="MONGODB_COLLECTION_CARS"
    )
    cors_origins: str = Field(default="*", alias="CORS_ORIGINS")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",
        env_ignore_empty=True,
        extra="ignore",
        populate_by_name=True,
    )

    def get_cors_origins(self) -> List[str]:
        # Accept comma separated string or single '*'
        raw = self.cors_origins or "*"
        items = [item.strip() for item in str(raw).split(",") if item.strip()]
        return items or ["*"]


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
