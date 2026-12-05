from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Query

from app.shared.schemas.pagination import PaginationParams


async def pagination_params(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginationParams:
    return PaginationParams(page=page, page_size=page_size)


PaginationDep = Annotated[PaginationParams, Depends(pagination_params)]
