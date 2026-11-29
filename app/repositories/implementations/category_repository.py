from typing import Optional
from uuid import UUID

from sqlalchemy import or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.repositories.implementations.query_utils import contains_ilike, paginate_query
from app.schemas.category import CategoryFilterParams


class CategoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_category_by_id(self, category_id: UUID) -> Optional[Category]:
        return await self.session.get(Category, category_id)

    async def list_categories(
        self, filters: CategoryFilterParams
    ) -> tuple[list[Category], int]:
        stmnt = select(Category)

        if filters.search:
            stmnt = stmnt.where(
                or_(
                    contains_ilike(Category.name, filters.search),
                    contains_ilike(Category.description, filters.search),
                )
            )
        if filters.name:
            stmnt = stmnt.where(contains_ilike(Category.name, filters.name))
        if filters.has_description is True:
            stmnt = stmnt.where(Category.description.is_not(None))
        elif filters.has_description is False:
            stmnt = stmnt.where(Category.description.is_(None))

        return await paginate_query(
            session=self.session,
            stmnt=stmnt,
            model_cls=Category,
            sort_by=filters.sort_by,
            sort_order=filters.sort_order,
            limit=filters.limit,
            offset=filters.offset,
        )

    async def insert_category(self, category_data: dict) -> Category:
        category = Category(**category_data)
        self.session.add(category)
        await self.session.flush()
        await self.session.refresh(category)
        return category

    async def update_category(
        self, category_id: UUID, category_data: dict
    ) -> Optional[Category]:
        stmnt = (
            update(Category)
            .where(Category.id == category_id)
            .values(**category_data)
            .returning(Category)
        )
        result = await self.session.execute(stmnt)
        return result.scalar_one_or_none()
