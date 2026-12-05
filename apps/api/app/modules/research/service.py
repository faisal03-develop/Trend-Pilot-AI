from __future__ import annotations

import uuid
from datetime import UTC, datetime

from app.core.exceptions import BadRequestError, NotFoundError
from app.core.logging import get_logger
from app.integrations.ai.base import ResearchReportOutput
from app.modules.ai.prompts import PROMPT_VERSION, RESEARCH_SYSTEM, research_prompt
from app.modules.ai.service import AIService
from app.modules.research.models import ResearchFinding, ResearchJob, ResearchReport, ResearchSource
from app.modules.research.repository import ResearchRepository
from app.modules.research.schemas import ResearchCreate
from app.modules.research.source_verification import (
    citation_payload,
    normalize_finding_type,
    select_research_sources,
    validate_source_ids,
)
from app.modules.trends.repository import TrendRepository
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)


class ResearchService:
    def __init__(self, db: AsyncSession, ai_service: AIService | None = None) -> None:
        self.db = db
        self.repo = ResearchRepository(db)
        self.trend_repo = TrendRepository(db)
        self.ai_service = ai_service

    async def generate(
        self,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        payload: ResearchCreate,
    ) -> ResearchReport:
        trend = await self.trend_repo.get(workspace_id, payload.trend_id)
        if trend is None:
            raise NotFoundError("Trend not found", code="trend_not_found")
        rows = await self.trend_repo.items_for_trend(workspace_id, payload.trend_id)
        if not rows:
            raise BadRequestError("This trend has no source records to research", code="no_sources")
        job = ResearchJob(
            workspace_id=workspace_id,
            trend_id=trend.id,
            status="running",
            requested_by_id=user_id,
            started_at=datetime.now(UTC),
        )
        self.db.add(job)
        await self.db.flush()
        selected = select_research_sources(rows, limit=10)
        prompt_sources = [
            {
                "id": str(item.id),
                "title": item.title,
                "url": item.url,
                "author": item.author,
                "published_at": item.published_at.isoformat() if item.published_at else None,
                "excerpt": item.summary or item.content,
            }
            for item, source, _ in selected
        ]
        ai_service = self.ai_service or AIService(self.db)
        try:
            output = await ai_service.generate_structured(
                workspace_id=workspace_id,
                user_id=user_id,
                request_type="research_report",
                prompt=research_prompt(trend_title=trend.title, sources=prompt_sources, focus=payload.focus),
                schema=ResearchReportOutput,
                system_instruction=RESEARCH_SYSTEM,
                temperature=0.3,
                related_entity_type="trend",
                related_entity_id=trend.id,
                prompt_version=PROMPT_VERSION,
            )
        except Exception as exc:
            job.status = "failed"
            job.error_message = str(exc)[:2000]
            job.finished_at = datetime.now(UTC)
            await self.db.commit()
            raise
        version = await self.repo.next_version(workspace_id, trend.id)
        report = ResearchReport(
            workspace_id=workspace_id,
            trend_id=trend.id,
            job_id=job.id,
            title=output.title or f"Research: {trend.title}",
            executive_summary=output.executive_summary,
            key_developments=[{"statement": item, "source_ids": []} for item in output.key_developments],
            differing_viewpoints=[{"statement": item} for item in output.differing_viewpoints],
            entities=[{"name": item} for item in output.entities],
            content_angles=[{"angle": item} for item in output.content_angles],
            claims=[{"statement": item, "type": "unverified_claim"} for item in output.missing_information],
            status="completed",
            version=version,
            model=self.ai_service.provider.name if self.ai_service else None,
            prompt_version=PROMPT_VERSION,
            generated_at=datetime.now(UTC),
            requested_by_id=user_id,
            meta={"focus": payload.focus, "missing_information": output.missing_information},
        )
        self.db.add(report)
        await self.db.flush()
        valid_ids: set[str] = set()
        for item, source, credibility in selected:
            valid_ids.add(str(item.id))
            self.db.add(
                ResearchSource(
                    report_id=report.id,
                    raw_item_id=item.id,
                    source_url=item.url,
                    source_title=item.title,
                    source_author=item.author,
                    published_at=item.published_at,
                    credibility=credibility,
                    excerpt=citation_payload(item, source, credibility)["excerpt"],
                )
            )
        for finding in output.findings:
            self.db.add(
                ResearchFinding(
                    report_id=report.id,
                    finding_type=normalize_finding_type(finding.finding_type),
                    statement=finding.statement,
                    confidence=finding.confidence,
                    source_ids=validate_source_ids(finding.source_ids, valid_ids),
                )
            )
        job.status = "completed"
        job.finished_at = datetime.now(UTC)
        await self.db.commit()
        return await self.get(workspace_id, report.id)

    async def get(self, workspace_id: uuid.UUID, report_id: uuid.UUID) -> ResearchReport:
        report = await self.repo.get(workspace_id, report_id)
        if report is None:
            raise NotFoundError("Research report not found", code="research_not_found")
        report.sources = await self.repo.sources(report.id)  # type: ignore[attr-defined]
        report.findings = await self.repo.findings(report.id)  # type: ignore[attr-defined]
        return report

    async def list_items(self, workspace_id: uuid.UUID, trend_id: uuid.UUID | None, page: int, page_size: int):
        offset = (page - 1) * page_size
        return await self.repo.list_items(workspace_id, trend_id, offset, page_size)

    async def latest(self, workspace_id: uuid.UUID, trend_id: uuid.UUID) -> ResearchReport | None:
        return await self.repo.latest_for_trend(workspace_id, trend_id)

    async def regenerate(self, workspace_id: uuid.UUID, user_id: uuid.UUID, report_id: uuid.UUID) -> ResearchReport:
        report = await self.repo.get(workspace_id, report_id)
        if report is None:
            raise NotFoundError("Research report not found", code="research_not_found")
        if report.trend_id is None:
            raise BadRequestError("This report is not linked to a trend", code="trend_required")
        return await self.generate(workspace_id, user_id, ResearchCreate(trend_id=report.trend_id, regenerate=True))
