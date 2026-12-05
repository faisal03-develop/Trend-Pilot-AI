from __future__ import annotations

from app.modules.content.quality_checks import detect_unsupported_claims, evaluate_content


def test_quality_flags_invented_urls():
    result = evaluate_content(
        title="Title",
        hook="A hook",
        body="Read more at https://invented.example.com/not-a-source " + "word " * 80,
        conclusion="Conclusion",
        hashtags=["#AI"],
        sources=[{"url": "https://real.example.com"}],
    )
    assert result.score < 100
    assert any("not attached sources" in issue for issue in result.issues)


def test_unsupported_numeric_claims_flagged_without_sources():
    claims = detect_unsupported_claims("Adoption grew 342% last year.", [])
    assert claims
    assert "342%" in claims[0]
