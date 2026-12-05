"""Keyword/entity clustering used to group related stories into trends."""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.shared.utils.normalization import keywords, title_similarity, tokenize

_ENTITY_RE = re.compile(r"\b[A-Z][a-zA-Z0-9+#.]{1,}\b")


@dataclass(slots=True)
class ClusterCandidate:
    id: str
    title: str
    keywords: list[str]


def item_tokens(title: str, content: str | None, extra: list[str] | None = None) -> set[str]:
    tokens = set(tokenize(f"{title} {content or ''}"))
    if extra:
        tokens |= set(extra)
    return tokens


def similarity_to_trend(title: str, content: str | None, trend_keywords: list[str], trend_title: str) -> float:
    title_score = title_similarity(title, trend_title)
    item_set = item_tokens(title, content)
    keyword_set = set(trend_keywords) | set(tokenize(trend_title))
    overlap = len(item_set & keyword_set) / max(len(keyword_set), 1)
    return round(max(title_score, overlap), 4)


def extract_entities(title: str, content: str | None = None) -> list[str]:
    entities: list[str] = []
    for match in _ENTITY_RE.findall(f"{title} {content or ''}"):
        if match.lower() not in {"the", "a", "an", "this", "new", "why", "how"} and match not in entities:
            entities.append(match)
    return entities[:20]


def derive_trend_keywords(title: str, content: str | None, entities: list[str] | None = None) -> list[str]:
    base = keywords(f"{title} {content or ''}", limit=10)
    merged = list(dict.fromkeys([*base, *[entity.lower() for entity in (entities or [])]]))
    return merged[:12]


def best_cluster(
    *,
    title: str,
    content: str | None,
    candidates: list[ClusterCandidate],
    threshold: float,
) -> tuple[ClusterCandidate | None, float]:
    best: ClusterCandidate | None = None
    best_score = 0.0
    for candidate in candidates:
        score = similarity_to_trend(title, content, candidate.keywords, candidate.title)
        if score > best_score:
            best = candidate
            best_score = score
    if best is not None and best_score >= threshold:
        return best, best_score
    return None, best_score
