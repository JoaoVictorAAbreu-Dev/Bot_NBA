from __future__ import annotations

from typing import Any

import aiohttp

from src.utils.errors import APIUnavailableError


class HttpClient:
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key
        self._session: aiohttp.ClientSession | None = None

    async def __aenter__(self) -> "HttpClient":
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=20)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self._session and not self._session.closed:
            await self._session.close()

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()

    async def get_json(self, url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=20)
            self._session = aiohttp.ClientSession(timeout=timeout)

        headers = {"Authorization": self._api_key}
        try:
            async with self._session.get(url, params=params, headers=headers) as response:
                if response.status >= 500:
                    raise APIUnavailableError("API fora do ar")

                payload = await response.json(content_type=None)

                if response.status >= 400:
                    message = payload.get("error") or payload.get("message") or "Falha ao consultar a API"
                    raise APIUnavailableError(message)

                return payload
        except aiohttp.ClientError as exc:
            raise APIUnavailableError("API fora do ar") from exc
