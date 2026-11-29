from typing import Any, Literal, TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

ModelT = TypeVar("ModelT")


def escape_like(value: str) -> str:
    """Escape SQL LIKE wildcard characters so user input is matched literally."""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def contains_ilike(column: Any, value: str) -> Any:
    """Build a case-insensitive substring match expression with escaped wildcards."""
    return column.ilike(f"%{escape_like(value)}%", escape="\\")


async def paginate_query(
    session: AsyncSession,
    stmnt: Select[tuple[ModelT]],
    model_cls: type[ModelT],
    sort_by: str,
    sort_order: Literal["asc", "desc"],
    limit: int,
    offset: int,
) -> tuple[list[ModelT], int]:
    """Execute a filtered SQLAlchemy select with total count, sorting, and pagination."""
    count_stmnt = select(func.count()).select_from(stmnt.subquery())
    total = (await session.execute(count_stmnt)).scalar_one()

    sort_column = getattr(model_cls, sort_by)
    order_expr = sort_column.asc() if sort_order == "asc" else sort_column.desc()

    items_stmnt = stmnt.order_by(order_expr).limit(limit).offset(offset)
    items = list((await session.execute(items_stmnt)).scalars().all())
    return items, total
