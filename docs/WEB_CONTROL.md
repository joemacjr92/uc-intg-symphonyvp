# Symphony VP Web Control

The standalone proof of concept remains in `web-control/`. The integration also includes a packaged, embedded read-only dashboard at `intg_symphonyvp/web_control/static/`; the embedded server serves one dashboard URL per configured Symphony VP device.

## Embedded deployment

- HTTP server port: `UC_SYMPHONY_WEBVIEW_PORT` (default `8091`).
- Bind address: `UC_SYMPHONY_WEBVIEW_BIND` (default `0.0.0.0`).
- Published base URL override: `UC_SYMPHONY_WEBVIEW_URL` (for Docker port mappings, reverse proxies, or a known reachable address).
- On a local Remote installation, the Web View URL uses loopback.
- On an external installation, the integration uses `UC_INTEGRATION_INTERFACE` when configured, otherwise it selects the local route toward the Remote. IPv6 addresses are bracketed.
- The dashboard consumes the integration's in-memory device state. It does not open another connection to Symphony VP.

The Web View is advertised only after the embedded server has started. If the optional HTTP server fails to bind, native sensors and tune entities continue to initialize normally.

The embedded page is read-only in this phase. It exposes the existing Compression Curve and Source vs. Screen views, metrics, markers, and live status. No histogram is included.

## Validation still required

Automated tests cover HTTP asset routing, per-device URL routing, initial SSE state, and URL override. Validate the packaged integration on a Remote and an external deployment, including a second configured processor, before treating Web View support as release-ready.
