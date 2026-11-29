from typing import Optional
from uuid import UUID

from sqlalchemy import or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.repositories.implementations.query_utils import contains_ilike, paginate_query
from app.schemas.product import ProductFilterParams


class ProductRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_product_by_id(self, product_id: UUID) -> Optional[Product]:
        return await self.session.get(Product, product_id)

    async def list_products(
        self, filters: ProductFilterParams
    ) -> tuple[list[Product], int]:
        stmnt = select(Product)

        if filters.search:
            stmnt = stmnt.where(
                or_(
                    contains_ilike(Product.name, filters.search),
                    contains_ilike(Product.sku, filters.search),
                    contains_ilike(Product.description, filters.search),
                )
            )
        if filters.category_id is not None:
            stmnt = stmnt.where(Product.category_id == filters.category_id)
        if filters.name:
            stmnt = stmnt.where(contains_ilike(Product.name, filters.name))
        if filters.sku:
            stmnt = stmnt.where(contains_ilike(Product.sku, filters.sku))
        if filters.min_price is not None:
            stmnt = stmnt.where(Product.selling_price >= filters.min_price)
        if filters.max_price is not None:
            stmnt = stmnt.where(Product.selling_price <= filters.max_price)
        if filters.min_weight is not None:
            stmnt = stmnt.where(Product.net_weight_kilogram >= filters.min_weight)
        if filters.max_weight is not None:
            stmnt = stmnt.where(Product.net_weight_kilogram <= filters.max_weight)
        if filters.is_active is not None:
            stmnt = stmnt.where(Product.is_active.is_(filters.is_active))

        return await paginate_query(
            session=self.session,
            stmnt=stmnt,
            model_cls=Product,
            sort_by=filters.sort_by,
            sort_order=filters.sort_order,
            limit=filters.limit,
            offset=filters.offset,
        )

    async def insert_product(self, product_data: dict) -> Product:
        product = Product(**product_data)

        self.session.add(product)
        await self.session.flush()
        await self.session.refresh(product)

        return product

    async def update_product(
        self, product_id: UUID, product_data: dict
    ) -> Product | None:
        stmnt = (
            update(Product)
            .values(**product_data)
            .where(Product.id == product_id)
            .returning(Product)
        )

        row = await self.session.execute(stmnt)

        return row.scalar_one_or_none()
