"""Connection probe for Symphony VP."""

import asyncio

import aiohttp

from intg_symphonyvp.config import DEFAULT_PORT, build_base_url


async def probe_symphonyvp(host: str, port: int = DEFAULT_PORT) -> str | None:
    """Check that the configured host and port expose the Symphony VP API.

    Returns None on success, otherwise a user-readable error message.
    """
    try:
        url = build_base_url(host, port) + "/api/info"
    except ValueError as err:
        return str(err)
    timeout = aiohttp.ClientTimeout(total=5)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    return f"Symphony VP returned HTTP {response.status}"
                payload = await response.json(content_type=None)
                if not isinstance(payload, dict) or "api_version" not in payload:
                    return "The endpoint did not return a valid Symphony VP API response (missing api_version)"
                version = payload["api_version"]
                if type(version) is not int or version != 1:
                    return f"Unsupported Symphony VP API version {version!r}; this integration requires API version 1"
                return None
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
        return "Could not connect to Symphony VP"
