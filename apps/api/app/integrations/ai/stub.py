"""Explicit deterministic stub provider for tests and offline development.

Never enabled automatically in production. Set AI_PROVIDER=stub to opt in.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from app.integrations.ai.base import AIProvider, AIProviderResult


class StubAIProvider(AIProvider):
    name = "stub"

    def _stub_data(self, schema: type[BaseModel], prompt: str) -> dict[str, Any]:
        name = schema.__name__
        if name == "LinkedInPostOutput":
            return {
                "title": "Stub post",
                "hook": "A concise hook.",
                "body": "Stub body generated from provided context.",
                "conclusion": "Stub conclusion.",
                "call_to_action": "What do you think?",
                "hashtags": ["#AI", "#Tech"],
                "content_angle": "Stub angle",
                "suggested_audience": "Technology professionals",
                "editorial_notes": "Stub provider output",
                "sources": [],
            }
        if name == "ResearchReportOutput":
            return {
                "title": "Stub research report",
                "executive_summary": "Stub summary based only on provided sources.",
                "key_developments": ["Stub development"],
                "differing_viewpoints": [],
                "entities": [],
                "content_angles": ["Stub angle"],
                "findings": [],
                "missing_information": ["Stub provider does not perform research"],
            }
        if name == "ContentIdeaListOutput":
            return {
                "ideas": [
                    {
                        "title": f"Stub idea {index}",
                        "angle": "Stub angle",
                        "rationale": "Stub rationale",
                        "target_audience": "Technology professionals",
                        "format_suggestion": "text",
                        "score": 50,
                    }
                    for index in range(1, 4)
                ]
            }
        if name == "ContentEvaluationOutput":
            return {
                "quality_score": 60,
                "strengths": ["Clear structure"],
                "issues": [],
                "unsupported_claims": [],
                "suggestions": [],
                "hashtag_suggestions": ["#Technology"],
            }
        if name == "CarouselOutput":
            return {
                "title": "Stub carousel",
                "slides": [
                    {"title": f"Slide {index}", "body": "Stub slide body", "design_hint": "clean"}
                    for index in range(1, 6)
                ],
            }
        if name == "TrendAnalysisOutput":
            return {
                "summary": "Stub trend summary",
                "category": "Technology",
                "keywords": ["technology"],
                "key_themes": [],
                "confidence": 50,
            }
        if name == "TrendCategorizationOutput":
            return {"category": "Technology", "keywords": ["technology"]}
        if name == "ContentVariantOutput":
            return {"variants": []}
        # Generic fallback based on the schema fields.
        data: dict[str, Any] = {}
        for field_name, field in schema.model_fields.items():
            if field.is_required():
                annotation = field.annotation
                if annotation is str:
                    data[field_name] = "stub"
                elif annotation is list:
                    data[field_name] = []
                elif annotation is dict:
                    data[field_name] = {}
                elif annotation is int:
                    data[field_name] = 0
                elif annotation is float:
                    data[field_name] = 0.0
                elif annotation is bool:
                    data[field_name] = False
        return data

    async def generate_structured(self, *, prompt, schema, system_instruction=None, model=None, temperature=0.4):
        return AIProviderResult(
            data=self._stub_data(schema, prompt),
            model=model or "stub-text",
            input_tokens=max(len(prompt) // 4, 1),
            output_tokens=50,
            duration_ms=1,
        )

    async def generate_text(self, *, prompt, system_instruction=None, model=None, temperature=0.4):
        return AIProviderResult(
            data={"text": "Stub response."}, model=model or "stub-text", input_tokens=1, output_tokens=2, duration_ms=1
        )

    async def generate_image(self, *, prompt, model=None) -> tuple[bytes, str]:
        import base64

        # 1x1 transparent PNG.
        png = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9Zl1sAAAAASUVORK5CYII="
        )
        return png, "image/png"
