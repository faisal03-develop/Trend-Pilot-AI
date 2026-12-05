from __future__ import annotations

import uuid
from datetime import UTC, datetime

from app.core.config import settings
from app.core.exceptions import ConflictError, NotFoundError
from app.core.logging import get_logger
from app.modules.raw_data.models import RawItem
from app.modules.trends.deduplication import (
    ClusterCandidate,
    best_cluster,
    derive_trend_keywords,
    extract_entities,
)
from app.modules.trends.lifecycle import LifecycleInput, determine_lifecycle
from app.modules.trends.models import Trend, TrendCategory, TrendMetric, TrendObservation, TrendSource
from app.modules.trends.repository import TrendRepository
from app.modules.trends.schemas import (
    ObservationRead,
    ScoreBreakdown,
    TrendCategoryCreate,
    TrendCategoryRead,
    TrendFilters,
    TrendRead,
    TrendSourceRead,
)
from app.modules.trends.scoring import TrendInputItem, score_trend
from app.shared.enums.status import TrendLifecycle
from app.shared.utils.normalization import content_hash, slugify
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)


def _aware(value: datetime | None) -> datetime:
    if value is None:
        return datetime.now(UTC)
    return value if value.tzinfo else value.replace(tzinfo=UTC)


class TrendService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = TrendRepository(db)

    async def list_items(
        self,
        workspace_id: uuid.UUID,
        filters: TrendFilters,
        user_id: uuid.UUID,
        *,
        page: int,
        page_size: int,
    ) -> tuple[list[TrendRead], int]:
        offset = (page - 1) * page_size
        trends, total = await self.repo.list_items(
            workspace_id, filters, user_id=user_id, offset=offset, limit=page_size
        )
        watchlisted = await self.repo.watchlist_ids(workspace_id, user_id)
        return [
            TrendRead.model_validate(trend).model_copy(update={"is_watchlisted": trend.id in watchlisted})
            for trend in trends
        ], total

    async def get(self, workspace_id: uuid.UUID, trend_id: uuid.UUID, user_id: uuid.UUID) -> TrendRead:
        trend = await self.repo.get(workspace_id, trend_id)
        if trend is None:
            raise NotFoundError("Trend not found", code="trend_not_found")
        watchlisted = await self.repo.is_watchlisted(workspace_id, trend_id, user_id)
        return TrendRead.model_validate(trend).model_copy(update={"is_watchlisted": watchlisted})

    async def sources(self, workspace_id: uuid.UUID, trend_id: uuid.UUID) -> list[TrendSourceRead]:
        trend = await self.repo.get(workspace_id, trend_id)
        if trend is None:
            raise NotFoundError("Trend not found", code="trend_not_found")
        rows = await self.repo.sources_for_trend(trend_id)
        return [
            TrendSourceRead(
                id=link.id,
                raw_item_id=item.id,
                relevance_score=link.relevance_score,
                is_primary=link.is_primary,
                added_at=link.added_at,
                title=item.title,
                url=item.url,
                author=item.author,
                published_at=item.published_at,
                source_name=source.name,
                source_type=source.source_type,
                engagement=item.engagement,
            )
            for link, item, source in rows
        ]

    async def history(self, workspace_id: uuid.UUID, trend_id: uuid.UUID, limit: int) -> list[ObservationRead]:
        if await self.repo.get(workspace_id, trend_id) is None:
            raise NotFoundError("Trend not found", code="trend_not_found")
        observations = await self.repo.observations(trend_id, limit)
        return [ObservationRead.model_validate(item) for item in observations]

    async def breakdown(self, workspace_id: uuid.UUID, trend_id: uuid.UUID) -> ScoreBreakdown:
        trend = await self.repo.get(workspace_id, trend_id)
        if trend is None:
            raise NotFoundError("Trend not found", code="trend_not_found")
        return ScoreBreakdown.model_validate(trend.score_breakdown or {})

    async def consolidate(self, workspace_id: uuid.UUID, limit: int = 1000) -> dict[str, int]:
        items = await self.repo.unassigned_items(workspace_id, limit)
        candidates_db = await self.repo.active_candidates(workspace_id)
        categories = await self.repo.categories(workspace_id)
        candidate_map: dict[str, Trend] = {str(trend.id): trend for trend in candidates_db}
        candidates = [
            ClusterCandidate(id=str(trend.id), title=trend.title, keywords=trend.keywords or [])
            for trend in candidates_db
        ]
        created = updated = 0
        touched: dict[str, Trend] = {}
        for item in items:
            entities = extract_entities(item.title, item.content)
            best, similarity = best_cluster(
                title=item.title,
                content=item.content,
                candidates=candidates,
                threshold=settings.trend_cluster_similarity_threshold,
            )
            if best is not None:
                trend = candidate_map[best.id]
                updated += 1
            else:
                trend = await self._create_trend(workspace_id, item, entities, categories)
                candidate_map[str(trend.id)] = trend
                candidates.append(ClusterCandidate(id=str(trend.id), title=trend.title, keywords=trend.keywords or []))
                created += 1
                similarity = 1.0
            item.trend_id = trend.id
            existing_link = (
                await self.db.execute(
                    select(TrendSource).where(TrendSource.trend_id == trend.id, TrendSource.raw_item_id == item.id)
                )
            ).scalar_one_or_none()
            if existing_link is None:
                self.db.add(
                    TrendSource(
                        workspace_id=workspace_id,
                        trend_id=trend.id,
                        raw_item_id=item.id,
                        relevance_score=round(similarity * 100, 2),
                        is_primary=False,
                        added_at=datetime.now(UTC),
                    )
                )
            trend.last_seen_at = max(_aware(trend.last_seen_at), _aware(item.published_at))
            trend.keywords = list(
                dict.fromkeys([*(trend.keywords or []), *derive_trend_keywords(item.title, item.content, entities)])
            )[:20]
            touched[str(trend.id)] = trend
        await self.db.flush()
        stats = {"trends_created": created, "trends_updated": updated, "items_processed": len(items)}
        for trend in touched.values():
            await self.analyze_trend(trend, commit=False)
        await self.db.commit()
        return stats

    async def _create_trend(
        self,
        workspace_id: uuid.UUID,
        item: RawItem,
        entities: list[str],
        categories: list[TrendCategory],
    ) -> Trend:
        category = self._match_category(item.title, item.content, categories)
        title = item.title.strip()[:500]
        slug = f"{slugify(title)[:200]}-{content_hash(str(item.id))[:6]}"
        trend = Trend(
            workspace_id=workspace_id,
            category_id=category.id if category else None,
            title=title,
            slug=slug,
            summary=(item.summary or item.content or "")[:1000] or None,
            keywords=derive_trend_keywords(item.title, item.content, entities),
            lifecycle=str(TrendLifecycle.EMERGING),
            score=0.0,
            first_seen_at=_aware(item.published_at),
            last_seen_at=_aware(item.published_at),
            is_active=True,
            meta={"entities": entities},
        )
        self.db.add(trend)
        await self.db.flush()
        return trend

    @staticmethod
    def _match_category(title: str, content: str | None, categories: list[TrendCategory]) -> TrendCategory | None:
        text = f"{title} {content or ''}".lower()
        best: TrendCategory | None = None
        best_hits = 0
        for category in categories:
            hits = sum(1 for keyword in category.keywords or [] if keyword.lower() in text)
            if category.name.lower() in text:
                hits += 2
            if hits > best_hits:
                best = category
                best_hits = hits
        return best

    async def analyze_trend(self, trend: Trend, *, commit: bool = True) -> Trend:
        rows = await self.repo.items_for_trend(trend.workspace_id, trend.id)
        if not rows:
            return trend
        now = datetime.now(UTC)
        input_items = [
            TrendInputItem(
                title=item.title,
                content=item.content,
                source_type=source.source_type,
                published_at=_aware(item.published_at),
                engagement=item.engagement or {},
                is_duplicate=item.is_duplicate,
            )
            for item, source in rows
        ]
        first_seen = min(_aware(item.published_at) for item, _ in rows)
        result = score_trend(items=input_items, keywords=trend.keywords or [], first_seen_at=first_seen, now=now)
        momentum_meta = result.breakdown.get("component_meta", {}).get("momentum", {})
        recent_count = int(momentum_meta.get("recent_count") or 0)
        prior_count = int(momentum_meta.get("prior_count") or 0)
        observation_count = await self.repo.next_observation_count(trend.id)
        lifecycle = determine_lifecycle(
            LifecycleInput(
                momentum=result.momentum if result.momentum else None,
                score=result.score,
                observation_count=observation_count,
                first_seen_at=first_seen,
                recent_count=recent_count,
                prior_count=prior_count,
                now=now,
            )
        )
        trend.score = result.score
        trend.momentum = result.momentum
        trend.relevance = result.relevance
        trend.engagement = result.engagement
        trend.credibility = result.credibility
        trend.novelty = result.novelty
        trend.score_breakdown = result.breakdown
        trend.lifecycle = str(lifecycle)
        trend.first_seen_at = first_seen
        trend.last_seen_at = max(_aware(item.published_at) for item, _ in rows)
        trend.observation_count = observation_count
        trend.source_count = len({source.id for _, source in rows})
        engagement_total = sum(
            float(value)
            for item, _ in rows
            for value in (item.engagement or {}).values()
            if isinstance(value, (int, float))
        )
        self.db.add(
            TrendObservation(
                workspace_id=trend.workspace_id,
                trend_id=trend.id,
                observed_at=now,
                mention_count=recent_count or len(rows),
                engagement_total=engagement_total,
                source_count=trend.source_count,
                score=trend.score,
                lifecycle=str(lifecycle),
                meta={"missing_metrics": result.breakdown.get("missing_metrics", [])},
            )
        )
        self.db.add(
            TrendMetric(
                workspace_id=trend.workspace_id,
                trend_id=trend.id,
                metric_name="trend_score",
                value=trend.score,
                recorded_at=now,
                meta={"components": result.breakdown.get("components", {})},
            )
        )
        if commit:
            await self.db.commit()
            await self.db.refresh(trend)
        return trend

    async def analyze(self, workspace_id: uuid.UUID, trend_id: uuid.UUID) -> Trend:
        trend = await self.repo.get(workspace_id, trend_id)
        if trend is None:
            raise NotFoundError("Trend not found", code="trend_not_found")
        return await self.analyze_trend(trend)

    async def add_watchlist(self, workspace_id: uuid.UUID, trend_id: uuid.UUID, user_id: uuid.UUID, notes: str | None):
        if await self.repo.get(workspace_id, trend_id) is None:
            raise NotFoundError("Trend not found", code="trend_not_found")
        existing = await self.repo.get_watchlist_entry(workspace_id, trend_id, user_id)
        if existing is not None:
            return existing
        from app.modules.trends.models import TrendWatchlist

        entry = TrendWatchlist(workspace_id=workspace_id, trend_id=trend_id, user_id=user_id, notes=notes)
        self.db.add(entry)
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    async def remove_watchlist(self, workspace_id: uuid.UUID, trend_id: uuid.UUID, user_id: uuid.UUID) -> None:
        entry = await self.repo.get_watchlist_entry(workspace_id, trend_id, user_id)
        if entry is None:
            raise NotFoundError("Trend is not on the watchlist", code="watchlist_entry_not_found")
        await self.db.delete(entry)
        await self.db.commit()

    async def list_watchlist(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> list[TrendRead]:
        rows = await self.repo.list_watchlist(workspace_id, user_id)
        return [TrendRead.model_validate(trend).model_copy(update={"is_watchlisted": True}) for _, trend in rows]

    async def list_categories(self, workspace_id: uuid.UUID) -> list[TrendCategoryRead]:
        return [TrendCategoryRead.model_validate(item) for item in await self.repo.categories(workspace_id)]

    async def create_category(self, workspace_id: uuid.UUID, payload: TrendCategoryCreate) -> TrendCategory:
        slug = slugify(payload.name)
        if await self.repo.category_by_slug(workspace_id, slug):
            raise ConflictError("A category with this name already exists", code="category_exists")
        category = TrendCategory(
            workspace_id=workspace_id,
            name=payload.name,
            slug=slug,
            description=payload.description,
            keywords=payload.keywords or [token for token in payload.name.lower().split()],
            is_system=False,
        )
        self.db.add(category)
        await self.db.commit()
        await self.db.refresh(category)
        return category
