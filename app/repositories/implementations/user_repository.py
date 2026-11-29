from typing import Optional
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.roles import Role
from app.models.users import User
from app.repositories.implementations.query_utils import contains_ilike, paginate_query
from app.schemas.user import UserFilterParams


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_by_id(self, user_id: UUID) -> Optional[User]:
        stmnt = select(User).where(User.id == user_id)
        result = await self.session.execute(stmnt)
        return result.scalar_one_or_none()

    async def get_user_by_email(
        self, user_email: str, active_only: bool = False
    ) -> Optional[User]:
        stmnt = select(User).where(User.email == user_email)
        if active_only:
            stmnt = stmnt.where(User.is_active.is_(True))
        result = await self.session.execute(stmnt)
        return result.scalar_one_or_none()

    async def list_users(self, filters: UserFilterParams) -> tuple[list[User], int]:
        stmnt = select(User)

        if filters.search:
            stmnt = stmnt.where(
                or_(
                    contains_ilike(User.full_name, filters.search),
                    contains_ilike(User.email, filters.search),
                )
            )
        if filters.full_name:
            stmnt = stmnt.where(contains_ilike(User.full_name, filters.full_name))
        if filters.email:
            stmnt = stmnt.where(contains_ilike(User.email, filters.email))
        if filters.role is not None:
            stmnt = stmnt.join(User.role).where(Role.role == filters.role)
        if filters.role_id is not None:
            stmnt = stmnt.where(User.role_id == filters.role_id)
        if filters.is_active is not None:
            stmnt = stmnt.where(User.is_active.is_(filters.is_active))
        if filters.created_from is not None:
            stmnt = stmnt.where(User.created_at >= filters.created_from)
        if filters.created_to is not None:
            stmnt = stmnt.where(User.created_at <= filters.created_to)

        return await paginate_query(
            session=self.session,
            stmnt=stmnt,
            model_cls=User,
            sort_by=filters.sort_by,
            sort_order=filters.sort_order,
            limit=filters.limit,
            offset=filters.offset,
        )

    async def insert_user(self, user_data: dict) -> User:
        user = User(**user_data)
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user
