# Project Decisions

This file records the current product, repository, and engineering decisions for the Symphony VP Unfolded Circle integration. Update it when a decision changes; do not silently reinterpret an existing decision.

## Authoritative first-release plan

- The canonical hardening and `0.1.0` release checklist is [TESTING.md](TESTING.md).
- Treat that document as the source of truth for remaining work, priorities, regression tests, physical Remote validation, release engineering, and release gates.
- At the start of future work, read this file and `TESTING.md`, then inspect the live GitHub branch/commit state. Do not assume checkpoint SHAs below are still current.
- Update the plan as items are implemented or validated. Mark an item complete only with evidence and the exact commit/test scope; do not silently turn planned work into an implementation claim.

## Repository and branch boundaries

- Repository: `joemacjr92/uc-intg-symphonyvp`.
- `main` is the release target and contains the runtime integration.
- `feature-validation` is the active validation branch. Priority 1.1 offline-startup/schema-cache, Priority 1.2 concurrent-write, and Priority 1.3 connection-idempotence runtime changes remain ahead of `main`; see the current checkpoint below.
- `tests-and-docs` is the home for automated tests, CI/build workflows, engineering notes, and development documentation. It currently retains the test/docs work from the former exploration branch.
- `archive/feature-validation-pre-main-sync` preserves the former `feature-validation` head (`e131c4c)) from before it was synchronized to `main`.
- Do not move tests or development docs into `main` as part of routine work. The release plan proposes reconsidering this specifically for automated tests and CI; that branch-policy change is **not yet approved or implemented**. Preserve the current separation until an explicit decision is made.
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
- Use `GET /api/live` Server-Sent Events for ongoing telemetry. The release plan proposes a low-rate (approximately five-second) `/api/settings` refresh because profile/settings changes made directly on the processor are not present in the telemetry stream. This is a planned, narrowly scoped exception to the previous no-polling decision, not yet implemented.
- Keep SSE as the high-rate telemetry source; do not add a second independent long-lived Symphony API connection.
- Profile selection and profile-setting writes must use the documented API paths and payloads.
- Processor changes use `PATCH /api/processor`.
- Compare uses `POST /api/compare` with the documented 30-second duration.
- The API currently documents no authentication. Keep access on a trusted LAN; do not expose the processor API publicly.

## Native sensor decisions

- The current curated inventory is 31 sensors. See [README.md](../README.md) for the complete list.
- Include high-value signal metadata, output state, engine telemetry, detected picture geometry, and audio/timing information.
- Do not automatically expose every diagnostic metric available from the API.
- Missing optional values remain unknown; disconnected entities become unavailable.
- Values are sourced from the latest status snapshot and updated from the single shared live SSE stream. The release plan proposes rate-limiting noisy native entity updates to approximately one per second while preserving full-rate dashboard/in-memory updates; this is not yet implemented.

## Native control decisions

- Expose Active Profile and Compare.
- Compare is a temporary 30-second bypass and must not modify the saved profile.
- Curated profile keys: `display_peak`, `curve`, `brightness`, `dark_boost`, `mode`, `fixed_source_peak`, and `output_mode`, when the device schema supports them.
- Curated processor keys: `processing`, `lookahead_unit`, `lookahead_ms`, and `lookahead`, when represented as supported choice entries in the processor schema.
- Display Peak uses the discrete schema `stops`, not a continuous number slider.
- Respect schema `when` dependencies. A setting that does not apply to the active profile/mode must not remain actionable.
- Keep the complete schema cached internally, but do not expose every advanced setting as a Remote entity.
- Persist the last-known schema per device in its configuration so schema-derived entities can be registered while the processor is offline. Retain the cache across disconnects and refresh it after successful discovery. Priority 1.1 automated regression coverage passes on `tests-and-docs` commit `e9dc539879922409a5562d1fc2513530a26124de`; simulator and physical Remote validation remain outstanding.
- Do not add speculative controls or undocumented settings.
- Serialize profile writes per device with one `asyncio.Lock`. Increment/decrement operations hold it across the latest-value read, step calculation/rounding, validation, and API write. Absolute profile writes use the same lock so they cannot interleave with an adjustment. Report success only after the API response is validated; exceptions return failure and release the lock.

## Web View decisions

- Runtime dashboard assets live in `intg_symphonyvp/web_control/static/`; server implementation lives in `intg_symphonyvp/web_control/`.
- The old root `web-control/` directory is a standalone development prototype and is not the packaged runtime dashboard.
- The dashboard is read-only and is exposed through the native Web View entity only when the optional HTTP server starts successfully.
- Default dashboard HTTP port is `9990`; bind address defaults to `0.0.0.0`.
- Support explicit published URL override through `UC_SYMPHONY_WEBVIEW_URL`.
- The dashboard consumes in-memory state already received by the integration. It must not create another Symphony API session or poll the processor.
- Dashboard startup/configuration failure must not prevent native sensors and controls from initializing. Invalid optional Web View URL configuration should suppress only the Web View entity.
- The release plan adds an integration-level configurable dashboard port (default `9990`), shared across configured devices. Setup validates the numeric range only; the actual bind at runtime determines whether the port is available.
- The release plan adds SSE dashboard heartbeats so an idle but connected dashboard is not incorrectly shown as stale.

## Validation and reporting

Always distinguish:
- **Implemented:** code exists.
- **Unit/CI tested:** automated checks passed for the exact named commit.
- **Simulator tested:** behavior was exercised in the Unfolded Circle simulator.
- **Remote smoke tested:** initial test on a physical Remote succeeded for the specific functions named.
- **Live-device verified:** the specific behavior was confirmed against the user's Symphony VP and Remote.

Do not generalize a successful sensor/Web View smoke test into proof that every write path, control dependency, or failure mode is correct. Always name the tested commit and scope when reporting CI results.

## Current project checkpoint — 14 December 2026

- `main` remains at `bca18c93835ae10347004800aa4bdb09a85c8777`; no changes were made to it.
- `feature-validation` now contains Priority 1.1–1.3 runtime changes. Priority 1.2 write-lock commit: `6a0acbed15c176766cd2a52f5c871d4764634b3c`; tune command integration: `c5dd4ded02f650832585775ce828c5a97c28efe7`; profile-selection serialization: `3759c096e010dfac5901fe1b7fccf4a3ca99cc01`; Priority 1.3 connection lock: `b101fe2ae4e190e2a609afc883debee7540f06f4`.
- `tests-and-docs` contains matching runtime files, Priority 1.1 and 1.2 regression tests, and development documentation. Its current exact head and CI status are recorded in the latest implementation log and final checkpoint.
- `archive/feature-validation-pre-main-sync` remains the preserved pre-sync archive branch; no branch was force-updated.
- The project pins `ucapi-framework==1.10.0` and `ucapi==0.8.0`. The Priority 1.1 regression now exercises that framework's `async_add_configured_device()` flow, including entity registration from the cached schema while the processor is offline.
- GitHub Actions Tests run **#60** (ID `49310282853`) passed on the current `tests-and-docs` head `a40f61ef4cfce056d3f63c3718f982c401ad0a8c`: dependency installation, Python compilation, and the full unit-test suite passed. ARM64 Test Bundle run **#24** (ID `49310282827`) also passed on that exact commit, including PyInstaller build, bundle preparation, archive creation, and artifact upload.
- Priority 1.1 implementation and automated coverage are complete. Priority 1.2 implementation and focused regression tests have been added; CI status is pending. Simulator, physical Remote, and live-device validation remain **Not tested**.
- Initial physical Remote smoke test previously succeeded for several sensors and the Web View page. It does not validate the new offline-startup behavior.

## Open hardening and release items

See [TESTING.md](TESTING.md) for the authoritative prioritized checklist, regression tests, physical Remote test plan, cleanup, and release gate.


## Priority 1.2 write serialization

- A single per-device asynchronous lock serializes profile writes.
- Increment/decrement uses an atomic device method so the current value is read only after acquiring the lock, and the lock remains held through calculation, schema-step rounding, validation, and the HTTP write.
- Absolute profile writes and active-profile selection acquire the same lock, preventing them from racing with a read/modify/write adjustment.
- Success is returned only after a valid API response updates the cached settings. Exceptions preserve the existing logged failure behavior; lock release is guaranteed by `async with`.
- Regression tests cover five simultaneous +0.25 brightness increments (expected cumulative change +1.25) and a failed write followed by a successful retry.


## Priority 1.3 connection lifecycle

- The pinned framework is `ucapi-framework==1.10.0` (`v1.10.0`). Its `PollingDevice.connect()` checks whether `_poll_task` is active before awaiting `establish_connection()`, then creates the polling task after the await. It has no lock covering that interval, so simultaneous first-time calls can both pass the check and create duplicate polling/SSE tasks.
- Override `connect()` with a per-device `asyncio.Lock` held across `super().connect()`. This retains the framework's sequential idempotence behavior while serializing concurrent initial attempts.
- The lock is managed with `async with`, so failures and cancellation release it for subsequent attempts.
- Regression tests verify two concurrent calls produce one discovery sequence and one SSE stream, and that both a failed setup and a cancelled setup permit a later successful connection.
