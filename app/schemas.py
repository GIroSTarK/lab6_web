from datetime import datetime
from typing import Optional

from bson import ObjectId
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic_core import core_schema


class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(cls, _source_type, _handler):
        return core_schema.no_info_after_validator_function(
            cls.validate,
            core_schema.union_schema(
                [
                    core_schema.is_instance_schema(ObjectId),
                    core_schema.str_schema(),
                ]
            ),
        )

    @classmethod
    def validate(cls, value):
        if isinstance(value, ObjectId):
            return value
        try:
            return ObjectId(str(value))
        except Exception as exc:
            raise ValueError("Invalid ObjectId") from exc


def current_year() -> int:
    return datetime.utcnow().year


class CarBase(BaseModel):
    number: str = Field(min_length=1, max_length=32)
    year: int = Field(ge=1886, le=current_year() + 1)
    make: str = Field(min_length=1, max_length=64)
    color: str = Field(min_length=1, max_length=32)
    condition: str = Field(min_length=1, max_length=32)
    owner_last_name: str = Field(min_length=1, max_length=64)
    address: str = Field(min_length=1, max_length=128)

    @field_validator("number")
    @classmethod
    def validate_number(cls, v: str) -> str:
        value = v.strip().upper()
        if not value:
            raise ValueError("number cannot be empty")
        if len(value) > 32:
            raise ValueError("number is too long")
        return value

    @field_validator("year")
    @classmethod
    def validate_year(cls, v: int) -> int:
        if v < 1886 or v > current_year() + 1:
            raise ValueError("year out of acceptable range")
        return v


class CarCreate(CarBase):
    pass


class CarUpdate(BaseModel):
    number: Optional[str] = Field(default=None, min_length=1, max_length=32)
    year: Optional[int] = Field(default=None, ge=1886, le=current_year() + 1)
    make: Optional[str] = Field(default=None, min_length=1, max_length=64)
    color: Optional[str] = Field(default=None, min_length=1, max_length=32)
    condition: Optional[str] = Field(default=None, min_length=1, max_length=32)
    owner_last_name: Optional[str] = Field(default=None, min_length=1, max_length=64)
    address: Optional[str] = Field(default=None, min_length=1, max_length=128)

    model_config = ConfigDict(extra="ignore")


class CarInDB(CarBase):
    id: PyObjectId = Field(alias="_id")

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
    )


CarOut = CarInDB
