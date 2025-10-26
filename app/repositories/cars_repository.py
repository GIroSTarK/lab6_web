from typing import Any, Dict, List, Optional

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from ..schemas import CarCreate, CarUpdate


def _build_filters(
    *,
    number: Optional[str] = None,
    year: Optional[int] = None,
    make: Optional[str] = None,
    color: Optional[str] = None,
    condition: Optional[str] = None,
    owner_last_name: Optional[str] = None,
    address: Optional[str] = None,
) -> Dict[str, Any]:
    filters: Dict[str, Any] = {}
    if number:
        filters["number"] = number.strip().upper()
    if year is not None:
        filters["year"] = year
    if make:
        filters["make"] = make
    if color:
        filters["color"] = color
    if condition:
        filters["condition"] = condition
    if owner_last_name:
        filters["owner_last_name"] = owner_last_name
    if address:
        filters["address"] = address
    return filters


async def create_car(
    collection: AsyncIOMotorCollection, car: CarCreate
) -> Dict[str, Any]:
    doc = car.model_dump()
    try:
        result = await collection.insert_one(doc)
    except DuplicateKeyError:
        raise
    doc["_id"] = result.inserted_id
    return doc


async def list_cars(
    collection: AsyncIOMotorCollection,
    *,
    number: Optional[str] = None,
    year: Optional[int] = None,
    make: Optional[str] = None,
    color: Optional[str] = None,
    condition: Optional[str] = None,
    owner_last_name: Optional[str] = None,
    address: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[Dict[str, Any]]:
    filters = _build_filters(
        number=number,
        year=year,
        make=make,
        color=color,
        condition=condition,
        owner_last_name=owner_last_name,
        address=address,
    )
    cursor = collection.find(filters).skip(max(0, skip)).limit(max(1, min(limit, 500)))
    return [doc async for doc in cursor]


async def get_car_by_id(
    collection: AsyncIOMotorCollection, car_id: str
) -> Optional[Dict[str, Any]]:
    try:
        oid = ObjectId(car_id)
    except Exception:
        return None
    return await collection.find_one({"_id": oid})


async def update_car(
    collection: AsyncIOMotorCollection, car_id: str, updates: CarUpdate
) -> Optional[Dict[str, Any]]:
    try:
        oid = ObjectId(car_id)
    except Exception:
        return None

    update_dict = {k: v for k, v in updates.model_dump(exclude_none=True).items()}
    if not update_dict:
        # No-op update; return current
        return await collection.find_one({"_id": oid})

    try:
        updated = await collection.find_one_and_update(
            {"_id": oid},
            {"$set": update_dict},
            return_document=ReturnDocument.AFTER,
        )
    except DuplicateKeyError:
        raise
    return updated


async def delete_car(collection: AsyncIOMotorCollection, car_id: str) -> bool:
    try:
        oid = ObjectId(car_id)
    except Exception:
        return False
    result = await collection.delete_one({"_id": oid})
    return result.deleted_count > 0
