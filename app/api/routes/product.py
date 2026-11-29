from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Security, status

from app.api.dependecies.dependencies import get_current_user, get_product_service
from app.models.users import User
from app.schemas.common import PaginatedResponse
from app.schemas.product import (
    ProductCreate,
    ProductFilterParams,
    ProductResponse,
    ProductUpdate,
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.get(
    "/",
    response_model=PaginatedResponse[ProductResponse],
    status_code=status.HTTP_200_OK,
)
async def list_products(
    filters: Annotated[ProductFilterParams, Query()],
    service: Annotated[ProductService, Depends(get_product_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["product:read"])
    ],
):
    return await service.list_products(filters, current_user)


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
)
async def get_product_by_id(
    product_id: UUID,
    service: Annotated[ProductService, Depends(get_product_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["product:read"])
    ],
):
    return await service.get_product_by_id(product_id, current_user)


@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_product(
    product_data: ProductCreate,
    service: Annotated[ProductService, Depends(get_product_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["product:create"])
    ],
):
    return await service.create_product(product_data)


@router.patch(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
)
async def update_product(
    product_id: UUID,
    product_data: ProductUpdate,
    service: Annotated[ProductService, Depends(get_product_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["product:update"])
    ],
):
    return await service.update_product(product_id, product_data)
