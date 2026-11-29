import re
import secrets
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.custom_exception import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.models.product import Product
from app.models.roles import RoleEnum
from app.models.users import User
from app.repositories.implementations.category_repository import CategoryRepository
from app.repositories.implementations.product_repository import ProductRepository
from app.schemas.common import PaginatedResponse
from app.schemas.product import (
    ProductCreate,
    ProductFilterParams,
    ProductResponse,
    ProductUpdate,
)


def _generate_sku(category_name: str, product_name: str) -> str:
    cat_clean = re.sub(r"[^A-Za-z0-9]", "", category_name).upper()
    prod_clean = re.sub(r"[^A-Za-z0-9]", "", product_name).upper()

    cat_prefix = (cat_clean[:3] or "CAT").ljust(3, "X")
    prod_prefix = (prod_clean[:4] or "PROD").ljust(4, "X")
    rand_suffix = secrets.token_hex(3).upper()

    return f"{cat_prefix}-{prod_prefix}-{rand_suffix}"


class ProductService:
    def __init__(
        self,
        session: AsyncSession,
        product_repository: ProductRepository,
        category_repository: CategoryRepository,
    ):
        self.session = session
        self.product_repository = product_repository
        self.category_repository = category_repository

    async def create_product(self, product_data: ProductCreate) -> Product:
        async with self.session.begin():
            existing_category = await self.category_repository.get_category_by_id(
                product_data.category_id
            )
            if not existing_category:
                raise NotFoundException(detail="Category not found.")

            payload = product_data.model_dump()
            payload["sku"] = _generate_sku(existing_category.name, product_data.name)
            payload["is_active"] = True

            try:
                return await self.product_repository.insert_product(payload)
            except IntegrityError:
                raise ConflictException(detail="Product with this SKU already exists.")

    async def update_product(
        self, product_id: UUID, product_data: ProductUpdate
    ) -> Product:
        async with self.session.begin():
            payload = product_data.model_dump(exclude_unset=True)

            if not payload:
                raise BadRequestException(detail="No fields provided to update.")

            non_nullable_fields = (
                "category_id",
                "name",
                "selling_price",
                "net_weight_kilogram",
                "is_active",
            )
            for field in non_nullable_fields:
                if field in payload and payload[field] is None:
                    raise BadRequestException(detail=f"{field} cannot be null.")

            if "category_id" in payload:
                category = await self.category_repository.get_category_by_id(
                    payload["category_id"]
                )
                if not category:
                    raise NotFoundException(detail="Category not found.")

            try:
                product = await self.product_repository.update_product(
                    product_id, payload
                )
            except IntegrityError:
                raise ConflictException(
                    detail="Product update violates data integrity constraints."
                )

            if not product:
                raise NotFoundException(detail="Product not found.")

            return product

    async def get_product_by_id(
        self, product_id: UUID, current_user: User
    ) -> Product:
        async with self.session.begin():
            product = await self.product_repository.get_product_by_id(product_id)
            is_customer = (
                current_user.role is not None
                and current_user.role.role == RoleEnum.CUSTOMER
            )
            if not product or (is_customer and not product.is_active):
                raise NotFoundException(detail="Product not found.")
            return product

    async def list_products(
        self, filters: ProductFilterParams, current_user: User
    ) -> PaginatedResponse[ProductResponse]:
        is_customer = (
            current_user.role is not None
            and current_user.role.role == RoleEnum.CUSTOMER
        )
        effective_filters = (
            filters.model_copy(update={"is_active": True})
            if is_customer
            else filters
        )

        async with self.session.begin():
            products, total = await self.product_repository.list_products(
                effective_filters
            )
            return PaginatedResponse[ProductResponse].model_validate(
                {
                    "items": products,
                    "total": total,
                    "limit": effective_filters.limit,
                    "offset": effective_filters.offset,
                }
            )
