"""Content generation, editing, versioning and review submission."""

from __future__ import annotations

import uuid
from typing import Any

from app.core.exceptions import BadRequestError, ConflictError, NotFoundError
from app.core.logging import get_logger
from app.integrations.ai.base import ContentIdeaListOutput, ContentVariantOutput, LinkedInPostOutput
from app.modules.ai.prompts import (
    CONTENT_SYSTEM,
    PROMPT_VERSION,
    content_ideas_prompt,
    linkedin_post_prompt,
    variants_prompt,
)
from app.modules.ai.service import AIService
from app.modules.content.models import ContentIdea, ContentPost, ContentSource
from app.modules.content.quality_checks import detect_unsupported_claims, evaluate_content
from app.modules.content.repository import ContentRepository
from app.modules.content.schemas import (
    ContentCreate,
    ContentGenerateRequest,
    ContentSourceInput,
    ContentUpdate,
    IdeaGenerateRequest,
    SubmitReviewRequest,
)
from app.modules.content.versioning import make_version
from app.modules.research.repository import ResearchRepository
from app.modules.research.source_verification import select_research_sources
from app.modules.trends.repository import TrendRepository
from app.shared.enums.status import ContentStatus
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)

LOCKED_STATUSES = {ContentStatus.PUBLISHING, ContentStatus.PUBLISHED}


