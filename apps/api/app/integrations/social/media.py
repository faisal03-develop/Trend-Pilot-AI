"""Media preparation helpers for social publishing.

Instagram fetches images from a public URL and accepts JPEG only. These helpers
normalize uploaded/generated media before it is exposed to the platform.
"""

from __future__ import annotations

import io
import ipaddress
from urllib.parse import urlparse

from PIL import Image, ImageOps

from app.integrations.social.base import SocialIntegrationError

INSTAGRAM_JPEG_MIME = "image/jpeg"
INSTAGRAM_MAX_IMAGE_BYTES = 8 * 1024 * 1024
INSTAGRAM_MIN_ASPECT_RATIO = 4 / 5
INSTAGRAM_MAX_ASPECT_RATIO = 1.91
INSTAGRAM_MAX_DIMENSION = 1440


def to_instagram_jpeg(image_bytes: bytes) -> bytes:
    """Return a valid Instagram JPEG.

    Instagram only accepts JPEG. Images outside the supported aspect-ratio
    range are center-cropped rather than stretched, and oversized images are
    downscaled to the feed recommendation.
    """

    if not image_bytes:
        raise SocialIntegrationError("Instagram image is empty")
    try:
        with Image.open(io.BytesIO(image_bytes)) as source:
            image = ImageOps.exif_transpose(source).convert("RGBA")
    except Exception as exc:  # noqa: BLE001 - Pillow raises several decoder errors
        raise SocialIntegrationError("Instagram image could not be decoded") from exc

    # Composite transparency onto white so JPEG does not render it black.
    background = Image.new("RGB", image.size, (255, 255, 255))
    background.paste(image, mask=image.getchannel("A"))
    image = background

    width, height = image.size
    if width <= 0 or height <= 0:
        raise SocialIntegrationError("Instagram image has invalid dimensions")
    ratio = width / height
    if ratio > INSTAGRAM_MAX_ASPECT_RATIO:
        target_width = max(1, round(height * INSTAGRAM_MAX_ASPECT_RATIO))
        left = (width - target_width) // 2
        image = image.crop((left, 0, left + target_width, height))
    elif ratio < INSTAGRAM_MIN_ASPECT_RATIO:
        target_height = max(1, round(width / INSTAGRAM_MIN_ASPECT_RATIO))
        top = (height - target_height) // 2
        image = image.crop((0, top, width, top + target_height))

    if max(image.size) > INSTAGRAM_MAX_DIMENSION:
        image.thumbnail((INSTAGRAM_MAX_DIMENSION, INSTAGRAM_MAX_DIMENSION), Image.Resampling.LANCZOS)

    output = io.BytesIO()
    image.save(output, format="JPEG", quality=90, optimize=True, progressive=True)
    data = output.getvalue()
    if len(data) > INSTAGRAM_MAX_IMAGE_BYTES:
        raise SocialIntegrationError("Instagram image exceeds the 8 MB limit after conversion")
    return data


def validate_public_media_url(url: str) -> str:
    """Ensure Instagram can fetch the media from the public internet."""

    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise SocialIntegrationError(
            "Instagram requires a public HTTPS media URL. Configure STORAGE_PROVIDER=s3 "
            "or set STORAGE_PUBLIC_BASE_URL to a public HTTPS host/tunnel."
        )
    host = parsed.hostname.lower()
    if host == "localhost" or host.endswith(".localhost"):
        raise SocialIntegrationError(
            "Instagram cannot fetch media from localhost. Use a public HTTPS host or tunnel."
        )
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return url
    if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved:
        raise SocialIntegrationError(
            "Instagram cannot fetch media from a private IP address. Use a public HTTPS host."
        )
    return url


__all__ = [
    "INSTAGRAM_JPEG_MIME",
    "to_instagram_jpeg",
    "validate_public_media_url",
]
