"""AI provider contract and structured output schemas."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, TypeVar

from pydantic import BaseModel, Field

SchemaT = TypeVar("SchemaT", bound=BaseModel)


@dataclass(slots=True)
class AIProviderResult:
    data: dict[str, Any]
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    duration_ms: int = 0
    raw_text: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class AIProvider(ABC):
    name: str

    @abstractmethod
    async def generate_structured(
        self,
        *,
        prompt: str,
        schema: type[BaseModel],
        system_instruction: str | None = None,
        model: str | None = None,
        temperature: float = 0.4,
    ) -> AIProviderResult: ...

    @abstractmethod
    async def generate_text(
        self,
        *,
        prompt: str,
        system_instruction: str | None = None,
        model: str | None = None,
        temperature: float = 0.4,
    ) -> AIProviderResult: ...

    @abstractmethod
    async def generate_image(self, *, prompt: str, model: str | None = None) -> tuple[bytes, str]: ...


# ---- Structured output contracts -------------------------------------------------


class SourceReference(BaseModel):
    source_id: str = ""
    title: str = ""
    url: str = ""
    note: str | None = None


class TrendAnalysisOutput(BaseModel):
    summary: str
    category: str
    keywords: list[str] = Field(default_factory=list)
    key_themes: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0, le=100)


class ContentAngleOutput(BaseModel):
    title: str
    angle: str
    rationale: str
    target_audience: str
    format_suggestion: str = "text"
    score: float = Field(default=0.0, ge=0, le=100)


class ContentIdeaListOutput(BaseModel):
    ideas: list[ContentAngleOutput]


class LinkedInPostOutput(BaseModel):
    title: str
    hook: str
    body: str
    conclusion: str
    call_to_action: str | None = None
    hashtags: list[str] = Field(default_factory=list)
    content_angle: str
    suggested_audience: str
    editorial_notes: str | None = None
    sources: list[SourceReference] = Field(default_factory=list)


class ContentVariantOutput(BaseModel):
    variants: list[LinkedInPostOutput]


class ResearchFindingOutput(BaseModel):
    finding_type: str = Field(description="verified_fact, ai_interpretation, unverified_claim or missing_information")
    statement: str
    confidence: float = Field(default=0.0, ge=0, le=100)
    source_ids: list[str] = Field(default_factory=list)


class ResearchReportOutput(BaseModel):
    title: str
    executive_summary: str
    key_developments: list[str] = Field(default_factory=list)
    differing_viewpoints: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)
    content_angles: list[str] = Field(default_factory=list)
    findings: list[ResearchFindingOutput] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)


class CarouselSlideOutput(BaseModel):
    title: str
    body: str
    design_hint: str | None = None


class CarouselOutput(BaseModel):
    title: str
    slides: list[CarouselSlideOutput]


class ContentEvaluationOutput(BaseModel):
    quality_score: float = Field(default=0, ge=0, le=100)
    strengths: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)
    unsupported_claims: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    hashtag_suggestions: list[str] = Field(default_factory=list)


class TrendCategorizationOutput(BaseModel):
    category: str
    keywords: list[str] = Field(default_factory=list)
