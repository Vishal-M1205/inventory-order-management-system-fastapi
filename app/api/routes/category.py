from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Security, status

from app.api.dependecies.dependencies import get_category_service, get_current_user
from app.models.users import User
from app.schemas.category import (
    CategoryCreate,
    CategoryFilterParams,
    CategoryResponse,
    CategoryUpdate,
)
from app.schemas.common import PaginatedResponse
from app.services.category_service import CategoryService

router = APIRouter(prefix="/api/categories", tags=["Categories"])


@router.get(
    "/",
    response_model=PaginatedResponse[CategoryResponse],
    status_code=status.HTTP_200_OK,
)
async def list_categories(
    filters: Annotated[CategoryFilterParams, Query()],
    service: Annotated[CategoryService, Depends(get_category_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["category:read"])
    ],
):
    return await service.list_categories(filters)


@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    status_code=status.HTTP_200_OK,
)
async def get_category_by_id(
    category_id: UUID,
    service: Annotated[CategoryService, Depends(get_category_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["category:read"])
    ],
):
    return await service.get_category_by_id(category_id)


@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_category(
    category_data: CategoryCreate,
    service: Annotated[CategoryService, Depends(get_category_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["category:create"])
    ],
):
    return await service.create_category(category_data)


@router.patch(
    "/{category_id}", response_model=CategoryResponse, status_code=status.HTTP_200_OK
)
async def update_category(
    category_id: UUID,
    category_data: CategoryUpdate,
    service: Annotated[CategoryService, Depends(get_category_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["category:update"])
    ],
):
    return await service.update_category(category_id, category_data)
