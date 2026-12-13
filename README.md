# Symphony VP — Unfolded Circle Integration

A native integration for monitoring and controlling [Symphony VP](https://github.com/alexscotti/symphonyvp) from an Unfolded Circle Remote.

> **Status:** Early development. The repository scaffold is in place; device communication and entities are not implemented yet.

## Planned capabilities

The first development phase focuses on native Remote entities:

- **Sensors** — HDMI input and output, processing/tone-mapping state, engine telemetry, and audio/picture delay.
- **Selects** — active profile and schema-defined choice settings.
- **Numbers** — schema-defined numeric profile settings, including their supported ranges and steps.

Web View dashboards are intentionally deferred until the native integration is stable.

## Symphony VP API

The integration targets Symphony VP's documented version 1 HTTP API:

- Base URL: `http://<host>/` (default HTTP port 80)
- `GET /api/info`, `/api/status`, `/api/settings`, and `/api/schema` for device and configuration state
- `GET /api/live` for the Server-Sent Events status stream
- `POST /api/active` and `PATCH /api/profiles/{id}` for profile selection and profile-setting changes

The API documentation is maintained by the Symphony VP project: [docs/api.md](https://github.com/alexscotti/symphonyvp/blob/main/docs/api.md).

The API currently documents no authentication. Keep the device on a trusted LAN; do not expose its control API to the public internet.

## Development

The project uses Python 3.11+ and the Unfolded Circle integration framework. See `pyproject.toml` and `requirements.txt` for dependencies.

Implementation will be added incrementally, with API parsing and entity behavior covered by tests before simulator validation.

## Project boundaries

- This repository contains the Unfolded Circle integration only.
- The Symphony VP firmware/API repository is an external dependency and will not be modified here.
- Web View support is a later milestone, separate from native sensors and controls.
