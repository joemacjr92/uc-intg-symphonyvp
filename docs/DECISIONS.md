# Project Decisions

This file records the current product and engineering decisions for the Symphony VP Unfolded Circle integration. Update it when a decision changes; do not silently reinterpret an existing decision.

## Repository and branch boundaries

- The integration lives in `joemacjr92/uc-intg-symphonyvp`.
- `dev/framework-bootstrap` is the active implementation and validation branch.
- `main` remains a clean upstream/reference branch. Do not merge, rewrite, or otherwise change it without explicit approval.
- Documentation-only work belongs on the `docs` branch when that branch is explicitly being used. For the current implementation milestone, documentation accompanying the active implementation is committed to `dev/framework-bootstrap`.
- Do not open or merge an upstream PR, or modify the Symphony VP firmware/API repository, without an explicit plan and approval.

## Product scope and delivery order

1. Complete and validate native Unfolded Circle entities first.
2. After native functionality is stable, begin Web Control / Web View work.
3. Keep Web Control separate from the native entity layer and avoid delaying native-device validation for dashboard work.

The Web Control implementation must be based on the installed Unfolded Circle Web View capabilities and the Symphony VP API as they actually exist. Inspect the current framework, examples, and API documentation before choosing an implementation approach.

## Connection and API

- Configure a user-entered host/IP and HTTP port.
- Default HTTP port is `80`; allow a custom port from `1` through `65535`.
- Use the Symphony VP HTTP API documented by the Symphony VP project. Do not infer endpoints or payload shapes from UI behavior.
- The current API client uses one shared `aiohttp` session per device.
- Use `GET /api/live` Server-Sent Events for ongoing status telemetry. Do not replace it with frequent status polling.
- Load `/api/status`, `/api/schema`, and `/api/settings` during connection setup.
- The API currently documents no authentication. Keep access on a trusted LAN and do not expose control endpoints publicly.

## Native sensor decisions

- Keep the everyday sensor inventory curated rather than exposing every diagnostic metric.
- Current inventory: 20 sensors covering input presence/resolution/frame rate/EOTF/Dolby Vision/LLDV, output mode/signal/colorimetry, processing/engine state, frame and smoothed peak, average brightness, output gamut, picture/audio delay, and audio state/format/channels.
- Detailed diagnostic metrics such as lost-frame counters are not part of the default Remote sensor inventory.
- Picture Delay is sourced from `audio.picture_ms`; Audio Delay is sourced from `audio.delay_ms`.
- Sensor values are read from the latest status snapshot and updated from the live SSE stream.

## Native control decisions

- Expose the active profile selector and a Compare action.
- Compare invokes the documented temporary bypass endpoint for 30 seconds.
- Keep the normal remote profile controls curated: `display_peak`, `curve`, `brightness`, `dark_boost`, `mode`, `fixed_source_peak`, and `output_mode`, when those schema entries are available.
- Display Peak must use Symphony's discrete schema `stops`, not a continuous number slider.
- Respect schema `when` dependencies. A control that is inapplicable for the active mode/profile should be unavailable/hidden rather than presented as an active control.
- Expose the curated processor choices `processing`, `lookahead_unit`, `lookahead_ms`, and `lookahead` when the device schema supports them.
- Keep the full schema cached internally, but do not automatically expose every schema entry as a Remote entity.
- Do not add speculative controls or undocumented settings.

## Validation and reporting

Always distinguish these validation levels:
- **Implemented:** code exists.
- **Unit/CI tested:** automated tests and compilation pass.
- **Simulator tested:** behavior has been exercised through the Unfolded Circle simulator.
- **Live-device verified:** behavior has been confirmed against the user's Symphony VP and Remote.

A passing CI run does not prove API writes, conditional presentation, or button actions work on the live device. Do not claim live verification until the user confirms it.

At the latest recorded checkpoint, GitHub Actions run #19 (ID `49151239780`) passed compilation and the unit-test suite for commit `986e38e6f615835ea41abe88176aef9e08ceb48a`. The README-only commit `4d1a01247167956f7d01bc92ffa5991c876c395f` followed that run. Re-run CI after subsequent code/documentation changes before treating the current branch head as CI-verified.

## Open validation items

The following still require simulator and/or live-device confirmation:
- Profile selection and profile-setting writes.
- Processor setting writes through `PATCH /api/processor`.
- Processor entity current-option synchronization and conditional visibility.
- Compare action through `POST /api/compare`.
- Final curated entity layout and naming in the Remote UI.
- Custom-port setup and reconnection behavior on the target installation.
