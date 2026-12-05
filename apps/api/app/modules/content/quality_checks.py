"""Deterministic pre-review quality checks. AI insights are stored separately."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

_URL_RE = re.compile(r"https?://[^\s)\]}>\"']+")


@dataclass(slots=True)
class QualityResult:
    score: float
    issues: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    checks: dict[str, Any] = field(default_factory=dict)

    def as_report(self) -> dict[str, Any]:
        return {
            "score": self.score,
            "issues": self.issues,
            "warnings": self.warnings,
            "checks": self.checks,
            "source": "deterministic_rules",
        }


def evaluate_content(
    *,
    title: str,
    hook: str | None,
    body: str | None,
    conclusion: str | None,
    hashtags: list[str] | None,
    sources: list[dict[str, Any]] | None,
) -> QualityResult:
    issues: list[str] = []
    warnings: list[str] = []
    checks: dict[str, Any] = {}
    score = 100.0
    text = body or ""
    hook_text = hook or ""

    checks["body_chars"] = len(text)
    if len(text) < 280:
        issues.append("Body is shorter than 280 characters and may lack substance")
        score -= 20
    if len(text) > 3200:
        warnings.append("Body exceeds 3200 characters; LinkedIn may truncate the post")
        score -= 8
    if not hook_text.strip():
        issues.append("Missing hook")
        score -= 15
    elif len(hook_text) > 220:
        warnings.append("Hook is long and may be truncated in the feed")
        score -= 5
    if not conclusion:
        warnings.append("Missing explicit conclusion")
        score -= 5

    tags = hashtags or []
    checks["hashtag_count"] = len(tags)
    if len(tags) > 8:
        warnings.append("More than 8 hashtags may look spammy")
        score -= 5
    malformed = [tag for tag in tags if not tag.startswith("#") or " " in tag]
    if malformed:
        issues.append(f"Malformed hashtags: {', '.join(malformed[:5])}")
        score -= 5

    allowed_urls = {source.get("url") for source in (sources or []) if source.get("url")}
    mentioned_urls = set(_URL_RE.findall(text)) | set(_URL_RE.findall(hook_text))
    unverified_urls = sorted(url for url in mentioned_urls if url not in allowed_urls)
    checks["urls_in_body"] = sorted(mentioned_urls)
    checks["unverified_urls"] = unverified_urls
    if unverified_urls:
        issues.append("Body contains URLs that are not attached sources")
        score -= 25

    if not sources:
        warnings.append("No sources attached; verify factual claims manually")

    checks["word_count"] = len(text.split())
    return QualityResult(score=max(0.0, round(score, 2)), issues=issues, warnings=warnings, checks=checks)


def detect_unsupported_claims(body: str, sources: list[dict[str, Any]] | None) -> list[str]:
    """Flag numeric/statistical claims when no source is attached."""
    claims = re.findall(r"\b\d+(?:\.\d+)?%|\b\d{2,}(?:,\d{3})+\b", body or "")
    if claims and not sources:
        return [f"Numeric claim without attached source: {claim}" for claim in claims[:10]]
    return []
