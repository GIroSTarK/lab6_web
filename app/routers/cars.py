from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo.errors import DuplicateKeyError

from ..db import get_cars_collection
from ..repositories.cars_repository import (
    create_car,
    delete_car,
    get_car_by_id,
    list_cars,
    update_car,
)
from ..schemas import CarCreate, CarOut, CarUpdate


router = APIRouter(prefix="/cars", tags=["cars"])


@router.post("", response_model=CarOut, status_code=status.HTTP_201_CREATED)
async def create_car_endpoint(
    payload: CarCreate,
    collection: AsyncIOMotorCollection = Depends(get_cars_collection),
):
    try:
        doc = await create_car(collection, payload)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409, detail="Car with this number already exists"
        )
    return doc


@router.get("", response_model=List[CarOut])
async def list_cars_endpoint(
    collection: AsyncIOMotorCollection = Depends(get_cars_collection),
    number: Optional[str] = Query(default=None),
    year: Optional[int] = Query(default=None, ge=1886),
    make: Optional[str] = Query(default=None),
    color: Optional[str] = Query(default=None),
    condition: Optional[str] = Query(default=None),
    owner_last_name: Optional[str] = Query(default=None),
    address: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
):
    return await list_cars(
        collection,
        number=number,
        year=year,
        make=make,
        color=color,
        condition=condition,
        owner_last_name=owner_last_name,
        address=address,
        skip=skip,
        limit=limit,
    )


@router.get("/{car_id}", response_model=CarOut)
async def get_car_endpoint(
    car_id: str, collection: AsyncIOMotorCollection = Depends(get_cars_collection)
):
    doc = await get_car_by_id(collection, car_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Car not found")
    return doc


@router.patch("/{car_id}", response_model=CarOut)
async def update_car_endpoint(
    car_id: str,
    payload: CarUpdate,
    collection: AsyncIOMotorCollection = Depends(get_cars_collection),
):
    try:
        doc = await update_car(collection, car_id, payload)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409, detail="Car with this number already exists"
        )
    if not doc:
        raise HTTPException(status_code=404, detail="Car not found")
    return doc


@router.delete("/{car_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_car_endpoint(
    car_id: str, collection: AsyncIOMotorCollection = Depends(get_cars_collection)
):
    ok = await delete_car(collection, car_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Car not found")
    return None
