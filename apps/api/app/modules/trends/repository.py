from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from app.modules.raw_data.models import RawItem
from app.modules.sources.models import Source
from app.modules.trends.models import (
    Trend,
    TrendCategory,
    TrendObservation,
    TrendSource,
    TrendWatchlist,
)
from app.modules.trends.schemas import TrendFilters
from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession


class TrendRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _base_query(self, workspace_id: uuid.UUID) -> Select:
        return select(Trend).where(Trend.workspace_id == workspace_id)

    async def list_items(
        self,
        workspace_id: uuid.UUID,
        filters: TrendFilters,
        *,
        user_id: uuid.UUID | None,
        offset: int,
        limit: int,
    ) -> tuple[list[Trend], int]:
        query = self._base_query(workspace_id)
        if filters.lifecycle:
            query = query.where(Trend.lifecycle == str(filters.lifecycle))
        if filters.category_id:
            query = query.where(Trend.category_id == filters.category_id)
        if filters.min_score is not None:
            query = query.where(Trend.score >= filters.min_score)
        if filters.max_score is not None:
            query = query.where(Trend.score <= filters.max_score)
        if filters.date_from:
            query = query.where(Trend.last_seen_at >= filters.date_from)
        if filters.date_to:
            query = query.where(Trend.last_seen_at <= filters.date_to)
        if filters.search:
            pattern = f"%{filters.search}%"
            query = query.where(or_(Trend.title.ilike(pattern), Trend.summary.ilike(pattern)))
        if filters.watchlisted is not None and user_id is not None:
            watchlist_exists = select(TrendWatchlist.id).where(
                TrendWatchlist.trend_id == Trend.id, TrendWatchlist.user_id == user_id
            )
            query = query.where(watchlist_exists.exists() if filters.watchlisted else ~watchlist_exists.exists())
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        sort_columns = {
            "score": Trend.score,
            "momentum": Trend.momentum,
            "last_seen_at": Trend.last_seen_at,
            "first_seen_at": Trend.first_seen_at,
            "title": Trend.title,
            "created_at": Trend.created_at,
        }
        sort_column = sort_columns.get(filters.sort_by, Trend.score)
        query = query.order_by(sort_column.desc() if filters.sort_by != "title" else sort_column.asc())
        query = query.offset(offset).limit(limit)
        return list((await self.db.execute(query)).scalars().all()), total

    async def get(self, workspace_id: uuid.UUID, trend_id: uuid.UUID) -> Trend | None:
        return (
            await self.db.execute(select(Trend).where(Trend.id == trend_id, Trend.workspace_id == workspace_id))
        ).scalar_one_or_none()

    async def find_by_title(self, workspace_id: uuid.UUID, title: str) -> Trend | None:
        return (
            await self.db.execute(select(Trend).where(Trend.workspace_id == workspace_id, Trend.title == title))
        ).scalar_one_or_none()

    async def active_candidates(self, workspace_id: uuid.UUID, days: int = 30) -> list[Trend]:
        cutoff = datetime.now(UTC) - timedelta(days=days)
        return list(
            (
                await self.db.execute(
                    select(Trend)
                    .where(
                        Trend.workspace_id == workspace_id,
                        Trend.is_active.is_(True),
                        Trend.last_seen_at >= cutoff,
                    )
                    .order_by(Trend.last_seen_at.desc())
                    .limit(500)
                )
            )
            .scalars()
            .all()
        )

    async def unassigned_items(self, workspace_id: uuid.UUID, limit: int = 1000) -> list[RawItem]:
        cutoff = datetime.now(UTC) - timedelta(days=30)
        return list(
            (
                await self.db.execute(
                    select(RawItem)
                    .where(
                        RawItem.workspace_id == workspace_id,
                        RawItem.trend_id.is_(None),
                        RawItem.is_duplicate.is_(False),
                        RawItem.published_at >= cutoff,
                    )
                    .order_by(RawItem.published_at.asc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )

    async def items_for_trend(self, workspace_id: uuid.UUID, trend_id: uuid.UUID) -> list[tuple[RawItem, Source]]:
        rows = await self.db.execute(
            select(RawItem, Source)
            .join(Source, Source.id == RawItem.source_id)
            .where(RawItem.workspace_id == workspace_id, RawItem.trend_id == trend_id)
            .order_by(RawItem.published_at.desc())
        )
        return [(row[0], row[1]) for row in rows.all()]

    async def sources_for_trend(self, trend_id: uuid.UUID) -> list[tuple[TrendSource, RawItem, Source]]:
        rows = await self.db.execute(
            select(TrendSource, RawItem, Source)
            .join(RawItem, RawItem.id == TrendSource.raw_item_id)
            .join(Source, Source.id == RawItem.source_id)
            .where(TrendSource.trend_id == trend_id)
            .order_by(RawItem.published_at.desc())
        )
        return [(row[0], row[1], row[2]) for row in rows.all()]

    async def observations(self, trend_id: uuid.UUID, limit: int = 200) -> list[TrendObservation]:
        return list(
            (
                await self.db.execute(
                    select(TrendObservation)
                    .where(TrendObservation.trend_id == trend_id)
                    .order_by(TrendObservation.observed_at.desc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )

    async def count_observation(self, trend_id: uuid.UUID) -> int:
        return int(
            (
                await self.db.execute(
                    select(func.count(TrendObservation.id)).where(TrendObservation.trend_id == trend_id)
                )
            ).scalar_one()
        )

    async def is_watchlisted(self, workspace_id: uuid.UUID, trend_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        return (
            await self.db.execute(
                select(TrendWatchlist.id).where(
                    TrendWatchlist.workspace_id == workspace_id,
                    TrendWatchlist.trend_id == trend_id,
                    TrendWatchlist.user_id == user_id,
                )
            )
        ).scalar_one_or_none() is not None

    async def watchlist_ids(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> set[uuid.UUID]:
        rows = await self.db.execute(
            select(TrendWatchlist.trend_id).where(
                TrendWatchlist.workspace_id == workspace_id, TrendWatchlist.user_id == user_id
            )
        )
        return {row[0] for row in rows.all()}

    async def get_watchlist_entry(
        self, workspace_id: uuid.UUID, trend_id: uuid.UUID, user_id: uuid.UUID
    ) -> TrendWatchlist | None:
        return (
            await self.db.execute(
                select(TrendWatchlist).where(
                    TrendWatchlist.workspace_id == workspace_id,
                    TrendWatchlist.trend_id == trend_id,
                    TrendWatchlist.user_id == user_id,
                )
            )
        ).scalar_one_or_none()

    async def list_watchlist(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> list[tuple[TrendWatchlist, Trend]]:
        rows = await self.db.execute(
            select(TrendWatchlist, Trend)
            .join(Trend, Trend.id == TrendWatchlist.trend_id)
            .where(TrendWatchlist.workspace_id == workspace_id, TrendWatchlist.user_id == user_id)
            .order_by(TrendWatchlist.created_at.desc())
        )
        return [(row[0], row[1]) for row in rows.all()]

    async def categories(self, workspace_id: uuid.UUID) -> list[TrendCategory]:
        return list(
            (
                await self.db.execute(
                    select(TrendCategory)
                    .where(
                        or_(TrendCategory.workspace_id == workspace_id, TrendCategory.workspace_id.is_(None)),
                        TrendCategory.is_active.is_(True),
                    )
                    .order_by(TrendCategory.is_system.desc(), TrendCategory.name.asc())
                )
            )
            .scalars()
            .all()
        )

    async def get_category(self, workspace_id: uuid.UUID, category_id: uuid.UUID) -> TrendCategory | None:
        return (
            await self.db.execute(
                select(TrendCategory).where(
                    TrendCategory.id == category_id,
                    or_(TrendCategory.workspace_id == workspace_id, TrendCategory.workspace_id.is_(None)),
                )
            )
        ).scalar_one_or_none()

    async def category_by_slug(self, workspace_id: uuid.UUID, slug: str) -> TrendCategory | None:
        return (
            await self.db.execute(
                select(TrendCategory).where(
                    TrendCategory.slug == slug,
                    or_(TrendCategory.workspace_id == workspace_id, TrendCategory.workspace_id.is_(None)),
                )
            )
        ).scalar_one_or_none()

    async def next_observation_count(self, trend_id: uuid.UUID) -> int:
        return await self.count_observation(trend_id) + 1
