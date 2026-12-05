"""Text and URL normalization used by collection, dedup and trend detection."""

from __future__ import annotations

import hashlib
import re
import unicodedata
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

_TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
    "ref",
    "ref_src",
    "igshid",
}
_STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "have",
    "how",
    "in",
    "is",
    "it",
    "its",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "was",
    "were",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "will",
    "with",
    "you",
    "your",
    "we",
    "our",
    "new",
    "now",
}
_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+#.-]{1,}")
_WHITESPACE_RE = re.compile(r"\s+")


def slugify(value: str, max_length: int = 120) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", normalized).strip("-").lower()
    return slug[:max_length] or "item"


def normalize_text(value: str) -> str:
    return _WHITESPACE_RE.sub(" ", unicodedata.normalize("NFKC", value or "")).strip()


def tokenize(value: str) -> list[str]:
    text = unicodedata.normalize("NFKC", value or "").lower()
    return [token for token in _TOKEN_RE.findall(text) if token not in _STOPWORDS]


def keywords(value: str, limit: int = 12) -> list[str]:
    counts: dict[str, int] = {}
    for token in tokenize(value):
        counts[token] = counts.get(token, 0) + 1
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [word for word, _ in ordered[:limit]]


def normalize_url(url: str) -> str:
    if not url:
        return ""
    parts = urlsplit(url.strip())
    scheme = (parts.scheme or "https").lower()
    netloc = parts.netloc.lower()
    if netloc.startswith("www."):
        netloc = netloc[4:]
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=False)
        if key.lower() not in _TRACKING_PARAMS
    ]
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((scheme, netloc, path, urlencode(sorted(query)), ""))


def content_hash(*parts: str | None) -> str:
    digest = hashlib.sha256()
    for part in parts:
        digest.update((part or "").strip().encode("utf-8"))
        digest.update(b"\x1f")
    return digest.hexdigest()


def jaccard_similarity(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def title_similarity(left: str, right: str) -> float:
    return jaccard_similarity(set(tokenize(left)), set(tokenize(right)))


def canonical_external_id(source_type: str, external_id: str) -> str:
    return f"{source_type}:{external_id.strip()}"


def truncate(value: str | None, length: int) -> str | None:
    if value is None:
        return None
    return value if len(value) <= length else value[: length - 1] + "…"
