# Embedded Live Dashboard / Web View

The integration includes a packaged, read-only telemetry dashboard exposed through the Unfolded Circle Remote Web View entity.

## Runtime locations

- Server: `intg_symphonyvp/web_control/__init__.py`
- Packaged assets: `intg_symphonyvp/web_control/static/index.html`, `app.js`, and `styles.css`
- Remote entity: `intg_symphonyvp/webview.py`
- Device state and telemetry: the existing `SymphonyVPDevice` and its shared `/api/live` SSE connection

The earlier standalone root-level `web-control/` prototype has been removed. It was not the runtime server or the assets packaged into the Remote bundle.

## Architecture and behavior

1. The integration starts the optional embedded `aiohttp` dashboard server.
2. Each configured Symphony VP device is registered with the server by its integration identifier.
3. The integration advertises a Web View entity only if the dashboard server successfully starts.
4. The Remote opens a device-specific URL: `/<device_id>/`.
5. The dashboard receives an initial connection state and current status snapshot through its local `/api/live` SSE endpoint.
6. Subsequent snapshots are fanned out from the integration's existing in-memory state, which is already being updated by Symphony's single upstream SSE stream.

The dashboard does not open another connection to Symphony VP, does not poll `/api/status`, and does not issue control writes. It is read-only; use native Remote entities to change settings.

The two dashboard views are Compression Curve and Source vs. Screen. The page also presents live signal/processing metrics and curve markers. No histogram is included in this implementation.

## Network configuration

| Environment variable | Default | Description |
|---|---:|---|
| `UC_SYMPHONY_WEBVIEW_PORT` | `9990` | HTTP port for the embedded dashboard |
| `UC_SYMPHONY_WEBVIEW_BIND` | `0.0.0.0` | Local bind address |

The server binds to all interfaces by default. The integration resolves the advertised Web View URL automatically from its runtime environment:

- If `UC_CONFIG_HOME` is unset or begins with `/config`, it prefers `UC_INTEGRATION_INTERFACE`; if that is unavailable, it derives the source address selected by the route to the configured Symphony VP host.
- If `UC_CONFIG_HOME` is set to a non-empty path that does not begin with `/config`, it uses loopback (`127.0.0.1`).

This is internal host selection, not a user-facing URL setting. The setup form exposes the dashboard port but does not ask users to enter a Web View URL. The Remote must be able to reach the automatically selected address and port. The runtime retains `UC_SYMPHONY_WEBVIEW_URL` as an environment-only advanced override for exceptional deployments; it is not part of normal setup or the user-facing configuration instructions.

## Security and exposure

The embedded dashboard is an unauthenticated, read-only HTTP service. Its device-specific URL is a routing identifier, not an access-control mechanism. Anyone who can reach the dashboard listener and obtain or discover a device URL can retrieve its page, assets and live status stream.

The live stream exposes the complete status snapshot held by the integration, not only the subset rendered in the dashboard. Treat that data as processor telemetry that may reveal input/output signal details and tone-mapping measurements.

The default bind address, `0.0.0.0`, listens on all IPv4 interfaces. Keep the dashboard on a trusted network and do not directly port-forward it or publish it to the internet. Where the Remote does not need to connect over a network interface, the existing `UC_SYMPHONY_WEBVIEW_BIND` setting can restrict the listener to a specific interface address. Binding to `127.0.0.1` limits access to the integration host itself and will prevent a separate Remote from reaching it unless a suitable local proxy is provided.

The dashboard currently has no authentication or write endpoints. If write functionality or access from outside a trusted LAN is introduced, add an explicit authentication and network-access design before exposing it more broadly. TLS by itself does not provide access control.

## Resilience and isolation

- Dashboard startup is optional. A bind/startup failure is logged and must not prevent native integration initialization.
- Web View entities are not advertised if the server did not start.
- Device URLs are identifier-specific, so multiple configured processors remain separated.
- Unregistering a device closes its dashboard SSE subscribers.
- Dashboard clients receive bounded queues; slow clients should not cause unbounded memory growth.
- The dashboard consumes the device state already held by the integration.

## Existing automated coverage

`tests/test_web_control.py` covers:

- Device-specific dashboard and static asset routing.
- 404 behavior for unknown device IDs.
- Initial bridge state and status snapshot on the dashboard SSE endpoint.
- Automatic host selection through `UC_INTEGRATION_INTERFACE`.
- Route-derived host fallback when no integration interface is supplied.
- Loopback selection for a custom non-`/config` `UC_CONFIG_HOME`.
- Environment-only explicit URL override (advanced fallback).

The test suite does not replace Remote validation.

## Release validation

Before release:

- Confirm the server starts on default and custom port/bind settings.
- Confirm startup failure leaves native sensors and controls operational.
- Confirm the Remote can reach the URL in local and external deployments.
- Confirm multiple devices open the correct dashboard.
- Confirm the page updates from the shared stream after status changes and disconnect/reconnect.
- Confirm the ARM64 archive contains all three static assets at the expected package path.
- Confirm the dashboard remains read-only and does not create another upstream Symphony connection.


---

## v0.1.1 release checkpoint — 14 December 2026

The dashboard implementation described above is included in the published v0.1.1 package. The release source is `main` commit `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`.

Release ARM64 Package workflow #6 (run ID `49425687673`) passed the ARM64 executable build, Remote bundle validation, archive layout checks, and SHA-256 generation/upload. The published Release includes the package archive and checksum. The workflow's successful packaging checks establish that the dashboard assets were packaged and validated; they do not establish a new physical Remote launch or multi-device live-network test after v0.1.1 publication.

The current development suite contains 83 tests. Tests workflow #330 (run ID `49416233814`) passed compilation and all tests on exact test/docs commit `b9589097382d06e3ecfe13bad3291f6f4beda349`. Keep dashboard test coverage on `tests-and-docs`, and preserve the byte-identical runtime mirror policy.
