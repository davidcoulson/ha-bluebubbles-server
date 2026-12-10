"""Small client for the BlueBubbles Server REST API (v1)."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

HTTP_OK = 200
HTTP_UNAUTHORIZED = 401

# shortcut: the client lives in the integration, not a PyPI library;
# split it out if this goes to the Marketplace.


class BlueBubblesError(Exception):
    """Any error talking to the server."""


class BlueBubblesConnectionError(BlueBubblesError):
    """The server could not be reached."""


class BlueBubblesAuthError(BlueBubblesError):
    """The password was refused."""


class BlueBubblesClient:
    """Read-only calls to one BlueBubbles server."""

    def __init__(self, url: str, password: str, session: aiohttp.ClientSession) -> None:
        """Set up with the server URL (http://host:port) and its password."""
        self._url = url.rstrip("/")
        self._password = password
        self._session = session

    async def _get(self, path: str) -> Any:
        try:
            async with asyncio.timeout(10):
                resp = await self._session.get(
                    f"{self._url}/api/v1/{path}", params={"password": self._password}
                )
                if resp.status == HTTP_UNAUTHORIZED:
                    msg = "The server refused the password"
                    raise BlueBubblesAuthError(msg)
                resp.raise_for_status()
                body = await resp.json(content_type=None)
        except BlueBubblesError:
            raise
        except (TimeoutError, aiohttp.ClientError, ValueError) as err:
            msg = f"{type(err).__name__} calling {path}"
            raise BlueBubblesConnectionError(msg) from err
        if not isinstance(body, dict) or body.get("status") != HTTP_OK:
            msg = f"Unexpected reply from {path}"
            raise BlueBubblesConnectionError(msg)
        return body.get("data")

    async def server_info(self) -> dict[str, Any]:
        """Read computer_id, versions, detected_imessage, private_api and more."""
        return await self._get("server/info") or {}

    async def totals(self) -> dict[str, Any]:
        """Message, chat, handle and attachment counts."""
        return await self._get("server/statistics/totals") or {}

    async def update_check(self) -> dict[str, Any]:
        """Whether a newer BlueBubbles Server release is available."""
        return await self._get("server/update/check") or {}
