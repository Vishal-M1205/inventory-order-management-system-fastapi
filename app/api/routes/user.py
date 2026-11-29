from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Security, status

from app.api.dependecies.dependencies import get_current_user, get_user_service
from app.models.users import User
from app.schemas.common import PaginatedResponse
from app.schemas.user import UserFilterParams, UserResponse
from app.services.user_service import UserService

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
async def get_current_user_details(
    current_user: Annotated[
        User, Security(get_current_user, scopes=["user:read:self"])
    ],
):
    return current_user


@router.get(
    "/",
    response_model=PaginatedResponse[UserResponse],
    status_code=status.HTTP_200_OK,
)
async def list_users(
    filters: Annotated[UserFilterParams, Query()],
    service: Annotated[UserService, Depends(get_user_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["user:read:any"])
    ],
):
    return await service.list_users(filters)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
async def get_user_by_id(
    user_id: UUID,
    service: Annotated[UserService, Depends(get_user_service)],
    current_user: Annotated[
        User, Security(get_current_user, scopes=["user:read:any"])
    ],
):
    return await service.get_user_by_id(user_id)
