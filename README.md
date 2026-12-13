# Symphony VP — Unfolded Circle Integration

A native integration for monitoring and controlling [Symphony VP](https://github.com/alexscotti/symphonyvp) from an Unfolded Circle Remote.

> **Status:** Active development. Native sensors, profile controls, processor controls, and the configurable HTTP port are implemented; live-device write validation is the next milestone.

## Planned capabilities

The first development phase focuses on native Remote entities:

- **Sensors** — a curated set of input/output format, Dolby Vision, processing, tone-mapping peak, output gamut, and picture/audio delay telemetry.
- **Profile controls** — active profile, Display Peak (using Symphony's discrete schema stops), Curve, Brightness, Dark Scene Boost, Dynamic/Static Mode, Fixed Source Peak, and Target Colour Space.
- **Processor controls** — Processing On/Bypass and Look-ahead mode/value, with conditional visibility based on the selected unit.
- **Action** — Compare, using Symphony's temporary 30-second bypass endpoint.
- Advanced schema entries remain available internally but are not automatically exposed on the remote.

Web View dashboards are intentionally deferred until the native integration is stable.

## Symphony VP API

The integration targets Symphony VP's documented version 1 HTTP API:

- Base URL: `http://<host>/` (default HTTP port 80)
- `GET /api/info`, `/api/status`, `/api/settings`, and `/api/schema` for device and configuration state
- `GET /api/live` for the Server-Sent Events status stream
- `POST /api/active` and `PATCH /api/profiles/{id}` for profile selection and profile-setting changes
- `PATCH /api/processor` for processor settings
- `POST /api/compare` for temporary processing bypass

The API documentation is maintained by the Symphony VP project: [docs/api.md](https://github.com/alexscotti/symphonyvp/blob/main/docs/api.md).

The API currently documents no authentication. Keep the device on a trusted LAN; do not expose its control API to the public internet.

## Development

The project uses Python 3.11+ and the Unfolded Circle integration framework. See `pyproject.toml` and `requirements.txt` for dependencies.

Implementation is added incrementally, with API parsing and entity behavior covered by tests before simulator and live-device validation.

## Project boundaries

- This repository contains the Unfolded Circle integration only.
- The Symphony VP firmware/API repository is an external dependency and will not be modified here.
- Web View support is a later milestone, separate from native sensors and controls.
