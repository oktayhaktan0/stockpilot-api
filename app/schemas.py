import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    sku: str = Field(min_length=3, max_length=64, pattern=r"^[A-Z0-9-]+$")
    name: str = Field(min_length=2, max_length=160)
    available_quantity: int = Field(ge=0, le=1_000_000)


class ProductRead(ProductCreate):
    id: uuid.UUID
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ReservationCreate(BaseModel):
    product_id: uuid.UUID
    quantity: int = Field(gt=0, le=10_000)


class ReservationRead(BaseModel):
    id: uuid.UUID
    product_id: uuid.UUID
    quantity: int
    status: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class HealthRead(BaseModel):
    status: str
    service: str
    version: str
