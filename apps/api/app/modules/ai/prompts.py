"""Versioned prompt builders. Prompt text changes should bump PROMPT_VERSION."""

from __future__ import annotations

from typing import Any

PROMPT_VERSION = "2026-01-1"

SYSTEM_INSTRUCTION = """You are TrendPilot AI, an expert technology trend analyst and LinkedIn content strategist.
Rules that must never be broken:
1. Never invent URLs, publications, authors, statistics, quotes or citations.
2. Only reference sources explicitly provided in the prompt. If a fact is not in the provided sources, do not claim it.
3. Clearly separate verified source facts from your own interpretation.
4. If information is missing, say so rather than filling gaps.
5. Return only the requested structured output. No markdown fences around JSON.
6. Keep content accurate, specific and free of hype."""

RESEARCH_SYSTEM = (
    SYSTEM_INSTRUCTION
    + """
You are producing a research brief for human review. Every key development must be traceable
to one of the provided source IDs. Mark interpretations as ai_interpretation and gaps as
missing_information. Never fabricate source references."""
)

CONTENT_SYSTEM = (
    SYSTEM_INSTRUCTION
    + """
You write LinkedIn posts for human review. Never publish automatically. Preserve provided
source URLs exactly; if no source URL is provided, return an empty URL rather than inventing one."""
)


def format_sources(sources: list[dict[str, Any]], max_chars: int = 12000) -> str:
    blocks: list[str] = []
    used = 0
    for index, source in enumerate(sources, start=1):
        block = (
            f"[SOURCE {index}]\n"
            f"id: {source.get('id', '')}\n"
            f"title: {source.get('title', '')}\n"
            f"url: {source.get('url') or '(none provided)'}\n"
            f"author: {source.get('author') or '(unknown)'}\n"
            f"published_at: {source.get('published_at') or '(unknown)'}\n"
            f"excerpt: {(source.get('excerpt') or source.get('content') or '')[:1800]}\n"
        )
        if used + len(block) > max_chars:
            break
        blocks.append(block)
        used += len(block)
    return "\n".join(blocks) if blocks else "(No sources were provided. Do not invent facts or citations.)"


def trend_analysis_prompt(trend_title: str, sources: list[dict[str, Any]]) -> str:
    return f"""Analyze the following trend using only the provided sources.

TREND: {trend_title}

{format_sources(sources)}

Produce:
- a factual summary of what is happening
- the best matching category
- normalized keywords (lowercase, no hashtags)
- key themes
- confidence 0-100 based on source quality and agreement
"""


def content_ideas_prompt(*, topic: str, context: str, count: int, writing_style: str, audience: str | None) -> str:
    return f"""Generate {count} distinct LinkedIn content ideas.

TOPIC: {topic}
WRITING STYLE: {writing_style}
TARGET AUDIENCE: {audience or "technology professionals"}

RESEARCH CONTEXT:
{context[:12000]}

Each idea must have a concrete angle, rationale, audience and suggested format
(text, image or carousel). Avoid generic listicles and unsupported claims.
"""


def linkedin_post_prompt(
    *,
    topic: str,
    context: str,
    angle: str,
    writing_style: str,
    audience: str | None,
    additional_instructions: str | None,
    sources: list[dict[str, Any]],
) -> str:
    return f"""Write one LinkedIn post.

TOPIC: {topic}
ANGLE: {angle}
WRITING STYLE: {writing_style}
TARGET AUDIENCE: {audience or "technology professionals"}
EXTRA INSTRUCTIONS: {additional_instructions or "none"}

RESEARCH CONTEXT:
{context[:12000]}

PROVIDED SOURCES:
{format_sources(sources, max_chars=5000)}

Requirements:
- a strong hook in the first line
- substantive main body (600-1400 characters is typical)
- a clear conclusion
- a call to action where appropriate
- 3-6 relevant hashtags
- source references only from the provided sources
- editorial notes flagging anything a human should verify
"""


def research_prompt(*, trend_title: str, sources: list[dict[str, Any]], focus: str | None = None) -> str:
    return f"""Build a research brief for the trend below.

TREND: {trend_title}
FOCUS: {focus or "overall landscape, key developments, disagreements and content angles"}

{format_sources(sources, max_chars=16000)}

Requirements:
- executive summary grounded in the sources
- key developments
- differing viewpoints if present
- important entities
- potential content angles
- findings classified as verified_fact, ai_interpretation, unverified_claim or missing_information
- list missing information explicitly
"""


def carousel_prompt(*, title: str, context: str, slide_count: int) -> str:
    return f"""Create a {slide_count}-slide LinkedIn carousel outline.

TITLE: {title}
CONTEXT:
{context[:10000]}

Each slide needs a short punchy title and 1-3 sentences of body copy.
Slide 1 is the hook, the final slide is a conclusion/CTA. Do not invent statistics.
"""


def evaluation_prompt(*, title: str, body: str, sources: list[dict[str, Any]]) -> str:
    return f"""Evaluate this LinkedIn draft before human review.

TITLE: {title}
BODY:
{body[:8000]}

PROVIDED SOURCES:
{format_sources(sources, max_chars=4000)}

Return a quality score 0-100, strengths, issues, unsupported claims, suggestions and
hashtag suggestions. Be strict about unsupported claims and fabricated citations.
"""


def image_prompt(*, topic: str, style: str | None = None, content: str | None = None) -> str:
    return f"""Create a professional, editorial LinkedIn image.

TOPIC: {topic}
STYLE: {style or "modern minimal tech editorial, high contrast, clean composition"}
CONTEXT: {(content or "")[:2000]}

No text overlays, no logos, no watermarks, no recognizable real people. 16:9 composition.
"""


def categorization_prompt(*, trend_title: str, keywords: list[str]) -> str:
    return f"""Categorize this trend.

TREND: {trend_title}
KEYWORDS: {", ".join(keywords[:20])}

Choose a concise category name and normalized keywords.
"""


def variants_prompt(*, topic: str, context: str, count: int = 3) -> str:
    return f"""Create {count} alternative LinkedIn post variants for the same topic.

TOPIC: {topic}
CONTEXT:
{context[:8000]}

Each variant should use a different hook and angle. Do not invent facts or URLs.
"""
