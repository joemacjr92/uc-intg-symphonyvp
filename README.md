# Symphony VP — Unfolded Circle Integration

A native integration for monitoring and controlling [Symphony VP](https://github.com/alexscotti/symphonyvp) from an Unfolded Circle Remote.

> **Status:** Active development on `dev/framework-bootstrap`. Native sensor/control implementation is in place and automated tests passed at a prior checkpoint. Simulator and live-device validation remain outstanding for several write/action paths; see [Validation](docs/TESTING.md).

## Current native capabilities

- **20 curated sensors** — input presence/resolution/frame rate/EOTF/Dolby Vision/LLDV, output mode/signal/colorimetry, processing/engine state, frame and smoothed peak, average brightness, output gamut, picture/audio delay, and audio state/format/channels.
- **Profile selection** — select the active Symphony profile.
- **Everyday profile tuning** — Display Peak (discrete schema stops), Curve, Brightness, Dark Scene Boost, Mode, Fixed Source Peak, and Output Mode/Target Colour Space when supplied by the device schema.
- **Processor controls** — Processing, Look-ahead Unit, Look-ahead milliseconds, and Look-ahead frames when supplied by the schema.
- **Compare action** — invokes Symphony's temporary 30-second bypass endpoint.
- **Connection setup** — configurable HTTP port, defaulting to 80.

The complete Symphony schema remains cached internally; only curated everyday settings are exposed as native Remote controls. Controls honor schema `when` dependencies.

## Symphony VP API and telemetry

The integration targets Symphony VP's documented HTTP API:

- Base URL: `http://<host>:<port>/` (default port 80)
- `GET /api/status`, `GET /api/schema`, and `GET /api/settings` for connection and configuration state
- `GET /api/live` for the Server-Sent Events status stream
- `POST /api/active` and `PATCH /api/profiles/{id}` for profile selection and profile-setting changes
- `PATCH /api/processor` for processor settings
- `POST /api/compare` for temporary processing bypass

The upstream API documentation is maintained by the Symphony VP project: [docs/api.md](https://github.com/alexscotti/symphonyvp/blob/main/docs/api.md).

The API currently documents no authentication. Keep the device on a trusted LAN; do not expose its control API to the public internet.

## Validation status

Automated tests and source compilation passed in GitHub Actions run #19 (ID `49151239780`) for commit `986e38e6f615835ea41abe88176aef9e08ceb48a`. A README-only commit followed that run; re-run CI for the current branch head before treating the latest revision as CI-verified.

The following still require simulator/live-device confirmation: profile and tune writes, processor writes and conditional behavior, Compare, final Remote presentation, and custom-port reconnect behavior. See [docs/TESTING.md](docs/TESTING.md) for the checklist and [docs/DECISIONS.md](docs/DECISIONS.md) for project decisions.

## Web Control / Web View

Web Control is the next development phase after native entity validation. The architecture must first be checked against the current supported Unfolded Circle Web View contract; no browser/runtime assumptions should be made. See [docs/WEB_CONTROL.md](docs/WEB_CONTROL.md) and the ready-to-use [implementation prompt](docs/WEB_CONTROL_PROMPT.md).

## Development

- Python 3.11+
- `ucapi==0.8.0`
- `ucapi-framework==1.10.0`
- `aiohttp>=3.9.0,<4`

Run the automated checks from the repository root:

```bash
python -m pip install -r requirements.txt
python -m compileall -q intg_symphonyvp tests
python -m unittest discover -s tests -v
```

## Project boundaries

- This repository contains the Unfolded Circle integration only.
- The Symphony VP firmware/API repository is an external dependency and will not be modified here.
- `dev/framework-bootstrap` is the active implementation branch; `main` remains untouched unless explicitly authorized.
- Web View work follows native integration validation and must not regress native entities.
