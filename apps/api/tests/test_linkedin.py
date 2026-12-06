from __future__ import annotations

from urllib.parse import parse_qs, urlparse

import httpx
import pytest
import respx
from app.core.config import settings
from app.integrations.social.linkedin import LinkedInPublisher


@pytest.fixture
def linkedin_settings(monkeypatch):
    monkeypatch.setattr(settings, "linkedin_client_id", "86py1kxiwxvx3l")
    monkeypatch.setattr(settings, "linkedin_client_secret", "test-linkedin-secret")
    monkeypatch.setattr(
        settings,
        "linkedin_redirect_uri",
        "http://localhost:8000/api/v1/integrations/linkedin/callback/redirect",
    )
    monkeypatch.setattr(
        settings,
        "linkedin_scopes",
        ["openid", "profile", "email", "w_member_social"],
    )


def test_linkedin_authorization_url_omits_pkce(linkedin_settings):
    url = LinkedInPublisher().authorization_url(state="signed-state", code_challenge="unused")

    query = parse_qs(urlparse(url).query)
    assert url.startswith("https://www.linkedin.com/oauth/v2/authorization?")
    assert query["client_id"] == ["86py1kxiwxvx3l"]
    assert query["state"] == ["signed-state"]
    assert query["scope"] == ["openid profile email w_member_social"]
    # LinkedIn ignores code_challenge on authorize and rejects code_verifier on
    # exchange, so neither may be sent.
    assert "code_challenge" not in query
    assert "code_challenge_method" not in query


@pytest.mark.asyncio
async def test_linkedin_exchange_code_omits_code_verifier(linkedin_settings):
    captured: dict[str, str] = {}

    def capture(request: httpx.Request) -> httpx.Response:
        captured.update(dict(httpx.QueryParams(request.content.decode())))
        return httpx.Response(
            200,
            json={
                "access_token": "linkedin-access-token",
                "expires_in": 5_184_000,
                "scope": "openid profile email w_member_social",
            },
        )

    with respx.mock(assert_all_called=True) as router:
        router.post("https://www.linkedin.com/oauth/v2/accessToken").mock(side_effect=capture)

        async with httpx.AsyncClient() as client:
            tokens = await LinkedInPublisher(client=client).exchange_code(
                code="authorization-code", code_verifier="unused"
            )

    assert tokens.access_token == "linkedin-access-token"
    assert tokens.expires_in == 5_184_000
    assert captured["grant_type"] == "authorization_code"
    assert captured["code"] == "authorization-code"
    assert captured["redirect_uri"] == settings.linkedin_redirect_uri
    assert "code_verifier" not in captured