class ContentService:
    def __init__(self, db: AsyncSession, ai_service: AIService | None = None) -> None:
        self.db = db
        self.repo = ContentRepository(db)
        self.trend_repo = TrendRepository(db)
        self.research_repo = ResearchRepository(db)
        self.ai_service = ai_service

    # ---- Context assembly -------------------------------------------------
    async def _build_context(
        self,
        workspace_id: uuid.UUID,
        *,
        trend_id: uuid.UUID | None,
        research_report_id: uuid.UUID | None,
        idea_id: uuid.UUID | None,
        custom_topic: str | None,
    ) -> dict[str, Any]:
        topic = custom_topic or ""
        context_parts: list[str] = []
        prompt_sources: list[dict[str, Any]] = []
        raw_item_ids: list[uuid.UUID] = []
        trend = None
        report = None
        idea = None
        if idea_id:
            idea = await self.repo.get_idea(workspace_id, idea_id)
            if idea is None:
                raise NotFoundError("Content idea not found", code="idea_not_found")
            trend_id = trend_id or idea.trend_id
            research_report_id = research_report_id or idea.research_report_id
            topic = topic or idea.title
            if idea.angle:
                context_parts.append(f"Chosen angle: {idea.angle}\nRationale: {idea.rationale or ''}")
        if research_report_id:
            report = await self.research_repo.get(workspace_id, research_report_id)
            if report is None:
                raise NotFoundError("Research report not found", code="research_not_found")
            topic = topic or report.title
            context_parts.append(f"Research summary:\n{report.executive_summary or ''}")
            context_parts.append(
                "Key developments:\n"
                + "\n".join(f"- {item.get('statement', '')}" for item in (report.key_developments or []))
            )
            report_sources = await self.research_repo.sources(report.id)
            for source in report_sources:
                prompt_sources.append(
                    {
                        "id": str(source.raw_item_id) if source.raw_item_id else str(source.id),
                        "title": source.source_title,
                        "url": source.source_url,
                        "author": source.source_author,
                        "published_at": source.published_at.isoformat() if source.published_at else None,
                        "excerpt": source.excerpt,
                    }
                )
                if source.raw_item_id:
                    raw_item_ids.append(source.raw_item_id)
        if trend_id and not report:
            trend = await self.trend_repo.get(workspace_id, trend_id)
            if trend is None:
                raise NotFoundError("Trend not found", code="trend_not_found")
            topic = topic or trend.title
            context_parts.append(f"Trend summary:\n{trend.summary or ''}")
            context_parts.append(f"Lifecycle: {trend.lifecycle}; score: {trend.score}")
            rows = await self.trend_repo.items_for_trend(workspace_id, trend_id)
            for item, _source, _credibility in select_research_sources(rows, limit=8):
                prompt_sources.append(
                    {
                        "id": str(item.id),
                        "title": item.title,
                        "url": item.url,
                        "author": item.author,
                        "published_at": item.published_at.isoformat() if item.published_at else None,
                        "excerpt": (item.summary or item.content or "")[:1500],
                    }
                )
                raw_item_ids.append(item.id)
        elif trend_id and report and trend is None:
            trend = await self.trend_repo.get(workspace_id, trend_id)
        if not topic and not context_parts:
            raise BadRequestError(
                "Provide trend_id, research_report_id, idea_id or custom_topic", code="content_context_required"
            )
        return {
            "topic": topic or "Custom topic",
            "context": "\n\n".join(context_parts),
            "prompt_sources": prompt_sources,
            "raw_item_ids": list(dict.fromkeys(raw_item_ids)),
            "trend": trend,
            "report": report,
            "idea": idea,
        }

    async def _generate_post(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, payload: ContentGenerateRequest
    ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
        ctx = await self._build_context(
            workspace_id,
            trend_id=payload.trend_id,
            research_report_id=payload.research_report_id,
            idea_id=payload.idea_id,
            custom_topic=payload.custom_topic,
        )
        ai = self.ai_service or AIService(self.db)
        output = await ai.generate_structured(
            workspace_id=workspace_id,
            user_id=user_id,
            request_type="linkedin_post",
            prompt=linkedin_post_prompt(
                topic=ctx["topic"],
                context=ctx["context"],
                angle=payload.content_angle
                or (ctx["idea"].angle if ctx["idea"] else "the most useful angle for the audience"),
                writing_style=payload.writing_style,
                audience=payload.target_audience,
                additional_instructions=payload.additional_instructions,
                sources=ctx["prompt_sources"],
            ),
            schema=LinkedInPostOutput,
            system_instruction=CONTENT_SYSTEM,
            temperature=0.6,
            related_entity_type="content_generation",
            related_entity_id=ctx["trend"].id if ctx["trend"] else None,
            prompt_version=PROMPT_VERSION,
        )
        sources_payload = [
            {"title": source["title"], "url": source["url"], "author": source.get("author")}
            for source in ctx["prompt_sources"]
        ]
        quality = evaluate_content(
            title=output.title,
            hook=output.hook,
            body=output.body,
            conclusion=output.conclusion,
            hashtags=output.hashtags,
            sources=sources_payload,
        )
        data = output.model_dump()
        data["hashtags"] = [tag if tag.startswith("#") else f"#{tag}" for tag in output.hashtags]
        data["sources"] = sources_payload
        return data, quality.as_report(), ctx

    async def preview(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, payload: ContentGenerateRequest
    ) -> dict[str, Any]:
        data, quality, _ = await self._generate_post(workspace_id, user_id, payload)
        return {"content": data, "quality": quality, "persisted": False}

    async def generate(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, payload: ContentGenerateRequest
    ) -> ContentPost:
        data, quality, ctx = await self._generate_post(workspace_id, user_id, payload)
        post = ContentPost(
            workspace_id=workspace_id,
            trend_id=ctx["trend"].id if ctx["trend"] else payload.trend_id,
            research_report_id=ctx["report"].id if ctx["report"] else payload.research_report_id,
            idea_id=payload.idea_id,
            title=data["title"],
            format=str(payload.format),
            status=str(ContentStatus.DRAFT),
            body=data.get("body"),
            hook=data.get("hook"),
            conclusion=data.get("conclusion"),
            call_to_action=data.get("call_to_action"),
            hashtags=data.get("hashtags", []),
            sources=data.get("sources", []),
            content_angle=data.get("content_angle"),
            suggested_audience=data.get("suggested_audience"),
            editorial_notes=data.get("editorial_notes"),
            writing_style=payload.writing_style,
            quality_score=quality["score"],
            quality_report={
                **quality,
                "unsupported_claims": detect_unsupported_claims(data.get("body", ""), data.get("sources")),
            },
            created_by_id=user_id,
        )
        self.db.add(post)
        await self.db.flush()
        version = make_version(
            post,
            version=1,
            title=post.title,
            body=post.body,
            hook=post.hook,
            conclusion=post.conclusion,
            call_to_action=post.call_to_action,
            hashtags=post.hashtags,
            change_summary="AI generated",
            created_by_id=user_id,
        )
        self.db.add(version)
        await self.db.flush()
        post.current_version_id = version.id
        await self._sync_sources(post, ctx["prompt_sources"])
        await self.db.commit()
        await self.db.refresh(post)
        return post

    async def get(self, workspace_id: uuid.UUID, content_id: uuid.UUID) -> ContentPost:
        post = await self.repo.get(workspace_id, content_id)
        if post is None:
            raise NotFoundError("Content not found", code="content_not_found")
        return post

    async def list_items(
        self,
        workspace_id: uuid.UUID,
        *,
        status: str | None,
        format_: str | None,
        trend_id: uuid.UUID | None,
        search: str | None,
        page: int,
        page_size: int,
    ) -> tuple[list[ContentPost], int]:
        return await self.repo.list_items(
            workspace_id,
            status=status,
            format_=format_,
            trend_id=trend_id,
            search=search,
            offset=(page - 1) * page_size,
            limit=page_size,
        )

    async def create(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, payload: ContentCreate
    ) -> ContentPost:
        """Create a content draft from an author-supplied body.

        This is the manual counterpart to AI generation. It is used by the
        Content Studio's instant-publish flow so the exact text the author
        reviewed is the text that gets approved and published.
        """

        hashtags = [tag if tag.startswith("#") else f"#{tag}" for tag in payload.hashtags]
        quality = evaluate_content(
            title=payload.title,
            hook=payload.hook,
            body=payload.body,
            conclusion=payload.conclusion,
            hashtags=hashtags,
            sources=payload.sources,
        )
        post = ContentPost(
            workspace_id=workspace_id,
            title=payload.title,
            format=str(payload.format),
            status=str(ContentStatus.DRAFT),
            body=payload.body,
            hook=payload.hook,
            conclusion=payload.conclusion,
            call_to_action=payload.call_to_action,
            hashtags=hashtags,
            sources=payload.sources,
            content_angle=payload.content_angle,
            suggested_audience=payload.suggested_audience,
            writing_style=payload.writing_style,
            quality_score=quality.score,
            quality_report={
                **quality.as_report(),
                "unsupported_claims": detect_unsupported_claims(payload.body, payload.sources),
            },
            created_by_id=user_id,
        )
        self.db.add(post)
        await self.db.flush()
        version = make_version(
            post,
            version=1,
            title=post.title,
            body=post.body,
            hook=post.hook,
            conclusion=post.conclusion,
            call_to_action=post.call_to_action,
            hashtags=post.hashtags,
            change_summary="Created manually",
            created_by_id=user_id,
        )
        self.db.add(version)
        await self.db.flush()
        post.current_version_id = version.id
        await self.db.commit()
        await self.db.refresh(post)
        return post

    async def update(
        self, workspace_id: uuid.UUID, content_id: uuid.UUID, user_id: uuid.UUID, payload: ContentUpdate
    ) -> ContentPost:
        post = await self.get(workspace_id, content_id)
        if post.status in LOCKED_STATUSES:
            raise ConflictError("Published or publishing content cannot be edited", code="content_locked")
        data = payload.model_dump(exclude_unset=True)
        change_summary = data.pop("change_summary", None)
        had_approval = post.status == ContentStatus.APPROVED or post.approved_version_id is not None
        for field, value in data.items():
            setattr(post, field, value)
        if data.get("hashtags") is not None:
            post.hashtags = [tag if tag.startswith("#") else f"#{tag}" for tag in data["hashtags"]]
        new_version = make_version(
            post,
            version=await self.repo.next_version(post.id),
            title=post.title,
            body=post.body,
            hook=post.hook,
            conclusion=post.conclusion,
            call_to_action=post.call_to_action,
            hashtags=post.hashtags,
            change_summary=change_summary or "Manual edit",
            created_by_id=user_id,
        )
        self.db.add(new_version)
        await self.db.flush()
        post.current_version_id = new_version.id
        post.quality_score = evaluate_content(
            title=post.title,
            hook=post.hook,
            body=post.body,
            conclusion=post.conclusion,
            hashtags=post.hashtags,
            sources=post.sources,
        ).score
        await self._invalidate_approvals(post, actor_id=user_id, reason="Content changed after approval")
        if had_approval:
            post.approved_version_id = None
            post.status = str(ContentStatus.REVIEW_REQUIRED)
        elif post.status in {ContentStatus.REJECTED, ContentStatus.CHANGES_REQUESTED}:
            post.status = str(ContentStatus.DRAFT)
        await self.db.commit()
        await self.db.refresh(post)
        return post

    async def regenerate(self, workspace_id: uuid.UUID, content_id: uuid.UUID, user_id: uuid.UUID) -> ContentPost:
        post = await self.get(workspace_id, content_id)
        if post.status in LOCKED_STATUSES:
            raise ConflictError("Published or publishing content cannot be regenerated", code="content_locked")
        payload = ContentGenerateRequest(
            trend_id=post.trend_id,
            research_report_id=post.research_report_id,
            idea_id=post.idea_id,
            custom_topic=None if (post.trend_id or post.research_report_id) else post.title,
            content_angle=post.content_angle,
            format=post.format,
            writing_style=post.writing_style,
            target_audience=post.suggested_audience,
        )
        data, quality, ctx = await self._generate_post(workspace_id, user_id, payload)
        for field in (
            "title",
            "body",
            "hook",
            "conclusion",
            "hashtags",
            "content_angle",
            "suggested_audience",
            "editorial_notes",
        ):
            setattr(post, field, data.get(field))
        post.call_to_action = data.get("call_to_action")
        post.sources = data.get("sources", [])
        post.quality_score = quality["score"]
        post.quality_report = quality
        version = make_version(
            post,
            version=await self.repo.next_version(post.id),
            title=post.title,
            body=post.body,
            hook=post.hook,
            conclusion=post.conclusion,
            call_to_action=post.call_to_action,
            hashtags=post.hashtags,
            change_summary="Regenerated with AI",
            created_by_id=user_id,
        )
        self.db.add(version)
        await self.db.flush()
        post.current_version_id = version.id
        await self._invalidate_approvals(post, actor_id=user_id, reason="Content regenerated")
        post.approved_version_id = None
        post.status = str(ContentStatus.REVIEW_REQUIRED)
        await self.db.commit()
        await self.db.refresh(post)
        return post

    async def duplicate(self, workspace_id: uuid.UUID, content_id: uuid.UUID, user_id: uuid.UUID) -> ContentPost:
        source = await self.get(workspace_id, content_id)
        copy = ContentPost(
            workspace_id=workspace_id,
            trend_id=source.trend_id,
            research_report_id=source.research_report_id,
            title=f"{source.title} (copy)",
            format=source.format,
            status=str(ContentStatus.DRAFT),
            body=source.body,
            hook=source.hook,
            conclusion=source.conclusion,
            call_to_action=source.call_to_action,
            hashtags=list(source.hashtags or []),
            sources=list(source.sources or []),
            content_angle=source.content_angle,
            suggested_audience=source.suggested_audience,
            editorial_notes=source.editorial_notes,
            writing_style=source.writing_style,
            quality_score=source.quality_score,
            quality_report=source.quality_report,
            created_by_id=user_id,
        )
        self.db.add(copy)
        await self.db.flush()
        version = make_version(
            copy,
            version=1,
            title=copy.title,
            body=copy.body,
            hook=copy.hook,
            conclusion=copy.conclusion,
            call_to_action=copy.call_to_action,
            hashtags=copy.hashtags,
            change_summary="Duplicated",
            created_by_id=user_id,
        )
        self.db.add(version)
        await self.db.flush()
        copy.current_version_id = version.id
        for item in await self.repo.sources(source.id):
            self.db.add(
                ContentSource(
                    content_post_id=copy.id,
                    workspace_id=workspace_id,
                    raw_item_id=item.raw_item_id,
                    url=item.url,
                    title=item.title,
                    citation=item.citation,
                )
            )
        await self.db.commit()
        await self.db.refresh(copy)
        return copy

    async def delete(self, workspace_id: uuid.UUID, content_id: uuid.UUID) -> None:
        post = await self.get(workspace_id, content_id)
        if post.status == ContentStatus.PUBLISHED:
            raise ConflictError("Published content cannot be deleted", code="content_locked")
        await self.db.delete(post)
        await self.db.commit()

    async def submit_review(
        self, workspace_id: uuid.UUID, content_id: uuid.UUID, user_id: uuid.UUID, payload: SubmitReviewRequest
    ) -> ContentPost:
        post = await self.get(workspace_id, content_id)
        if post.current_version_id is None:
            raise BadRequestError("Content has no version to review", code="missing_version")
        if post.status in LOCKED_STATUSES:
            raise ConflictError("Content is already publishing or published", code="content_locked")
        version = await self.repo.get_version(post.id, post.current_version_id)
        if version is None:
            raise BadRequestError("Current content version is missing", code="missing_version")
        from app.modules.approvals.service import ApprovalService

        await ApprovalService(self.db).request_approval(
            post=post,
            version=version,
            requested_by_id=user_id,
            approver_id=payload.approver_id,
            note=payload.note,
        )
        post.status = str(ContentStatus.REVIEW_REQUIRED)
        await self.db.commit()
        await self.db.refresh(post)
        return post

    async def versions(self, workspace_id: uuid.UUID, content_id: uuid.UUID):
        await self.get(workspace_id, content_id)
        return await self.repo.versions(content_id)

    async def add_sources(
        self, workspace_id: uuid.UUID, content_id: uuid.UUID, sources: list[ContentSourceInput]
    ) -> ContentPost:
        post = await self.get(workspace_id, content_id)
        existing = list(post.sources or [])
        for item in sources:
            entry = {
                "url": item.url,
                "title": item.title,
                "raw_item_id": str(item.raw_item_id) if item.raw_item_id else None,
            }
            if entry not in existing:
                existing.append(entry)
            self.db.add(
                ContentSource(
                    content_post_id=post.id,
                    workspace_id=workspace_id,
                    raw_item_id=item.raw_item_id,
                    url=item.url,
                    title=item.title,
                    citation=item.citation,
                )
            )
        post.sources = existing
        await self.db.commit()
        await self.db.refresh(post)
        return post

    async def generate_variants(
        self, workspace_id: uuid.UUID, content_id: uuid.UUID, user_id: uuid.UUID, count: int = 3
    ) -> list[dict[str, Any]]:
        from app.modules.content.models import ContentVariant

        post = await self.get(workspace_id, content_id)
        ai = self.ai_service or AIService(self.db)
        output = await ai.generate_structured(
            workspace_id=workspace_id,
            user_id=user_id,
            request_type="content_variants",
            prompt=variants_prompt(topic=post.title, context=post.body or "", count=count),
            schema=ContentVariantOutput,
            system_instruction=CONTENT_SYSTEM,
            related_entity_type="content_post",
            related_entity_id=post.id,
            prompt_version=PROMPT_VERSION,
        )
        created = []
        for index, variant in enumerate(output.variants, start=1):
            record = ContentVariant(
                content_post_id=post.id,
                workspace_id=workspace_id,
                label=f"Variant {index}",
                hook=variant.hook,
                body=variant.body,
                hashtags=variant.hashtags,
            )
            self.db.add(record)
            created.append({"label": record.label, "hook": record.hook, "body": record.body})
        await self.db.commit()
        return created

    async def _sync_sources(self, post: ContentPost, prompt_sources: list[dict[str, Any]]) -> None:
        for source in prompt_sources:
            self.db.add(
                ContentSource(
                    content_post_id=post.id,
                    workspace_id=post.workspace_id,
                    raw_item_id=uuid.UUID(source["id"]) if _is_uuid(source.get("id")) else None,
                    url=source.get("url"),
                    title=source.get("title"),
                    citation=source.get("excerpt"),
                )
            )

    async def _invalidate_approvals(self, post: ContentPost, *, actor_id: uuid.UUID, reason: str) -> None:
        from app.modules.approvals.service import ApprovalService

        await ApprovalService(self.db).invalidate_for_content(post.id, actor_id=actor_id, reason=reason)

    # ---- Ideas ------------------------------------------------------------
    async def generate_ideas(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, payload: IdeaGenerateRequest
    ) -> list[ContentIdea]:
        ctx = await self._build_context(
            workspace_id,
            trend_id=payload.trend_id,
            research_report_id=payload.research_report_id,
            idea_id=None,
            custom_topic=payload.custom_topic,
        )
        ai = self.ai_service or AIService(self.db)
        output = await ai.generate_structured(
            workspace_id=workspace_id,
            user_id=user_id,
            request_type="content_ideas",
            prompt=content_ideas_prompt(
                topic=ctx["topic"],
                context=ctx["context"],
                count=payload.count,
                writing_style=payload.writing_style,
                audience=None,
            ),
            schema=ContentIdeaListOutput,
            system_instruction=CONTENT_SYSTEM,
            related_entity_type="content_ideas",
            related_entity_id=ctx["trend"].id if ctx["trend"] else None,
            prompt_version=PROMPT_VERSION,
        )
        ideas: list[ContentIdea] = []
        for item in output.ideas[: payload.count]:
            idea = ContentIdea(
                workspace_id=workspace_id,
                trend_id=ctx["trend"].id if ctx["trend"] else payload.trend_id,
                research_report_id=ctx["report"].id if ctx["report"] else payload.research_report_id,
                title=item.title,
                angle=item.angle,
                rationale=item.rationale,
                target_audience=item.target_audience,
                format_suggestion=item.format_suggestion,
                score=item.score,
                created_by_id=user_id,
            )
            self.db.add(idea)
            ideas.append(idea)
        await self.db.commit()
        return ideas


def _is_uuid(value: Any) -> bool:
    try:
        uuid.UUID(str(value))
        return True
    except (ValueError, TypeError, AttributeError):
        return False
