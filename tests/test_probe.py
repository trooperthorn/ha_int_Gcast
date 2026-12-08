"""Tests for the probe clip view."""

from http import HTTPStatus
import logging

from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
import pytest
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.cast.probe import (
    DATA_PROBE_TOKEN,
    SILENT_CLIP,
    async_setup_probe_view,
)


async def test_probe_view_serves_silence(
    hass: HomeAssistant, hass_client_no_auth: ClientSessionGenerator
) -> None:
    """The clip is served without authentication for the current token only."""
    assert await async_setup_component(hass, "http", {})
    url = async_setup_probe_view(hass)
    assert url == async_setup_probe_view(hass)
    assert url.startswith("/api/cast/probe/") and url.endswith(".wav")

    client = await hass_client_no_auth()
    resp = await client.get(url)
    assert resp.status == HTTPStatus.OK
    assert resp.content_type == "audio/wav"
    assert resp.headers["Cache-Control"] == "no-store"
    body = await resp.read()
    assert body == SILENT_CLIP
    assert body[:4] == b"RIFF" and b"WAVE" in body[:12]
    assert len(body) < 4096

    resp = await client.get("/api/cast/probe/not-the-token.wav")
    assert resp.status == HTTPStatus.NOT_FOUND
    assert hass.data[DATA_PROBE_TOKEN] in url


@pytest.mark.parametrize(
    "path",
    [
        # The client sends %C3%A9 on the wire and aiohttp decodes the match
        # into the one-character str "\u00e9".
        pytest.param("/api/cast/probe/%C3%A9.wav", id="percent-encoded"),
        # A raw character in the path, as a client library user would write
        # it. The client quotes it before sending. Unquoted UTF-8 bytes in the
        # request line never reach a view: aiohttp's parser answers them with
        # 400 itself, so that case is not this view's to handle.
        pytest.param("/api/cast/probe/\u00e9.wav", id="raw-character"),
    ],
)
async def test_probe_view_rejects_non_ascii_token(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    caplog: pytest.LogCaptureFixture,
    path: str,
) -> None:
    """A non-ASCII token is answered with 404 and leaves no error in the log.

    The view needs no authentication, so any client that reaches the HTTP
    port chooses the token text. secrets.compare_digest raises TypeError for
    a str holding a non-ASCII character; unhandled, that turned each such
    request into a 500 response and a logged traceback.
    """
    assert await async_setup_component(hass, "http", {})
    async_setup_probe_view(hass)
    client = await hass_client_no_auth()

    resp = await client.get(path)

    assert resp.status == HTTPStatus.NOT_FOUND
    errors = [r for r in caplog.records if r.levelno >= logging.ERROR]
    assert errors == []
