"""Pluggable email delivery. Console provider is used in development."""

from __future__ import annotations

import asyncio
import smtplib
from dataclasses import dataclass
from email.message import EmailMessage

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass(slots=True)
class EmailPayload:
    to: str
    subject: str
    text: str
    html: str | None = None


class EmailProvider:
    async def send(self, payload: EmailPayload) -> None:  # pragma: no cover - interface
        raise NotImplementedError


class ConsoleEmailProvider(EmailProvider):
    async def send(self, payload: EmailPayload) -> None:
        logger.info(
            "email_console_delivery",
            extra={"event": "email_console_delivery", "to": payload.to, "subject": payload.subject},
        )


class SMTPEmailProvider(EmailProvider):
    def __init__(self) -> None:
        if not settings.smtp_host:
            raise RuntimeError("SMTP_HOST is required when EMAIL_PROVIDER=smtp")

    async def send(self, payload: EmailPayload) -> None:
        await asyncio.to_thread(self._send_sync, payload)

    def _send_sync(self, payload: EmailPayload) -> None:
        message = EmailMessage()
        message["From"] = settings.email_from
        message["To"] = payload.to
        message["Subject"] = payload.subject
        message.set_content(payload.text)
        if payload.html:
            message.add_alternative(payload.html, subtype="html")
        if not settings.smtp_host:
            raise RuntimeError("SMTP_HOST is required when EMAIL_PROVIDER=smtp")
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30) as client:
            if settings.smtp_use_tls:
                client.starttls()
            if settings.smtp_username and settings.smtp_password:
                client.login(settings.smtp_username, settings.smtp_password)
            client.send_message(message)


def get_email_provider() -> EmailProvider:
    provider = settings.email_provider.lower()
    if provider == "smtp":
        return SMTPEmailProvider()
    return ConsoleEmailProvider()


async def send_email(to: str, subject: str, text: str, html: str | None = None) -> None:
    provider = get_email_provider()
    try:
        await provider.send(EmailPayload(to=to, subject=subject, text=text, html=html))
    except Exception as exc:
        # Email must never break the primary request path.
        logger.error("email_delivery_failed", extra={"event": "email_delivery_failed"}, exc_info=exc)


def verification_email(full_name: str, token: str) -> EmailPayload:
    link = f"{settings.app_base_url}/verify-email?token={token}"
    return EmailPayload(
        to="",
        subject="Verify your TrendPilot AI email",
        text=f"Hi {full_name},\n\nVerify your email address: {link}\n\nThis link expires in 24 hours.",
        html=(
            f'<p>Hi {full_name},</p><p><a href="{link}">Verify your email address</a></p>'
            "<p>This link expires in 24 hours.</p>"
        ),
    )


def password_reset_email(full_name: str, token: str) -> EmailPayload:
    link = f"{settings.app_base_url}/reset-password?token={token}"
    return EmailPayload(
        to="",
        subject="Reset your TrendPilot AI password",
        text=f"Hi {full_name},\n\nReset your password: {link}\n\nIf you did not request this, ignore this email.",
        html=(
            f'<p>Hi {full_name},</p><p><a href="{link}">Reset your password</a></p>'
            "<p>If you did not request this, ignore this email.</p>"
        ),
    )
