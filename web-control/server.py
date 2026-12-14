#!/usr/bin/env python3
"""Disposable SymphonyVP SSE bridge + dashboard server."""
import asyncio, json, os
from pathlib import Path
from aiohttp import web, ClientSession, ClientTimeout

ROOT = Path(__file__).resolve().parent
SYMPHONY_URL = os.getenv('SYMPHONY_URL', 'http://10.0.0.56:19082').rstrip('/')
HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', '8091'))
RECONNECT_SECONDS = float(os.getenv('RECONNECT_SECONDS', '2'))

async def index(_):
    return web.FileResponse(ROOT / 'index.html')

async def static_file(request):
    name = request.match_info['name']
    if name not in ('styles.css', 'app.js'):
        raise web.HTTPNotFound()
    return web.FileResponse(ROOT / name)

async def live(request):
    response = web.StreamResponse(status=200, headers={
        'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache',
        'Connection': 'keep-alive', 'X-Accel-Buffering': 'no'
    })
    await response.prepare(request)
    session = request.app['session']
    try:
        while not request.transport.is_closing():
            try:
                timeout = ClientTimeout(total=None, sock_connect=8, sock_read=None)
                async with session.get(SYMPHONY_URL + '/api/live', timeout=timeout) as upstream:
                    if upstream.status != 200:
                        await response.write(('event: bridge\ndata: ' + json.dumps({'state':'upstream_error','status':upstream.status}) + '\n\n').encode())
                        await asyncio.sleep(RECONNECT_SECONDS)
                        continue
                    await response.write(b'event: bridge\ndata: {"state":"connected"}\n\n')
                    buffer = []
                    # StreamReader iteration yields complete lines. Iterating raw
                    # chunks can combine or split multiple SSE lines unpredictably.
                    async for raw_line in upstream.content:
                        line = raw_line.decode('utf-8', errors='replace').rstrip('\r\n')
                        if line == '':
                            if buffer:
                                payload = '\n'.join(buffer)
                                await response.write(('data: ' + payload + '\n\n').encode())
                                buffer.clear()
                        elif line.startswith('data:'):
                            buffer.append(line[5:].lstrip())
                        elif line.startswith(':'):
                            # Upstream heartbeat/comment; keep the downstream
                            # connection alive without treating it as telemetry.
                            await response.write(b': heartbeat\n\n')
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                try:
                    await response.write(('event: bridge\ndata: ' + json.dumps({'state':'reconnecting','error':str(exc)}) + '\n\n').encode())
                except (ConnectionResetError, RuntimeError):
                    break
                await asyncio.sleep(RECONNECT_SECONDS)
    except (ConnectionResetError, asyncio.CancelledError, RuntimeError):
        pass
    return response

async def on_startup(app):
    app['session'] = ClientSession(headers={'Accept':'text/event-stream'})
async def on_cleanup(app):
    await app['session'].close()

app = web.Application()
app.router.add_get('/', index)
app.router.add_get('/api/live', live)
app.router.add_get('/{name:styles.css|app.js}', static_file)
app.on_startup.append(on_startup)
app.on_cleanup.append(on_cleanup)

if __name__ == '__main__':
    print(f'SymphonyVP PoC dashboard: http://{HOST}:{PORT}/')
    print(f'Upstream SSE: {SYMPHONY_URL}/api/live')
    web.run_app(app, host=HOST, port=PORT)
