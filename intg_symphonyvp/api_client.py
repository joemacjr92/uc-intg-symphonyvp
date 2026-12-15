"""Shared HTTP and Server-Sent Events client for Symphony VP."""
import asyncio
import json
from collections.abc import AsyncIterator, Mapping
from typing import Any

import aiohttp

from intg_symphonyvp.config import build_base_url


class SymphonyApiError(RuntimeError):
    """Raised when Symphony VP returns an invalid or unsuccessful response."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class SymphonyApiClient:
    """Own the device's HTTP session and expose its documented API."""

    def __init__(self, host: str, port: int = 80, timeout: float = 10.0) -> None:
        if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
            raise ValueError("Symphony VP port must be between 1 and 65535")
        self.base_url = build_base_url(host, port)
        self._timeout = aiohttp.ClientTimeout(total=timeout)
        self._session: aiohttp.ClientSession | None = None
        self._lock = asyncio.Lock()

    async def open(self) -> None:
        async with self._lock:
            if self._session is None or self._session.closed:
                self._session = aiohttp.ClientSession(timeout=self._timeout)

    async def close(self) -> None:
        async with self._lock:
            if self._session and not self._session.closed:
                await self._session.close()
            self._session = None

    async def request(self, method: str, path: str, data: Mapping[str, Any] | None = None) -> Any:
        if not path.startswith("/api/") or ".." in path.split("/"):
            raise ValueError("Path must be a Symphony VP API endpoint")
        await self.open()
        assert self._session is not None
        try:
            async with self._session.request(method, self.base_url + path, json=data) as response:
                body = await response.text()
                try:
                    payload = json.loads(body) if body else {}
                except json.JSONDecodeError as err:
                    raise SymphonyApiError(
                        "Symphony VP returned invalid JSON", status_code=response.status
                    ) from err
                if response.status not in (200, 201, 202):
                    message = payload.get("error", body[:300]) if isinstance(payload, dict) else body[:300]
                    raise SymphonyApiError(
                        f"Symphony VP returned HTTP {response.status}: {message}",
                        status_code=response.status,
                    )
                return payload
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise SymphonyApiError(f"Unable to communicate with Symphony VP: {err}") from err

    async def get(self, path: str) -> Any:
        return await self.request("GET", path)

    async def live_status(self) -> AsyncIterator[dict[str, Any]]:
        """Yield complete status snapshots from the documented /api/live SSE feed."""
        await self.open()
        assert self._session is not None
        timeout = aiohttp.ClientTimeout(total=None, sock_connect=10, sock_read=10)
        try:
            async with self._session.get(
                self.base_url + "/api/live",
                headers={"Accept": "text/event-stream"},
                timeout=timeout,
            ) as response:
                if response.status != 200:
                    body = await response.text()
                    raise SymphonyApiError(
                        f"Symphony VP live feed returned HTTP {response.status}: {body[:300]}",
                        status_code=response.status,
                    )
                data_lines: list[str] = []
                async for raw_line in response.content:
                    line = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")
                    if not line:
                        if data_lines:
                            payload = json.loads("\n".join(data_lines))
                            if isinstance(payload, dict):
                                yield payload
                            data_lines.clear()
                    elif line.startswith("data:"):
                        data_lines.append(line[5:].lstrip())
                if data_lines:
                    payload = json.loads("\n".join(data_lines))
                    if isinstance(payload, dict):
                        yield payload
        except (aiohttp.ClientError, asyncio.TimeoutError, json.JSONDecodeError) as err:
            raise SymphonyApiError(f"Symphony VP live feed disconnected or returned invalid data: {err}") from err

    async def __aenter__(self) -> "SymphonyApiClient":
        await self.open()
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.close()
