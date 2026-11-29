from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.common import BaseFilterParams


class ProductCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    category_id: UUID
    name: str = Field(..., min_length=5, max_length=100)
    description: Optional[str] = Field(
        default="No description provided.", min_length=10, max_length=300
    )
    selling_price: Decimal = Field(..., decimal_places=2, max_digits=13, ge=0)
    net_weight_kilogram: Decimal = Field(..., decimal_places=2, max_digits=5, ge=0)


class ProductUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    category_id: Optional[UUID] = None
    name: Optional[str] = Field(default=None, min_length=5, max_length=100)
    description: Optional[str] = Field(default=None, min_length=10, max_length=300)
    selling_price: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=13, ge=0
    )
    net_weight_kilogram: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=5, ge=0
    )
    is_active: Optional[bool] = None


class ProductFilterParams(BaseFilterParams):
    """Query filter parameters for listing products."""

    search: Optional[str] = Field(default=None, min_length=1, max_length=100)
    category_id: Optional[UUID] = None
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    sku: Optional[str] = Field(default=None, min_length=1, max_length=50)
    min_price: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=13, ge=0
    )
    max_price: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=13, ge=0
    )
    min_weight: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=5, ge=0
    )
    max_weight: Optional[Decimal] = Field(
        default=None, decimal_places=2, max_digits=5, ge=0
    )
    is_active: Optional[bool] = None
    sort_by: Literal[
        "name",
        "sku",
        "selling_price",
        "net_weight_kilogram",
        "created_at",
        "updated_at",
    ] = "created_at"

    @model_validator(mode="after")
    def validate_ranges(self) -> "ProductFilterParams":
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price must be less than or equal to max_price.")
        if (
            self.min_weight is not None
            and self.max_weight is not None
            and self.min_weight > self.max_weight
        ):
            raise ValueError("min_weight must be less than or equal to max_weight.")
        return self


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_id: UUID
    name: str
    sku: str
    description: Optional[str] = None
    selling_price: Decimal
    net_weight_kilogram: Decimal
    is_active: bool
    created_at: datetime
    updated_at: datetime
