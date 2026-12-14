# Project Decisions

This file records the current product, repository, and engineering decisions for the Symphony VP Unfolded Circle integration. Update it when a decision changes; do not silently reinterpret an existing decision.

## Repository and branch boundaries

- Repository: `joemacjr92/uc-intg-symphonyvp`.
- `main` is the release target and contains the runtime integration.
- `feature-validation` is currently an exact pointer match to `main` at `bca18c93835ae10347004800aa4bdb09a85c8777`.
- `tests-and-docs` is the home for automated tests, CI/build workflows, engineering notes, and development documentation. It currently retains the test/docs work from the former exploration branch.
- `archive/feature-validation-pre-main-sync` preserves the former `feature-validation` head (`e131c4c)) from before it was synchronized to `main`.
- Do not move tests or development docs into `main` as part of routine work. Release-facing documentation can be synchronized deliberately as part of release preparation.
- Never force-update or replace a branch without preserving its previous head and confirming the target SHA.
- Do not open an upstream PR or modify the external Symphony VP firmware/API repository without an explicit plan and approval.

## Product scope and current implementation

The current release candidate includes:

1. 31 native status sensors.
2. Active Profile selection and the Compare (30-second bypass) action.
3. Curated schema-driven profile tuning.
4. Curated schema-driven processor selects.
5. A shared API client and live SSE status stream.
6. An embedded read-only Live Dashboard exposed as a Remote Web View entity.
7. Configurable Symphony API port (default 80).

This is a first-release scope, not a claim that every entity/action has completed exhaustive live validation.

## Connection and API

- Accept a user-entered host/IP and HTTP port.
- Default Symphony API port is `80`; custom ports from `1` through `65535` are supported.
- Use only documented Symphony VP HTTP API endpoints and schema-valid values.
- Use one shared `aiohttp` session per device.
- Load `/api/status`, `/api/schema`, and `/api/settings` during connection setup; setup probe uses documented `/api/info`.
- Use `GET /api/live` Server-Sent Events for ongoing telemetry. Do not add frequent polling or a second independent long-lived Symphony API connection.
- Profile selection and profile-setting writes must use the documented API paths and payloads.
- Processor changes use `PATCH /api/processor`.
- Compare uses `POST /api/compare` with the documented 30-second duration.
- The API currently documents no authentication. Keep access on a trusted LAN; do not expose the processor API publicly.

## Native sensor decisions

- The current curated inventory is 31 sensors. See [README.md](../README.md) for the complete list.
- Include high-value signal metadata, output state, engine telemetry, detected picture geometry, and audio/timing information.
- Do not automatically expose every diagnostic metric available from the API.
- Missing optional values remain unknown; disconnected entities become unavailable.
- Values are sourced from the latest status snapshot and updated from the single shared live SSE stream.

## Native control decisions

- Expose Active Profile and Compare.
- Compare is a temporary 30-second bypass and must not modify the saved profile.
- Curated profile keys: `display_peak`, `curve`, `brightness`, `dark_boost`, `mode`, `fixed_source_peak`, and `output_mode`, when the device schema supports them.
- Curated processor keys: `processing`, `lookahead_unit`, `lookahead_ms`, and `lookahead`, when represented as supported choice entries in the processor schema.
- Display Peak uses the discrete schema `stops`, not a continuous number slider.
- Respect schema `when` dependencies. A setting that does not apply to the active profile/mode must not remain actionable.
- Keep the complete schema cached internally, but do not expose every advanced setting as a Remote entity.
- Do not add speculative controls or undocumented settings.

## Web View decisions

- Runtime dashboard assets live in `intg_symphonyvp/web_control/static/`; server implementation lives in `intg_symphonyvp/web_control/`.
- The old root `web-control/` directory is a standalone development prototype and is not the packaged runtime dashboard.
- The dashboard is read-only and is exposed through the native Web View entity only when the optional HTTP server starts successfully.
- Default dashboard HTTP port is `9990`; bind address defaults to `0.0.0.0`.
- Support explicit published URL override through `UC_SYMPHONY_WEBVIEW_URL`.
- The dashboard consumes in-memory state already received by the integration. It must not create another Symphony API session or poll the processor.
- Dashboard startup failure must not prevent native sensors and controls from initializing.

## Validation and reporting

Always distinguish:
- **Implemented:** code exists.
- **Unit/CI tested:** automated checks passed for the exact named commit.
- **Simulator tested:** behavior was exercised in the Unfolded Circle simulator.
- **Remote smoke tested:** initial test on a physical Remote succeeded for the specific functions named.
- **Live-device verified:** the specific behavior was confirmed against the user's Symphony VP and Remote.

Do not generalize a successful sensor/Web View smoke test into proof that every write path, control dependency, or failure mode is correct. Always name the tested commit and scope when reporting CI results.

## Current project checkpoint — 14 December 2026

- `main` and `feature-validation` both point to `bca18c93835ae10347004800aa4bdb09a85c8777`.
- `tests-and-docs` and `archive/feature-validation-pre-main-sync` both point to `e131c4c4b1cfb40ca1dff628cf3439176c137c63` before this documentation refresh.
- GitHub Actions Tests run #38 (ID `49222666334`) passed on `dev/framework-bootstrap`, commit `e0cf48dc0416d11d4e454b73b21966d9a77fa312`, including the Priority 1 telemetry sensor tests.
- The successful run is evidence for that tested commit; it is not a CI result for the current `main` SHA.
- Initial Remote smoke test succeeded for several sensors and the Web View page. Exhaustive validation remains outstanding.

## Open hardening and release items

See [TESTING.md](TESTING.md). Priority items are current-branch test/CI alignment, API error and reconnect handling, setup validation, sensor inventory/optional-field behavior, profile and processor write paths, Compare, Web View packaging/networking, ARM64 bundle inspection, and clean installation/restart verification.
