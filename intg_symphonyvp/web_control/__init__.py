"""Embedded read-only Web Control server for Symphony VP telemetry."""
import asyncio
import json
import logging
import os
import socket
from pathlib import Path
from urllib.parse import urlsplit

from aiohttp import web

_LOG = logging.getLogger(__name__)
DEFAULT_WEB_PORT = 9990
STATIC_DIR = Path(__file__).parent / "static"


def webview_base_url(remote_address: str, port: int | None = None) -> str:
    """Resolve a URL reachable by the Remote, with an explicit deployment override."""
    override = os.getenv("UC_SYMPHONY_WEBVIEW_URL", "").strip()
    if override:
        parsed = urlsplit(override)
        if (parsed.scheme not in ("http", "https") or not parsed.hostname
                or parsed.username is not None or parsed.password is not None):
            raise ValueError("UC_SYMPHONY_WEBVIEW_URL must be an HTTP(S) URL without credentials")
        return override.rstrip("/")
    if port is None:
        port = web_control_server.port
    host = "127.0.0.1"
    config_home = os.getenv("UC_CONFIG_HOME", "")
    if not config_home or config_home.startswith("/config"):
        host = os.getenv("UC_INTEGRATION_INTERFACE", "").strip().strip("[]")
        if host in ("", "0.0.0.0", "::"):
            try:
                family = socket.AF_INET6 if ":" in remote_address else socket.AF_INET
                with socket.socket(family, socket.SOCK_DGRAM) as route:
                    route.connect((remote_address, 80))
                    host = route.getsockname()[0]
            except OSError:
                host = socket.gethostname()
                _LOG.warning("Could not determine integration LAN address; using %s. "
                             "Set UC_SYMPHONY_WEBVIEW_URL if needed.", host)
    if ":" in host:
        host = f"[{host}]"
    return f"http://{host}:{port}"


class WebControlServer:
    """Serve packaged dashboard assets and fan out each device's existing live state."""

    def __init__(self) -> None:
        self._devices = {}
        self._runner = None
        self._site = None
        self._queues: dict[str, set[asyncio.Queue]] = {}
        self._port: int | None = None

    @property
    def is_running(self) -> bool:
        return self._site is not None

    @property
    def port(self) -> int:
        """Return the port selected for the current integration process."""
        if self._port is not None:
            return self._port
        return int(os.getenv("UC_SYMPHONY_WEBVIEW_PORT", str(DEFAULT_WEB_PORT)))

    def configure_port(self, port: int) -> None:
        """Set the resolved integration-level listener port before startup."""
        if self.is_running:
            raise RuntimeError("Cannot change the Web Control port while the server is running")
        if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
            raise ValueError("Dashboard HTTP port must be an integer between 1 and 65535")
        self._port = port

    def register_device(self, device) -> None:
        self._devices[device.identifier] = device

    def unregister_device(self, device) -> None:
        self._devices.pop(device.identifier, None)
        for queue in self._queues.pop(device.identifier, set()):
            # A subscriber queue may already contain telemetry. Discard stale
            # snapshots so the close sentinel is always delivered immediately.
            while True:
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    break
            queue.put_nowait(None)

    def publish(self, device) -> None:
        """Fan out a snapshot already received by the integration's single SSE client."""
        queues = self._queues.get(device.identifier, ())
        if not queues:
            return
        payload = {"status": device.status, "connected": device.is_connected}
        for queue in tuple(queues):
            if queue.full():
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                queue.put_nowait(payload)
            except asyncio.QueueFull:
                pass

    def _application(self) -> web.Application:
        app = web.Application()
        app.router.add_get("/{device_id}/", self._index)
        app.router.add_get("/{device_id}/styles.css", self._asset)
        app.router.add_get("/{device_id}/app.js", self._asset)
        app.router.add_get("/{device_id}/api/live", self._live)
        return app

    async def _index(self, request: web.Request) -> web.StreamResponse:
        if request.match_info["device_id"] not in self._devices:
            raise web.HTTPNotFound()
        return web.FileResponse(STATIC_DIR / "index.html")

    async def _asset(self, request: web.Request) -> web.StreamResponse:
        if request.match_info["device_id"] not in self._devices:
            raise web.HTTPNotFound()
        filename = request.path.rsplit("/", 1)[-1]
        if filename not in ("styles.css", "app.js"):
            raise web.HTTPNotFound()
        return web.FileResponse(STATIC_DIR / filename)

    async def _live(self, request: web.Request) -> web.StreamResponse:
        device_id = request.match_info["device_id"]
        device = self._devices.get(device_id)
        if device is None:
            raise web.HTTPNotFound()
        response = web.StreamResponse(headers={
            "Content-Type": "text/event-stream",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        })
        await response.prepare(request)
        # Device removal may run while response.prepare() yields. Do not create
        # a subscriber for a device that was unregistered during that await.
        if self._devices.get(device_id) is not device:
            await response.write_eof()
            return response
        queue: asyncio.Queue = asyncio.Queue(maxsize=2)
        self._queues.setdefault(device_id, set()).add(queue)
        try:
            await response.write(
                f"event: bridge\ndata: {json.dumps({'state': 'connected' if device.is_connected else 'disconnected'})}\n\n".encode()
            )
            if device.status is not None:
                await response.write(f"data: {json.dumps(device.status, separators=(',', ':'))}\n\n".encode())
            while True:
                try:
                    payload = await asyncio.wait_for(queue.get(), timeout=2.0)
                except asyncio.TimeoutError:
                    await response.write(b"event: heartbeat\ndata: {}\n\n")
                    continue
                if payload is None:
                    break
                await response.write(
                    f"event: bridge\ndata: {json.dumps({'state': 'connected' if payload['connected'] else 'disconnected'})}\n\n".encode()
                )
                if payload["status"] is not None:
                    await response.write(
                        f"data: {json.dumps(payload['status'], separators=(',', ':'))}\n\n".encode()
                    )
        except (ConnectionResetError, asyncio.CancelledError, OSError):
            pass
        finally:
            self._queues.get(device_id, set()).discard(queue)
        return response

    async def start(self) -> None:
        """Start the optional HTTP service without retaining partial startup state."""
        if self.is_running:
            return
        host = os.getenv("UC_SYMPHONY_WEBVIEW_BIND", "0.0.0.0")
        port = self.port
        self._runner = web.AppRunner(self._application(), access_log=None)
        try:
            await self._runner.setup()
            self._site = web.TCPSite(self._runner, host, port)
            await self._site.start()
        except Exception:
            # Startup is transactional: setup and bind failures must leave the
            # optional service fully stopped so native integration startup and a
            # later explicit retry are both safe.
            runner = self._runner
            self._runner = self._site = None
            if runner is not None:
                try:
                    await runner.cleanup()
                except Exception:
                    _LOG.exception("Unable to clean up failed Web Control startup")
            raise
        _LOG.info("Symphony VP Web Control listening on %s:%d", host, port)

    async def stop(self) -> None:
        if self._runner:
            await self._runner.cleanup()
        self._runner = self._site = None
        for queues in self._queues.values():
            for queue in queues:
                try:
                    queue.put_nowait(None)
                except asyncio.QueueFull:
                    pass


web_control_server = WebControlServer()
