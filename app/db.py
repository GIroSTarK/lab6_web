from typing import Any

from fastapi import Request
from motor.motor_asyncio import (
    AsyncIOMotorClient,
    AsyncIOMotorCollection,
    AsyncIOMotorDatabase,
)

from .config import get_settings


async def init_mongo(app: Any) -> None:
    settings = get_settings()
    client = AsyncIOMotorClient(settings.mongodb_uri)
    db: AsyncIOMotorDatabase = client[settings.mongodb_db]

    app.state.mongo_client = client
    app.state.db = db
    app.state.cars_collection = db[settings.mongodb_collection_cars]

    # Ensure a unique index on 'number' (license plate number)
    await app.state.cars_collection.create_index("number", unique=True)


async def close_mongo(app: Any) -> None:
    client: AsyncIOMotorClient | None = getattr(app.state, "mongo_client", None)
    if client is not None:
        client.close()


def get_cars_collection(request: Request) -> AsyncIOMotorCollection:
    return request.app.state.cars_collection
