# Current decision checkpoint — v0.3.3 promotion (18 December 2026)

This checkpoint supersedes the earlier release baseline and next-version statements below.

## Version and branch baseline

- Latest published release: **v0.3.2**.
- main: e4aa902715b456c0e6e8e9e2a422ac352887bc5f.
- feature-validation: c2aacb7936a22aa10af5a6b21fe2f9adc2c0d4fd.
- tests-and-docs: documentation-only checkpoint updates follow validated runtime/test baseline 7b16d8c810b80272383a564bcb03c2d4e1a6d5c3.
- The user approved setting driver.json and pyproject.toml to **0.3.3** on feature-validation; both are verified at that version.
- The three fixes under consideration are documented in Engineering Follow-up and commit [af7f514](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/af7f514b7c3cf4248b6ed1d0f47c6215235f5edd).

## Validation decision

The user has chosen to defer live Symphony VP SSE cadence/heartbeat checks, Compare freshness checks, and physical Remote smoke testing for these fixes. These are explicitly **not validated**, not passed. Automated Tests workflow [#50420681078](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/50420681078) passed compilation and 127 tests on tests-and-docs commit 7b16d8c810b80272383a564bcb03c2d4e1a6d5c3. This CI result is not a substitute for the deferred live/physical checks.

## Promotion decision and guardrails

Prepare a separate promotion candidate based on main, carrying exactly:
- intg_symphonyvp/device.py
- intg_symphonyvp/tune.py
- intg_symphonyvp/web_control/__init__.py
- driver.json = 0.3.3
- pyproject.toml = 0.3.3

Do not merge divergent branches or include tests/docs/README/OSD/workflow changes. Preserve the production release workflow on main. Draft promotion review [PR #14](https://github.com/joemacjr92/uc-intg-symphonyvp/pull/14) is open from release/v0.3.3-runtime-promotion; its five-file diff is verified. No PR workflow run or status checks were returned. Merging, ARM64 workflow dispatch, tagging, and publishing each require explicit approval. Native OSD visual validation remains a separate validation item.

---

# Project decisions and current release baseline

**Recorded:** 16 December 2026  
**Published release:** v0.2.0  
**Next release:** Dashboard overlay feature; version to be confirmed before metadata changes.

## Current repository state

| Branch | HEAD | Purpose |
|---|---|---|
| `main` | `ca7649dde979bbf155d84f3103afe02e88f8d3a4` | Published v0.2.0 runtime and production ARM64 release workflow |
| `feature-validation` | `dd6be423e18b1cdc9933602b06fb66a8f149d8d1` | Active runtime development; contains Dashboard overlay commands |
| `tests-and-docs` | Current documentation branch HEAD (recheck live); validated runtime/test baseline: `f1fb2555be1eb5dcb6b6660ae537c8e1d19e5b6b` | Authoritative tests, CI, docs and runtime mirror |

All 17 runtime files are byte-identical between `feature-validation` and `tests-and-docs`. Only `intg_symphonyvp/device.py` and `intg_symphonyvp/remote.py` differ between `feature-validation` and `main`; these differences are the intended Dashboard overlay feature. Branch histories are intentionally divergent. Do not merge/reset/rebase to force identical history.

## Accepted Dashboard overlay decisions

Symphony VP v0.9.4 API:
- `POST /api/menu/open` with `{"page":"dashboard"}` opens the native on-screen Dashboard overlay.
- `POST /api/menu/close` closes it.

Integration exposure:
- Add exactly two explicit simple commands to the existing OSD Remote: `DASHBOARD_OPEN` and `DASHBOARD_CLOSE`.
- Reuse the existing shared device/API layer and Remote entity.
- Do not add a new Remote entity, Button entity, OSD state sensor, or separate Dashboard entity.
- Do not add visible controls to the existing two-page OSD Remote UI; commands remain available as simple commands for Activity/command use.
- Keep open and close separate; no toggle.
- Preserve the existing nine OSD commands, physical mappings, Activities, and accepted two-page layout.

Implementation is complete on `feature-validation` and mirrored byte-for-byte to `tests-and-docs`. See [HANDOFF.md](HANDOFF.md) and [NATIVE_OSD_MENU.md](NATIVE_OSD_MENU.md).

## Validation evidence and boundaries

- Symphony integration Tests workflow #49859303879 passed on `tests-and-docs` HEAD `f1fb2555be1eb5dcb6b6660ae537c8e1d19e5b6b`: 111 tests, dependency install and compilation.
- UC Simulator multi-Remote regression test is on `joemacjr92/uc-simulator` `tests-and-docs` at `1510f0cbddad5d73ae042090dc673d6fbfe5b0ba`; CI #49874674897 passed 60 tests and syntax validation.
- User confirmed the Dashboard buttons appeared and worked in the simulator with two registered test devices.
- This does not establish physical Remote/live-device validation or ARM64 package validation. Keep those evidence categories separate.

## Release decisions and guardrails

- Current published production baseline is v0.2.0 on `main`; do not alter its tag or published release.
- Next release version is not yet confirmed. A minor increment (likely v0.3.0) is a candidate because the Dashboard overlay commands add user-facing functionality; confirm before changing metadata.
- Runtime changes belong on `feature-validation`, mirrored byte-for-byte to `tests-and-docs`.
- Tests, CI and engineering documentation belong on `tests-and-docs`.
- `main` remains the production release target and must retain `.github/workflows/release-arm64.yml`.
- Promote runtime-only changes to `main` through the established PR/review process. Never merge `tests-and-docs` wholesale into `main`.
- No merge, tag, publication, force-push, reset, rebase, branch deletion or manual ARM64 workflow dispatch without explicit user approval.
- The production release workflow validates version metadata, checks out tests from `tests-and-docs`, runs tests, builds the ARM64 package and generates a SHA-256 checksum. A tag push uploads a workflow artifact; publishing the GitHub Release triggers a separate run to attach the archive and checksum assets. Verify both events and final assets.

## Next task

Prepare the next release from the Dashboard overlay implementation. Start with a fresh read-only audit of live branches, exact diffs, release metadata and workflow behavior; confirm the target version; then follow [HANDOFF.md](HANDOFF.md) and [TESTING.md](TESTING.md). Do not create the tag or publish the release until the user explicitly approves those actions.

---


## Next planned initiative — Native OSD Menu and Navigation

**Status:** Remote design agreed; API verification and runtime implementation not yet started.

The Remote entity design is agreed. The next development task is to verify the remaining Symphony VP API details, then implement and validate the Remote. The command inventory, Activity behavior, API safeguards, phases, and acceptance criteria are maintained in [NATIVE_OSD_MENU.md](NATIVE_OSD_MENU.md).

Current design constraints recorded from the supplied API description:

- API operations: `GET /api/menu`, `POST /api/menu/open`, `POST /api/menu/close`, `POST /api/menu/key`, and `GET /api/events`.
- Supported navigation key values supplied: `up`, `down`, `left`, `right`, `ok`, `back`, `menu`.
- `used: true` indicates the menu handled the key; HTTP 409 indicates the menu is closed.
- HTTP 503 is an ambiguous outcome. Never blindly retry or send the same key to another device; first verify the outcome/state.
- The menu-state field description was truncated after `delay` and `output`. Complete field definitions and event transport/schema must be verified, not inferred.
- Use exactly one first-class Remote entity; no menu sensor or separate menu button entities. Provide a dedicated OSD UI page and Activity-addressable simple commands.
- Reuse the existing configurable HTTP port (default 80) and shared API-client patterns. Do not disrupt the existing `/api/live` telemetry path.

This is a planning priority, not a commitment to a particular UI, entity model, or implementation. No runtime code changes are authorized merely by adding this handoff.

---

## Authoritative first-release plan

- [TESTING.md](TESTING.md) is the historical first-release hardening and validation record. Its final current-baseline section governs the present test ownership and validation process; historical 0.1.0 checklist items are not current release gates.
- At the start of future work, read this file and `TESTING.md`, then inspect the live GitHub branch/commit state. Do not assume checkpoint SHAs below are still current.
- Update the plan as items are implemented or validated. Mark an item complete only with evidence and the exact commit/test scope; do not silently turn planned work into an implementation claim.

## Repository and branch boundaries

- Repository: `joemacjr92/uc-intg-symphonyvp`.
- `main` is the release target and contains the runtime integration.
- `feature-validation` is the active runtime implementation/validation branch. Runtime changes are developed there and mirrored byte-for-byte to `tests-and-docs`; `main` is the release target.
- `tests-and-docs` is the home for automated tests, CI/build workflows, engineering notes, and development documentation. It currently retains the test/docs work from the former exploration branch.
- `archive/feature-validation-pre-main-sync` preserves the former `feature-validation` head (`e131c4c`) from before it was synchronized to `main`.
- Automated tests and the Tests CI workflow are **not** present on `main` or `feature-validation`. They live exclusively on `tests-and-docs`. The release workflow on `main` checks out that branch to run the authoritative suite. Do not merge its divergent history wholesale into either runtime branch.
- Never force-update or replace a branch without preserving its previous head and confirming the target SHA.
- Do not open an upstream PR or modify the external Symphony VP firmware/API repository without an explicit plan and approval.

## Product scope and current implementation

The current release candidate includes:

1. 31 native status sensors.
2. Active Profile selection and a Compare action that starts the temporary 30-second processing bypass.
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
- Use `GET /api/live` Server-Sent Events as the high-rate telemetry source.
- Run a separate low-rate `GET /api/settings` refresh every approximately five seconds while the device is live. `/api/live` does not carry profile/settings changes made directly on the processor, so this is a narrow exception to the no-frequent-polling decision. It uses the existing shared API client/session; it does not create a second long-lived connection.
- Settings refreshes run sequentially (no overlapping requests), serialize with control writes, publish only changed settings, retain last-known-good settings on transient errors, and are cancelled when the device goes offline or disconnects. Refresh failures are logged; the live device remains available using cached settings.
- Profile selection and profile-setting writes must use the documented API paths and payloads.
- Processor changes use `PATCH /api/processor`.
- The current Compare action sends `POST /api/compare` with `seconds: 30`. It starts the temporary bypass; the UC action does not currently stop it early or toggle its behavior.
- The API currently documents no authentication. Keep access on a trusted LAN; do not expose the processor API publicly.

## Native sensor decisions

- The current curated inventory is 31 sensors. See [README.md](../README.md) for the complete list.
- Include high-value signal metadata, output state, engine telemetry, detected picture geometry, and audio/timing information.
- Do not automatically expose every diagnostic metric available from the API.
- Missing optional values remain unknown; disconnected entities become unavailable.
- Values are sourced from the latest status snapshot and updated from the single shared live SSE stream.
- Routine native entity refreshes are coalesced to approximately one per second. Changes to the complete input/output status sections, processing mode, or engine-running state publish immediately, including successive transitions inside the interval. Each native refresh reads the latest complete status snapshot.
- Telemetry ingestion, cached in-memory status, and dashboard fanout remain full-rate; native update coalescing does not throttle or pause the Symphony SSE consumer.

## Native control decisions

- Expose Active Profile and Compare.
- Compare is a temporary 30-second bypass and must not modify the saved profile.
- Curated profile keys: `display_peak`, `curve`, `brightness`, `dark_boost`, `mode`, `fixed_source_peak`, and `output_mode`, when the device schema supports them.
- Curated processor keys: `processing`, `lookahead_unit`, `lookahead_ms`, and `lookahead`, when represented as supported choice entries in the processor schema.
- Display Peak is exposed as a Number entity rather than a Select entity. Its Remote range and step come directly from the connected Symphony VP schema (currently 20–4000 nits, one-nit steps); suggested `stops` do not replace the schema's writable min/max/step.
- Display Peak prefers the stepper presentation because its 10,001 positions are better suited to precise entry. The UC Number entity supports a slider presentation too: users can override `display_mode`, and activity slider widgets can bind to the same `value` feature.
- Respect schema `when` dependencies. A setting that does not apply to the active profile/mode must not remain actionable.
- Keep the complete schema cached internally, but do not expose every advanced setting as a Remote entity.
- Persist the last-known schema per device in its configuration so schema-derived entities can be registered while the processor is offline. Retain the cache across disconnects and refresh it after successful discovery. Priority 1.1 automated regression coverage passes on `tests-and-docs` commit `e9dc539879922409a5562d1fc2513530a26124de`; simulator and physical Remote validation remain outstanding.
- Do not add speculative controls or undocumented settings.
- Serialize profile writes per device with one `asyncio.Lock`. Increment/decrement operations hold it across the latest-value read, step calculation/rounding, validation, and API write. Absolute profile writes use the same lock so they cannot interleave with an adjustment. Report success only after the API response is validated; exceptions return failure and release the lock.

## Web View decisions

- Runtime dashboard assets live in `intg_symphonyvp/web_control/static/`; server implementation lives in `intg_symphonyvp/web_control/`.
- The former root `web-control/` standalone development prototype was audited and removed on 14 December 2026. The only dashboard implementation is under `intg_symphonyvp/web_control/`.
- The dashboard is read-only and is exposed through the native Web View entity only when the optional HTTP server starts successfully.
- Default dashboard HTTP port is `9990`; bind address defaults to `0.0.0.0`.
- Support explicit published URL override through `UC_SYMPHONY_WEBVIEW_URL`.
- The dashboard consumes in-memory state already received by the integration. It must not create another Symphony API session or poll the processor.
- Dashboard SSE clients receive a named heartbeat event every two seconds while the stream is open, even when no telemetry changes. Dashboard stale detection tracks stream activity (status, bridge, or heartbeat events), not telemetry changes alone.
- Dashboard startup/configuration failure must not prevent native sensors and controls from initializing. Invalid optional Web View URL configuration should suppress only the Web View entity.
- The implemented dashboard port is an integration-level configurable setting (default `9990`), shared across configured devices and persisted separately in `web_control.json`. Setup validates the numeric range; the actual bind at runtime determines availability. Environment precedence is `UC_SYMPHONY_WEBVIEW_PORT`, saved setup value, then `9990`.
- The release plan adds SSE dashboard heartbeats so an idle but connected dashboard is not incorrectly shown as stale.

## Validation and reporting

Always distinguish:
- **Implemented:** code exists.
- **Unit/CI tested:** automated checks passed for the exact named commit.
- **Simulator tested:** behavior was exercised in the Unfolded Circle simulator.
- **Remote smoke tested:** initial test on a physical Remote succeeded for the specific functions named.
- **Live-device verified:** the specific behavior was confirmed against the user's Symphony VP and Remote.

Do not generalize a successful sensor/Web View smoke test into proof that every write path, control dependency, or failure mode is correct. Always name the tested commit and scope when reporting CI results.

## Current project checkpoint — 14 December 2026 (end of Priority 1 hardening)

- Live branch heads were rechecked before this documentation update:
  - `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` — unchanged release target.
  - `feature-validation`: `b101fe2ae4e190e2a609afc883debee7540f06f4` — runtime implementation through Priority 1.3.
  - `tests-and-docs`: `dc5ce52eecd29169247b8343c5840530d0861b26` — tests, workflows, mirrored runtime, and docs.
- `feature-validation` contains Priority 1.1 offline startup/schema recovery, Priority 1.2 serialized profile writes, and Priority 1.3 connection idempotence. The latest Priority 1.3 runtime commit is `b101fe2ae4e190e2a609afc883debee7540f06f4`.
- The `tests-and-docs` runtime mirror is byte-identical to `feature-validation` for `intg_symphonyvp/device.py` (blob `20092845d0dff8aae162c83d0407209698e1cc37`). Priority 1.2 and 1.3 tests are maintained on `tests-and-docs`; no tests or development docs were moved to `main`.
- GitHub Actions Tests run **#75** (ID `49312196573`) passed on exact tested commit `01c4e6417ba5445a029ace9ac8c0b3d8e3fc56f3`: compilation and all **32 unit tests** passed.
- ARM64 Test Bundle run **#39** (ID `49312196300`) passed on the same exact commit, including ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload.
- Both passing workflows validate the tested source commit `01c4e64`. Later commits on `tests-and-docs` (`315cd75` and `dc5ce52`) only updated documentation to record the test/build evidence; do not describe the docs branch head itself as the exact source commit tested by those runs.
- Priority 1.1, 1.2, and 1.3 implementation and automated regression coverage are complete. Simulator validation and physical Remote/live-device validation remain outstanding. The earlier physical Remote smoke test covered several sensors and Web View launch only; it does not cover the new offline recovery, concurrent writes, or connection-race behavior.
- No merge to `main`, tag, release, force update, or external Symphony VP repository change has been made.
- The project pins `ucapi-framework==1.10.0` and `ucapi==0.8.0`. The Priority 1.3 connection-lock decision is based on inspection of the exact framework `v1.10.0` implementation.

## Open hardening and release items

See [HANDOFF.md](HANDOFF.md) for the current next-chat starting point. See [TESTING.md](TESTING.md) for the authoritative prioritized checklist, regression tests, physical Remote test plan, cleanup, and release gate.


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


## Priority 2.1 external settings synchronization

- A dedicated per-device asyncio task refreshes `GET /api/settings` every five seconds while the live connection is active. The existing `/api/live` SSE stream remains the sole high-rate telemetry source.
- The refresh uses the existing `SymphonyApiClient` and its shared HTTP session; it does not create another session or long-lived stream.
- One request runs at a time. The refresh operation shares the device write lock with profile and processor writes so a stale read cannot overwrite a just-completed control response.
- Validate the response before replacing cached settings. Invalid responses and transport/HTTP failures are logged and leave the last-known-good settings untouched; the next interval retries.
- Publish entity/dashboard updates only when the settings payload changes.
- Cancel and await the refresh task on SSE loss and explicit disconnect before closing the shared API client.
- Automated regression coverage exercises external profile switching, transient refresh failure, recovery, single-flight behavior, and task cleanup. CI status is recorded in `TESTING.md`.


## Priority 2.2 dashboard heartbeat and event-aware native updates

- The dashboard SSE endpoint waits up to two seconds for a device update; on timeout it emits a named `heartbeat` event. This is per connected dashboard client and does not create a background task or touch the Symphony API.
- Dashboard stale detection uses the time of the most recent SSE activity, including initial/current bridge events, status messages, and heartbeat events. A connected but idle processor therefore does not appear stale; a stalled/disconnected stream still does.
- The native update scheduler is per device and uses a one-second interval. It is driven by incoming telemetry changes, not by polling or sleeping in the SSE consumer.
- Every changed telemetry payload updates the in-memory status immediately and is fanned out to dashboard clients immediately.
- Changes to the complete `input` or `output` status sections, `processing`, or `engine_running` are treated as important events and publish native entities immediately. Successive important transitions are never suppressed by the normal interval.
- Other telemetry changes are coalesced. At the next allowed native update, entities synchronize from the latest complete status snapshot, so intermediate routine measurements may be skipped but the newest value is retained.
- Settings writes/refreshes and connection lifecycle/availability changes continue to use the immediate publication path. Pending native timers are cancelled on immediate publication and disconnect.
- Regression tests cover routine coalescing/latest-value delivery, repeated input transitions inside the interval, and idle dashboard heartbeat delivery.

## Historical checkpoint — Priority 2.1 (14 December 2026)

- `main` remains unchanged at `bca18c93835ae10347004800aa4bdb09a85c8777`.
- `feature-validation` is at `2be696c7c80703fc81baaaf2d9b3bcedd84cab75`, containing Priority 1.1–1.3 and Priority 2.1 runtime changes.
- `tests-and-docs` contains the matching runtime mirror, 33-test suite, workflows, and engineering docs. At the time of this checkpoint its head was `9d252f9e23e31397c6be3d81ef3d372c2130c648`.
- Runtime `intg_symphonyvp/device.py` is byte-identical on `feature-validation` and `tests-and-docs` (blob `c49d881fe9a005e18bbd8a430df1c53b45949ae4`).
- Priority 2.1 runtime commits: `cc7498dac408174a1a27a325782b144e33db355d` (settings worker) and `2be696c7c80703fc81baaaf2d9b3bcedd84cab75` (serialize refresh with processor writes).
- Priority 2.1 regression test commits: `f604c1ad7cc6c5aa73fc393c0176343d064021a3` and `64ec738e8f230c19b3a80758683ab570b34bb478`.
- GitHub Actions Tests run #94 (ID `49314760650`) and ARM64 Test Bundle run #58 (ID `49314760668`) both passed on `1b275bf46c0b34c7cca698269e92933020e7193a`. All 33 tests passed; ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload succeeded.
- No merge to `main`, tag, release, force-update, or external Symphony VP repository change has occurred.


## Verified development checkpoint — 14 December 2026

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` (unchanged release target).
- `feature-validation`: `2be696c7c80703fc81baaaf2d9b3bcedd84cab75` (runtime through Priority 2.1).
- `tests-and-docs`: `a07a159583158b5983b982ee3be3bccda7306726` before this docs refresh.
- `intg_symphonyvp/device.py` is byte-identical between the two development branches (blob `c49d881fe9a005e18bbd8a430df1c53b45949ae4`).
- Tests run #104 (ID `49315333649`) and ARM64 Test Bundle run #68 (ID `49315333650`) both passed against that exact `tests-and-docs` head.
- Priority 2.1-specific Tests run #94 and ARM64 Test Bundle run #58 both passed against `1b275bf46c0b34c7cca698269e92933020e7193a`; all 33 tests passed.
- No merge, tag, release, force-push, branch-policy change, or external Symphony VP repository change was made.

Priorities 1.1–1.3 and 2.1–2.2 are implemented and automated-CI tested. Simulator, physical Remote, and live Symphony VP validation of these hardening changes remain outstanding release gates. Priority 2.2 was authorized and completed in the current checkpoint below.


## CI discrepancy investigation — offline recovery SSE assertion (14 December 2026)

- Tests run #107 and ARM64 Test Bundle run #75 both reported the same failure in `test_goes_offline_and_recovers`: the test expected `live_streams_started == 2` but observed `1`. ARM64 run #75 failed in its preliminary unit-test job; the ARM64 package build was skipped, so this is not evidence of a packaging/build defect.
- Tests run #111 passed all 33 tests on the same source commit used by ARM64 run #75 (`2d6882aaad5459be77249b8de7dfcd867d836684`). The runtime file and test file blobs were unchanged between the earlier failure and that passing run.
- Inspection of the exact test and runtime explains a real synchronization gap in the test: after mock-server restart it waited for `device.is_connected`, the settings-refresh worker, and an entity update. `establish_connection()` sets `_live = True` and starts the settings worker before `poll_device()` enters `live_status()` and the mock server receives the replacement SSE request. Those earlier signals therefore do not prove the second stream has started.
- No runtime defect has been demonstrated. The test now explicitly waits for the mock server's `live_streams_started == 2` condition before asserting that exactly one stream is active.
- Test-only correction committed to `tests-and-docs`: `063c6a70872a5994ec46356ce84b7a1038e0dff9`. Tests run #112 (ID `49318032205`) passed all 33 tests, and ARM64 Test Bundle run #76 (ID `49318032426`) passed its test/compile stage, ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload on that exact commit. The discrepancy is resolved as a test synchronization issue; no runtime change was needed.


## Verified checkpoint — Priority 2.2 (14 December 2026)

- `main` remains unchanged at `bca18c93835ae10347004800aa4bdb09a85c8777`.
- `feature-validation` is at `47824a07bc3b04a5d0816bcab18865f09ea22887`, with the P2.2 runtime implementation.
- `tests-and-docs` contains the byte-identical runtime mirror, P2.2 regression tests, CI workflows, and current development documentation. Recheck its live head before the next session. The P2.2 runtime/test source commit validated by CI was `54fbada6b4d15485cc11ae7857da421970615936`.
- Tests run #124 (ID `49322124519`) passed on exact commit `54fbada6b4d15485cc11ae7857da421970615936`; the full unit suite and compilation passed.
- ARM64 Test Bundle #88 (ID `49322124501`) passed on that same commit, including ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload.
- P2.2 is implemented and automated-CI tested. Simulator, physical Remote, and live Symphony VP validation remain outstanding.
- No changes were made to `main`; no merge, tag, release, force-push, or external Symphony VP repository change was made.


## Live validation update — 14 December 2026

The user completed live outage and offline-startup checks against the physical Unfolded Circle Remote and the live Symphony VP at `10.0.0.56:19082`.

- **Established connection lost:** PASS. Blocking the Symphony VP network path left the integration running and the Remote entities registered. The entities changed to `UNAVAILABLE`; the read-only dashboard remained reachable and showed the last telemetry received. Restoring network access led to automatic recovery in approximately five seconds, with native values and dashboard updates resuming without an integration restart or Remote reload.
- **Offline integration startup:** PASS. With Symphony VP still unreachable, the integration was stopped and restarted. The integration and dashboard server started, cached-schema entities registered, and the Remote displayed them as `UNKNOWN` until a real status was received. After network access was restored, all native sensors and profile/tuning controls populated automatically without another restart.
- **UC state convention:** Initial `UNKNOWN` is accepted and expected when the integration has no status yet; it is not a defect and does not require a code change. `UNAVAILABLE` is the expected state when an established connection is lost.
- **Dashboard startup:** The dashboard being available but empty on offline startup is expected: telemetry is held in memory and no persisted last-status snapshot is currently provided. Do not add persistence or alter this behavior unless separately requested.
- These are live-device/physical-Remote observations reported by the user. They do not validate concurrent control writes, duplicate-connect race behavior, external settings synchronization, or idle-heartbeat/update-coalescing behavior.
- No runtime code change was required or made for these tests.

Immediately before these documentation-only commits, the live branch heads were `main` `bca18c93835ae10347004800aa4bdb09a85c8777`, `feature-validation` `47824a07bc3b04a5d0816bcab18865f09ea22887`, and `tests-and-docs` `f7c39ff0d7cd856a60b8b227b6f00e740ed58b4`. The documentation commits advanced only `tests-and-docs`; `main` and `feature-validation` remain untouched.


## Validation closure — 14 December 2026 (user-directed scope)

The user has concluded the current physical validation effort. Do not continue the deferred tests as a release prerequisite unless the user explicitly reopens them. If a related defect appears in production, investigate and address it then.

### Physical Remote / live Symphony VP results

- **P1.1 offline startup and recovery: PASS.** With Symphony VP unreachable at integration startup, cached-schema entities registered. Their initial `UNKNOWN` state was expected UC behavior. The dashboard loaded empty because telemetry snapshots are not persisted. Restoring network access populated sensors and controls automatically without restart or Remote reload.
- **P1.1 established-connection outage/recovery: PASS.** During a network block, entities became `UNAVAILABLE`, the dashboard remained accessible with its last received telemetry, and restoring access recovered values/dashboard in approximately five seconds without restart or Remote reload.
- **P2.1 external settings synchronization: PASS.** Changing the active profile through the Symphony VP web UI was reflected on the physical Remote in approximately 2–3 seconds, without manual refresh or integration restart. This is within the configured approximately five-second settings refresh interval.
- **P1.3 connection idempotence: physical test SKIPPED.** Automated concurrency, failure-retry, and cancellation-retry tests remain the validation evidence; no physical pass is claimed.
- **P1.2 rapid brightness increments: DEFERRED to production.** Automated regression coverage exists; no physical test is claimed.
- **P2.2 dashboard heartbeat/event-aware updates: DEFERRED to production.** Automated regression coverage exists; no physical test is claimed.
- **Unfolded Circle simulator validation: NOT PERFORMED / DEFERRED.**

These statuses describe validation scope, not implementation status. Priorities 1.1–1.3 and 2.1–2.2 remain implemented and automated-CI tested. Do not represent deferred/skipped physical tests as passes. The user has explicitly chosen to address any corresponding production issues if they arise.

No runtime code change, merge to `main`, tag, release, force-push, branch-policy change, or external Symphony VP repository change is authorized by this validation closure.


## Display Peak Number entity — validation checkpoint (14 December 2026)

The implementation is on `feature-validation` and mirrored byte-for-byte to `tests-and-docs` in `intg_symphonyvp/device.py` and `intg_symphonyvp/tune.py`. The Remote entity is a Number with range 0–10,000 nits and step 1. Schema-suggested `stops` are informational only and do not restrict values. The preferred display mode is stepper; slider presentation remains available through the entity display-mode override or an activity slider bound to the same `value` feature. Increment/decrement is serialized with other profile writes and clamps at the bounds.

Tests #142 and ARM64 Test Bundle #104 passed on exact code commit `a108ce9f7265e9427ec524a78725085ca2f4fd24`; all 40 tests passed and the ARM64 install bundle was created/uploaded. Later commits on `tests-and-docs` are documentation-only. Physical Remote verification passed on 14 December 2026: the user confirmed that changes made through the Display Peak Number entity were sent successfully and appeared in the Symphony VP web UI. This validates the tested Remote-to-processor write path, without implying exhaustive boundary or simulator testing.


## Priority 3.2 — dashboard lifecycle cleanup (14 December 2026)

- The pinned `ucapi-framework==1.10.0` source was inspected at the exact `v1.10.0` tag.
- `BaseConfigManager.remove()` calls the configured remove handler only after removing the matching configuration record. `BaseConfigManager.clear()` calls the remove handler with `None` after clearing the configuration.
- The framework's `BaseIntegrationDriver.on_device_removed()` calls `remove_device()` for one removed configuration or `clear_devices()` for a full clear. This framework cleanup removes device instances/entities and schedules their disconnect, but it does not know about this integration's independent Web Control registry.
- Override `SymphonyVPDriver.on_device_removed()` to capture the device instance(s) before delegating to the framework, then unregister only those captured instances from `web_control_server`. Capture-before-super is required because the framework removes instances from its internal map.
- Do not unregister from `SymphonyVPDevice.disconnect()`: ordinary Remote disconnect, standby, network loss, and later reconnect do not mean that the configured device was removed.
- On unregister, drain each bounded subscriber queue before enqueueing its close sentinel. This prevents a full telemetry queue from dropping the close signal and leaving an SSE subscriber attached.
- Regression coverage verifies single removal, full configuration clear, normal disconnect preservation, active SSE subscriber closure, route removal, and full-queue sentinel delivery.

## Historical checkpoint — Priority 3.2 complete (14 December 2026)

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` — unchanged.
- `feature-validation`: `cfc7a8615b933da36e6f16af149b08837bb7576b` — P3.2 runtime implementation.
- P3.2 source/test checkpoint on `tests-and-docs`: `3514011bbdcc46c997e369959ca0afc2c610a2ca`; subsequent commits through `44292e738b7cb29b6d7038f7503ab027724b9cae` are documentation-only.
- Runtime mirror identity: `intg_symphonyvp/driver.py` blob `c4696dfcf0d5be247797d3474c8cd1a731b2506a`; `intg_symphonyvp/web_control/__init__.py` blob `fb709a52876a16c7fe7965b2e2abd1e11a1611d9`. Both are byte-identical across `feature-validation` and `tests-and-docs`.
- Tests run **#167** (ID `49337989051`) passed on exact test/source commit `3514011bbdcc46c997e369959ca0afc2c610a2ca`.
- ARM64 Test Bundle run **#131** (ID `49337989078`) passed on that same commit, including the ARM64 executable, Remote bundle, archive, and artifact upload.
- Display Peak Number entity physical Remote validation also passed: the user confirmed the value change was sent successfully and appeared in the Symphony VP web UI.
- At this historical checkpoint, dashboard port setup/persistence, bind-failure isolation, and multiple-device routing were still outstanding. The first two are now complete; see the current checkpoint at the end of this file. Do not merge to `main`, tag, release, or alter branch policy without explicit approval.


## Dashboard idle-state rendering — 14 December 2026

When Symphony VP reports no active input or engine_running == false, Web Control should return to the same empty-curve state used at startup. Reset both the rendered SVG and the retained lastCurve data; clearing only the path is insufficient because changing curve tabs calls renderCurve() and can redraw the retained data. Keep chart axes/layout visible. A subsequent active LUT repopulates the curve normally. An explicit present: false takes precedence over stale frame metric fields.


## Web Control idle-curve reset — validation closure (14 December 2026)

The idle-curve reset is fully validated for the requested behavior. The implementation clears both the rendered SVG and retained LUT state when there is no active input or the engine is stopped, so tab switching cannot redraw stale data. Chart axes/layout remain visible; a new LUT repopulates the graph when processing resumes. Explicit `present: false` takes precedence over stale frame metrics.

- Tests #177 and ARM64 Test Bundle #141 passed on exact source/test commit `061912aff6d417058eefa4a7e685307e3db6b117`.
- The user installed the updated ARM64 bundle and visually confirmed: graph clears when content stops; remains blank across graph-tab changes while idle; repopulates when processing resumes.
- Manual visual validation: **PASS**. No physical Remote control-path test is applicable to this client-side rendering change.
- Current verified development branch heads before this documentation-only update: `feature-validation` `f9beb4b19cb2651186c01fb77a7f938bd4526ace`; `tests-and-docs` `e8c7c56ebfcd21c3c64281a8452fac7b2a927792`; `main` `bca18c93835ae10347004800aa4bdb09a85c8777` (unchanged).

This was the next task at the time of this historical note. Dashboard port configuration and bind-failure isolation have since been implemented; see the current checkpoint at the end of this file.


## Configurable Web Control HTTP port — 14 December 2026

- The dashboard HTTP port is one integration-level setting shared by all configured Symphony VP devices. Do not add it to each `SymphonyVPConfig` record.
- Persist the setting as `web_control.json` in the existing integration configuration directory. A missing setting defaults to `9990`; no migration of existing device records is required.
- Expose the port in the existing add/update device setup form. Validate whole-number TCP ports from `1` through `65535`; changing it requires an integration restart.
- Port precedence: non-empty `UC_SYMPHONY_WEBVIEW_PORT` environment override, saved setup value, then `9990`. Invalid explicit environment overrides cause the optional dashboard server to remain unavailable rather than silently selecting a different port.
- `UC_SYMPHONY_WEBVIEW_BIND` remains an independent bind-address setting (default `0.0.0.0`). `UC_SYMPHONY_WEBVIEW_URL` remains an advertised base-URL override and does not alter the actual listener.
- The listener and automatically generated Web View URLs must use the same resolved port. An explicit URL override continues to take precedence for the advertised URL.
- The setting is stored separately from `config.json`, so device removal/reset does not erase it and multiple configured devices cannot diverge.


## Optional dashboard startup failure isolation

- The embedded Web Control dashboard is optional and must never prevent native Unfolded Circle API/device/entity initialization.
- The dashboard listener must bind to the already-resolved integration-level port exposed by WebControlServer.port; do not independently re-read the environment variable inside start(), because that can bypass the saved setup value and disagree with the Web View URL.
- Runner setup and TCP site startup are transactional. Any startup exception triggers best-effort runner cleanup, clears runner/site references, and re-raises the original exception for clear integration-level logging.
- A Web View entity is advertised only while the dashboard server is running. A failed startup therefore leaves native entities available without a stale Web View.
- No automatic background retry is introduced. After a failed optional startup, recovery occurs on integration restart; the server object must nevertheless be clean enough for an explicit subsequent start attempt.
- Multiple-device HTTP/SSE isolation is a separate remaining P3 validation item and must not be inferred from the single-device bind-failure tests.


## Current verified checkpoint — P3 bind-failure isolation complete (14 December 2026)

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` — unchanged.
- `feature-validation`: `24f6e74cf32c6c999c0919e0a372675db6a1d852` — runtime includes transactional dashboard startup and listener use of the resolved configured port.
- `tests-and-docs`: current head — recheck before work; it retains the byte-identical runtime mirror. Tests #213 validated source/test commit `78e5777558205a9a95bb0291c5571b88c1122951` before documentation-only commits.
- All 16 runtime files were verified identical across `feature-validation` and `tests-and-docs`.
- Tests workflow #213 (run ID `49346498187`) passed compilation and all 63 unit tests on exact code/test commit `78e5777558205a9a95bb0291c5571b88c1122951`. The subsequent `tests-and-docs` commit updated documentation only.
- Dashboard port configuration/persistence and bind-failure isolation are implemented and automated-CI tested. ARM64 package, simulator, physical Remote, and live Symphony VP validation were not performed for the bind-failure change. ARM64 workflow remains manual-only.
- The only remaining P3 dashboard task is multiple-device HTTP/SSE isolation: per-device route and initial-state correctness, no cross-device telemetry, removal isolation, and disconnect/reconnect preservation.
- No merge, tag, release, force-push, branch-policy change, or external Symphony VP repository change has occurred.

The next task is to inspect current multi-device registration/routing and add focused two-device tests before changing runtime code. Preserve runtime-only-on-`feature-validation`, tests/docs-only-on-`tests-and-docs`, and byte-identical runtime mirroring. Do not repeat previously deferred/skipped P1/P2 physical tests.


## Multi-device dashboard routing and SSE isolation — 14 December 2026

- Dashboard HTTP routes and SSE subscribers remain keyed by configured device identifier. Initial status and connection state must come from the exact device resolved for the requested route.
- Publishing is device-scoped: a device update must never be delivered to another device's subscribers.
- Removing a configured device closes only that device's active SSE subscribers and removes only its route registration. Other configured devices remain operational.
- Ordinary disconnect/reconnect is a connection lifecycle transition, not a configuration removal; it must preserve dashboard registration and the existing subscriber.
- The SSE handler must revalidate the registry after awaiting `StreamResponse.prepare()`. Device removal can occur during that await; if the registry no longer maps the identifier to the same device instance, close the response and do not register a queue.
- Regression coverage includes two-device route/asset and initial-state checks, bidirectional telemetry isolation, per-device removal, disconnect/reconnect subscriber reuse, and the delayed-prepare removal race.
- The race was reproduced by CI before the runtime guard was added. The narrow guard is implemented in `intg_symphonyvp/web_control/__init__.py` on `feature-validation` and mirrored byte-for-byte to `tests-and-docs`.
- Runtime source commit: `bd820d241380c494f3d6d33ebf21c2a8c959a621`; mirrored runtime blob: `9a2776e5153d5fda875ce62df34a12cd2c73feec`.
- Tests #228 (run ID `49350780551`) passed compilation and all 68 unit tests on exact test commit `b26f1cbdb3b740fec0ba508ede6bc67e32ebaa7e`.
- No ARM64 package, simulator, physical Remote, or live Symphony VP validation was performed. The ARM64 workflow remains manual-only.


## Priority 4 — setup and API validation

The approved implementation normalizes host input to a bare hostname or IP literal, accepts an optional `http://` scheme and trailing slashes, and rejects unsupported schemes, paths, credentials, query/fragment components, embedded ports, malformed IP literals, and invalid hostnames with actionable setup errors. The API client and setup probe share one base-URL builder, which brackets IPv6 literals. Setup succeeds only when `/api/info` returns `api_version` as the exact integer `1`; missing and unsupported values are rejected. API port validation remains strict from 1 through 65535.

Focused tests cover hostnames, IPv4, bare/bracketed IPv6, whitespace, scheme/trailing-slash normalization, invalid host inputs, IPv6 probe URLs, missing/unsupported API versions, and the existing port boundaries. Runtime implementation is on `feature-validation`; all changed runtime files are mirrored byte-for-byte on `tests-and-docs`. `main` remains untouched. No ARM64, simulator, physical Remote, or live-device validation was performed for P4.


P4 checkpoint: `feature-validation` is at `c2a86e7a73ffef449275b0a4bc7605f5a22297c6`; `main` remains at `bca18c93835ae10347004800aa4bdb09a85c8777`; the P4 source/test checkpoint on `tests-and-docs` is `99b64aa531327d5aae04de97840e921cf6708935`, followed by documentation commits. Tests #251 (run ID `49353439201`) passed dependency installation, compilation, and all 75 unit tests on exact source/test commit `031ae6b30ba97ad483e5daf6f3c83efb51e6f6d4`; later commits update documentation only.


P4 automated validation closure: Tests #251 (run ID `49353439201`) passed compilation and all 75 unit tests on exact `tests-and-docs` source/test commit `031ae6b30ba97ad483e5daf6f3c83efb51e6f6d4`. No ARM64, simulator, physical Remote, or live-device validation was performed.


## P5 release engineering — main branch preparation (2026-12-14)

The approved branch-policy transition has begun. `main` was fast-forwarded to the validated P4 runtime baseline (`c2a86e7a73ffef449275b0a4bc7605f5a22297c6`) and now carries the automated test suite and the Tests workflow. The workflow runs on pushes to `main` and pull requests. `tests-and-docs` remains the home for development documentation and the mirrored test suite; `feature-validation` remains runtime-only. Do not merge the divergent `tests-and-docs` history into `main`.

The public README on `main` now reflects the current 31-sensor implementation and Display Peak number control (0–10,000 nits, one-nit increments). `aiohttp` is pinned to `3.14.5` in both dependency manifests, matching the version used by the successful 75-test CI run. No LICENSE has been selected or added. No release workflow, tag, or GitHub Release has been created. The ARM64 Test Bundle remains manual-only.


## Compare control behavior — implementation decision (14 December 2026)

- The authoritative upstream API contract in https://github.com/alexscotti/symphonyvp/blob/main/docs/api.md documents compare_s in GET /api/status, includes complete status snapshots on GET /api/live four times per second, and defines POST /api/compare with seconds: 0 as an immediate stop. The endpoint returns processing, setting, and compare_s; the normal 30-second expiry is automatic.
- Preserve the existing fixed-label button.compare entity and its ID. A Button cannot display an active/inactive state, but its command can safely toggle using authoritative device state. This avoids changing the entity type and orphaning existing Remote configurations.
- A second press sends seconds: 0 when fresh compare_s is greater than zero; otherwise it sends seconds: 30. Do not infer Compare state from processing, because a separately saved Processing=BYPASS setting is distinct from the temporary Compare timer.
- The cached compare_s is usable only while the device is connected and telemetry is no older than two seconds. Missing, invalid, or stale state makes the action fail safely without sending a command.
- Validate the API response and reconcile compare_s, processing, and setting immediately. The existing SSE stream remains the ongoing source for countdown and automatic expiry. Publish native updates on active/inactive transitions, not every countdown tick; do not add polling or another API session.
- API command failures preserve the last known state. Disconnect clears status/freshness, making Compare unavailable through the existing device lifecycle.
- Automated regression coverage includes start, early stop, automatic expiry via SSE, unknown/stale state, command failure, and button command routing. CI, live-server, and physical Remote evidence are recorded separately; unit tests do not establish live or physical success.

## Current verified project checkpoint — P5 release preparation (14 December 2026)

- Live branch heads:
  - `main`: `3a516079c158f56d74f617a5e9a77beae05fe896` — release target; P5 release-preparation baseline.
  - `feature-validation`: `c2a86e7a73ffef449275b0a4bc7605f5a22297c6` — runtime-only branch through P4.
  - `tests-and-docs`: `70f441cdba2120401bd4797156674116d2c72ffb` — tests, workflows, mirrored runtime, and development docs.
- The exact current `main` head passed Tests workflow #262 (run ID `49356032963`): compilation and all 75 unit tests passed. [Workflow run](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49356032963).
- The 16 runtime files were verified byte-identical across `main`, `feature-validation`, and `tests-and-docs`. This is a file-content verification; do not describe the branch refs as a strict ancestry/fast-forward relationship.
- The ARM64 Test Bundle remains manual-only and was not dispatched. No tag or GitHub Release was created. No LICENSE has been selected or added.
- P5 release workflow is implemented on `main` (see the 14 December 2026 decision above); actual ARM64 release execution remains untested. The obsolete root `web-control/` prototype and `docs/WEB_CONTROL_PROMPT.md` were audited and removed from `tests-and-docs` with explicit user approval. Remaining P5 work: obtain the user's license decision; complete physical Remote package lifecycle validation (clean install, startup, restart, upgrade, removal/reinstall); prepare release notes; obtain separate explicit approval before tagging or publishing.
- Do not repeat deferred/skipped P1/P2 functional checks. Package lifecycle validation is a distinct release gate.


## P5 release workflow placement and trigger decision — 14 December 2026

The user approved placing the release workflow on `main`, while keeping the manual ARM64 Test Bundle and development documentation on `tests-and-docs`. This is a narrow release-workflow exception; do not merge the divergent `tests-and-docs` history into `main`.

- `.github/workflows/release-arm64.yml` lives on `main`.
- It is triggered by version-tag pushes (`v*`), manual dispatch with an explicit `target_ref` input, and publication of a GitHub Release.
- There are no ordinary branch-push or pull-request triggers.
- Tag pushes build and validate the exact tagged source and upload the archive/checksum as workflow artifacts. Publishing the matching GitHub Release triggers a fresh build of that exact tag and attaches both files to the already-existing Release. The workflow does not create tags or Releases.
- Manual dispatch builds the explicitly selected branch, tag, or commit and exposes the validated archive/checksum as workflow artifacts; it does not publish a Release.
- The workflow checks that `driver.json` and `pyproject.toml` versions agree, and that version tags match them. It runs compilation/unit tests, builds with the existing Unfolded Circle `r2-pyinstaller` ARM64 image, validates the Remote bundle/executable/dashboard assets, and generates SHA-256.
- The existing `.github/workflows/build-test-bundle.yml` on `tests-and-docs` remains manual-only and was not dispatched or modified.
- Workflow implementation commit: `ae5a0a62e83266f6712118675804cb85d20b5834`. GitHub recognizes the workflow as active. Tests #268 passed on that exact `main` commit.
- The release workflow has not yet been run for a tag or by manual dispatch. Actual ARM64 package creation, archive inspection, checksum verification, and Release attachment remain unverified until an authorized run occurs. No tag or GitHub Release was created.


## Obsolete Web Control prototype cleanup — 14 December 2026

The user explicitly approved removal after the packaging/runtime reference audit. The entire root `web-control/` directory (including `index.html.old`) and `docs/WEB_CONTROL_PROMPT.md` were deleted from `tests-and-docs`. The runtime dashboard under `intg_symphonyvp/web_control/` and its documentation `docs/WEB_CONTROL.md` remain. README and dashboard documentation were updated to describe the removal. No runtime files were changed.

## License decision — 14 December 2026

- The repository is licensed under the Mozilla Public License 2.0 (MPL-2.0), consistent with the licensing approach used by the HTP-1 and Fire TV integration projects.
- The full, unmodified MPL-2.0 text is provided in the root `LICENSE` file.
- `pyproject.toml` declares the package license as `MPL-2.0`; the public README links to the license.
- This is a repository licensing/documentation change only. No runtime implementation or dependency code was changed. Existing third-party dependencies retain their own licenses.

## Backup configuration schema-cache review — closed (14 December 2026)

**Decision: retain the complete per-device `schema_cache` in `SymphonyVPConfig` and in the integration configuration backup. Do not remove, relocate, or trim it for release 0.1.0.**

The review traced the config dataclass, device discovery/refresh, offline startup and reconnect behavior, and the pinned `ucapi-framework==1.10.0` backup/restore implementation.

- The schema cache is required to register schema-derived entities when Symphony VP is offline during integration startup. The device loads the restored cache before connection discovery; the framework's generic dataclass serialization includes it in the integration-specific setup backup, and restore reconstructs the device configuration before the device is added.
- The cache is retained across disconnects. Successful discovery validates the top-level schema shape and replaces/persists the cache; failed discovery leaves the last-known cache available.
- The inspected backup is 46,655 bytes in total. The pretty-printed schema cache occupies approximately 38,259 characters. It contains schema metadata and definitions (including help text, groups, choices, ranges, defaults, units, and conditional visibility), not a snapshot of current picture settings or credentials. This is a modest absolute size for the offline-registration value it provides.
- Retaining the full schema also preserves definitions for future schema-derived controls. Trimming it to today's exposed allowlist would discard useful offline definitions without a meaningful absolute backup-size benefit.
- Moving the cache to a separate persistence mechanism would require custom backup/restore, migration, and synchronization behavior and could break offline registration after restore. No such replacement is justified for this release.
- Existing physical validation already confirmed offline startup with cached-schema entity registration and automatic recovery after connectivity returned. Do not repeat those checks as part of this review.

**Separate hardening findings (not release-scope changes):** runtime discovery currently checks for an `api_version` field but does not enforce exact version compatibility in the same way as the setup probe; nested cache validation is shallow; the cache has no age/revision marker; and a refreshed schema does not necessarily reconstruct already-registered entities when the schema changes. These should be addressed as separately scoped hardening work with focused regression tests. They do not justify changing the persistence boundary now.

No runtime code or backup format was changed. This review is closed with the existing persistence decision retained.


## Corrective update — Display Peak schema limits (14 December 2026)

The earlier Display Peak implementation checkpoint below records the historical 0–10,000 nit override and is superseded by this correction. The Remote Number entity must use the connected device schema's `min`, `max`, and `step` exactly as other numeric tune controls do. The current Symphony VP contract is 20–4000 nits with a one-nit step. The Display Peak-specific hard-coded override has been removed from `create_tune_entities()`; the public README now describes the schema-derived 20–4,000 nit range. Automated boundary coverage has been updated on `tests-and-docs`; Tests workflow #313 passed all 75 tests on exact source/test commit `a632cf781dd70bccf890f86fa7acf61917c89813`. Live-server and physical Remote validation remain separate gates and must be recorded before this follow-up is closed.


## Disconnect during initial connection — lifecycle decision (14 December 2026)

- The pinned `ucapi-framework==1.10.0` `PollingDevice.connect()` awaits `establish_connection()` before creating its polling task. The integration's existing `_connect_lock` serializes concurrent `connect()` calls, but the framework does not serialize `disconnect()` against that operation.
- The race occurs if disconnect stops current workers while discovery is still in progress; discovery can then finish and create the settings worker and poll task after disconnect has already performed cleanup.
- The fix uses the existing `_connect_lock` as the outermost lifecycle lock for the entire `disconnect()` operation. It waits for initial connect/discovery to finish, then stops the settings worker, cancels/awaits the framework poll task, clears live state, closes the API client, and publishes the disconnected state before releasing the lock.
- The lock order is safe: `_connect_lock` is not acquired by the settings worker, poll worker, write path, or API-client close path. No additional lifecycle lock or framework modification is needed.
- A deterministic event/barrier test holds initial discovery open, requests disconnect, releases discovery, and asserts disconnect completes last with no live state, settings worker, or poll task left behind. Existing concurrent connect, failure retry, cancellation retry, and reconnect coverage remains in place.
- This closes the reproduced delayed-initial-connect race in automated coverage. It does not replace live-server or physical Remote validation where applicable.


---

## Current post-v0.1.1 decisions — 14 December 2026

### Release baseline

- v0.1.1 is published from `main` at `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`.
- Release assets are `intg-symphonyvp-0.1.1-arm64.tar.gz` and its `.sha256` checksum.
- Release ARM64 Package #6 (run ID `49425687673`) passed on that exact SHA, including compile/tests, ARM64 build, Remote bundle/archive validation, checksum generation, and artifact upload.

### Test ownership and authority

- Tests belong exclusively on `tests-and-docs`.
- The 14-method `tests/test_tune.py` and 17-method `tests/test_device.py` on `tests-and-docs` are authoritative; they retain useful coverage absent from the 13- and 10-method versions on `feature-validation`.
- The other seven test files are identical between those branches.
- The current suite has 83 test methods. Tests #330 (run ID `49416233814`) passed compilation and tests on exact `tests-and-docs` SHA `b9589097382d06e3ecfe13bad3291f6f4beda349`.
- Do not copy test files into `feature-validation` merely to make test trees identical. The separation is intentional.

### Runtime mirroring

All 16 files under `intg_symphonyvp/` were independently compared by Git blob SHA and are identical on `main`, `feature-validation`, and `tests-and-docs`. Continue to make runtime changes only on `feature-validation`, then mirror those exact runtime files to `tests-and-docs` for CI. Do not change runtime code on `tests-and-docs` or change `main` for development.

### Product behavior represented by v0.1.1

- Display Peak follows the live schema: 20–4000 nits, step 1. The earlier 0–10,000-nit override is obsolete.
- Compare retains the existing fixed-label Button entity and ID. Fresh `compare_s` telemetry selects a 30-second start or immediate stop (zero seconds); stale or unknown telemetry fails safely. Saved Processing=BYPASS is not the temporary Compare timer.
- Disconnect serializes teardown against initial connection discovery using the existing connection lock.
- The public README documents 31 sensors, the corrected Display Peak range, and Compare toggle behavior.

### Branch strategy

- `main`: release-only; do not use as the next development branch.
- `feature-validation`: current runtime implementation branch.
- `tests-and-docs`: tests, workflows, development docs, and byte-identical runtime mirror.
- The histories are substantially divergent. Matching runtime trees do not imply that merging branches is desirable. Do not merge, rebase, reset, force-push, delete branches, tag, or publish without explicit approval.
- Next implementation work should start from the verified current `feature-validation` head only after the ancestry review and next task are agreed.

### Evidence discipline

Keep automated tests/compilation, ARM64 build/package validation, simulator checks, physical Remote validation, and live Symphony VP observations as separate evidence categories. The passing release workflow does not establish physical Remote lifecycle or live-device validation of every corrective behavior.


---

## Baseline alignment decision — completed 15 December 2026

The previously recommended merge of `main` into `feature-validation` was approved and completed through PR [#2](https://github.com/joemacjr92/uc-intg-symphonyvp/pull/2), using GitHub's normal merge method.

- Merge commit: `ca1c3f330446a0c1696fa8409b825e8dfe0e2d8d`.
- `main` remains unchanged at the v0.1.1 release commit.
- `feature-validation` is now two commits ahead of `main`, zero behind, with no tree/file differences from `main`.
- `driver.json` and `pyproject.toml` now both declare 0.1.1 on `feature-validation`.
- All 16 runtime files remain byte-identical across all three branches.
- The authoritative tests remain on `tests-and-docs`; the merge did not change that branch or its tests.

This establishes `feature-validation` at `ca1c3f330446a0c1696fa8409b825e8dfe0e2d8d` as the next runtime development baseline. No historical branches were deleted or modified. No tags or releases were created.

No CI run is associated with the merge commit itself. The latest successful complete test suite is Tests #343, run `49442702081`, on exact `tests-and-docs` SHA `3b367c0e056295e4b636185ad75e1334c69bac75`.


---

## Current test ownership and branch policy — 14 December 2026

The approved test-suite separation is complete.

| Branch | Responsibility | Test files / test CI |
|---|---|---|
| `main` | Published/release runtime plus ARM64 release workflow | None |
| `feature-validation` | Runtime implementation and validation | None |
| `tests-and-docs` | Authoritative tests, test/build workflows, engineering documentation, runtime mirror | Sole owner |

Current verified heads:
- `main`: `8f3d04d8ef84aa58d8f9b9bc3d657d3fba8f1263`.
- `feature-validation`: `66971e336206100bc6d0338221fe1b4fb61ec88f`.
- `tests-and-docs`: `17e5c2b4041a64a98bdcc638d6017af554063cdb`.

The nine test modules and `.github/workflows/tests.yml` exist only on `tests-and-docs`. Its `.github/workflows/build-test-bundle.yml` remains manual-only. The ARM64 release workflow remains on `main` and checks out `tests-and-docs` to compile and run the authoritative suite; it records the checked-out test-suite SHA in the workflow summary.

All 18 files under `intg_symphonyvp/` have identical Git blob SHAs across the three branches. Runtime changes remain on `feature-validation` and are mirrored byte-for-byte to `tests-and-docs`. Do not copy tests to either runtime branch, and do not merge the divergent test/docs branch wholesale into a runtime branch.

The authoritative suite contains 83 test methods. Tests workflow [#347](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49443462170) passed compilation and all tests on exact `tests-and-docs` HEAD `17e5c2b4041a64a98bdcc638d6017af554063cdb`. Re-run CI after this documentation-only update and record the exact final SHA.

Historical checkpoint sections above remain useful engineering chronology; their old branch heads, suite locations, and workflow claims must not be treated as current state.


## Logging policy — framework telemetry noise (15 December 2026)

Keep the integration's root logging level controlled by `UC_LOG_LEVEL`, but explicitly set the high-volume framework loggers `ucapi.entities` and `ucapi.api` to INFO. Their DEBUG records duplicate every sensor attribute publication and the corresponding Core entity-change event, obscuring useful operational messages. INFO and above remain visible; warnings and errors are not filtered. This is a presentation-only logging change: telemetry polling, sensor updates, and Core event delivery remain active.

The OSD Remote must log its registration-time HOME → MENU mapping and each accepted command's start and result. If a physical Home press produces no command-receipt log, investigate Core-side Remote configuration/mapping delivery rather than assuming Symphony's OSD endpoint failed.


## Superseding decision: narrowly filter telemetry log records — 15 December 2026

The earlier decision to set all of `ucapi.entities` and `ucapi.api` to INFO is superseded. It hid useful framework DEBUG diagnostics for Remote commands and control interactions. Keep logger levels inherited from the configured root level and filter only the two known high-volume DEBUG message patterns: sensor `attributes updated` records from `ucapi.entities`, and Core `entity_change` / `ENTITY` records from `ucapi.api`. Do not filter other framework DEBUG messages, INFO messages, warnings, or errors.


---

## OSD physical dispatch investigation and temporary Button — 15 December 2026

The native OSD Remote implementation remains the intended navigation interface, but physical Remote testing did not produce Home/Up command-receipt logs and showed the Remote entity as `UNAVAILABLE`. A Remote state/callback correction was made, but the user reports the Remote is still not working.

A temporary native **Menu** Button entity has therefore been added alongside the Remote:

- Entity type: native `ButtonEntity`.
- Entity ID suffix: `.osd_menu`; display name: `<configured device name> Menu`.
- Command: `PUSH`.
- Action: existing `device.toggle_menu()`, which validates fresh `GET /api/menu` state and then issues explicit open/close.
- Availability: follows device connection state.
- Scope: temporary diagnostic/workaround only. It does not replace the Remote, does not expose navigation, and must not be removed/promoted without user validation and an explicit decision.

Interpretation of physical test:
- If the Button appears, is available, and toggles the OSD, the Symphony menu API path is functional and the remaining failure is likely in Remote command dispatch/mapping/state handling. Capture Core-side entity command events/logs before changing mappings.
- If it appears but fails to toggle, inspect the menu state GET and explicit open/close response.
- If it is absent or unavailable, inspect entity factory registration and Button state synchronization before touching API behavior.

Tests #397 passed all 108 tests on exact tests commit `ebf546674ed91e706305476066c51aabd94b548`. Physical Remote validation remains outstanding.


---

## Current OSD Remote decisions and investigation checkpoint — 15 December 2026

The intended final control remains exactly one native OSD Remote entity. Its stable simple command IDs are `MENU_OPEN`, `MENU_CLOSE`, `UP`, `DOWN`, `LEFT`, `RIGHT`, `OK`, `BACK`, and `MENU`. Navigation IDs have no `MENU_` prefix. Explicit open/close remain available for screen/Activity commands. The `MENU` command is an integration-level state-aware toggle (fresh `GET /api/menu`, validate Boolean `open`, then explicit open/close), not the raw API menu-key command.

Default physical assignments remain D-pad directions → directional commands, D-pad middle → OK, Back → BACK, and Home → MENU toggle. Activity-specific physical assignments remain configurable so existing Kodi controls in the Movie Activity are preserved.

The Remote state/callback corrections are already implemented: initial state `UNKNOWN`, connection-state synchronization, and the pinned UCAPI callback signature `(entity, cmd_id, params, websocket)`. They did not resolve the observed physical dispatch failure. The user observed the Remote as `UNAVAILABLE`; Home/Up produced no handler receipt logs, while a Display Peak number-entity command did reach the integration. Do not repeat speculative callback/state/mapping changes without new evidence.

A temporary native Menu Button is present alongside the Remote as a diagnostic, not as a replacement or permanent design decision. It uses entity suffix `.osd_menu`, command `PUSH`, and guarded `device.toggle_menu()`; the handler reads fresh menu state and calls explicit open/close. Keep it until physical validation and a separate user decision. If it works, investigate Remote dispatch/mapping with Core-side delivery evidence. If it fails, inspect the Button registration/state or the actual menu API response according to where the failure occurs.

Tests workflow [#400](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49579646587) passed all 108 tests on exact commit `8b6a155815a64b1848082fed0ffc7b8a89d1b84b`. CI is not physical or live-device validation. The next work resumes when the user has Symphony VP running locally; capture evidence before implementation changes.


---

## Decision record — simulator coverage versus physical Remote diagnosis — 15 December 2026

1. The native OSD Remote remains the intended final interface; the temporary `.osd_menu` Button remains diagnostic and is not a replacement or approved permanent redesign.
2. Do not infer native Remote support from the simulator's `get_supported_entity_types` list. The inspected `uc-simulator` branch `feature/number-entity-support` at `736ee5c74682a65745eb0db4e387d9d4265f841f` advertises `remote`, but lacks Remote entity discovery, a Remote model/UI, and Remote command dispatch. Button support is implemented separately.
3. Treat this as a simulator coverage gap, not as the cause of the physical Remote failure. It explains why simulator testing cannot currently exercise the same path; it does not explain the physical Remote's `UNAVAILABLE` state or missing Home/Up handler receipts.
4. Before modifying Symphony's Remote implementation, compare it against the pinned UCAPI/Core Remote contract and obtain evidence identifying whether registration/state, Core physical mapping, or command dispatch is failing.
5. Physical validation is blocked because the user cannot currently start Symphony VP on the local Cube. No new live API or physical Remote evidence is available. Preserve the current implementation until the failure boundary is established.


---

## Superseding OSD physical mapping and temporary Button removal — 15 December 2026

The Remote 3's live `GET /api/cfg/device/button_layout` response confirms the dedicated hamburger Menu button identifier is exactly `MENU` (icon `uc:menu`, name `Menu`). The pinned UCAPI 0.8.0 `Buttons` enum includes `Buttons.MENU`.

The default Symphony OSD Remote mapping is therefore:
- `MENU` → `MENU` (guarded OSD toggle).
- `BACK` → `BACK`.
- `DPAD_UP/DOWN/LEFT/RIGHT` → `UP/DOWN/LEFT/RIGHT`.
- `DPAD_MIDDLE` → `OK`.
- `HOME` is intentionally not mapped.

The user's existing Movie Activity/Kodi physical assignments remain independent and are not overwritten by this integration default.

The temporary `.osd_menu` ButtonEntity was diagnostic only and is now removed. The single Remote entity already exposes the same guarded toggle and all navigation commands. The factory registers only the Remote; no second menu entity is intended. No OSD state sensor is added.

The user has confirmed that the physical Symphony Remote buttons work and the UC Simulator now supports the Remote entity. These facts supersede earlier entries describing physical Remote dispatch as unresolved or simulator Remote support as absent. Preserve historical entries as chronology, but do not use them as the current status.

---

## Current status and next task — 15 December 2026

This is the authoritative current checkpoint. Earlier investigation notes in this document are historical and are superseded wherever they describe a missing simulator Remote implementation, unresolved physical Remote dispatch, or the temporary diagnostic Button as current.

### Completed and validated

- The Symphony integration exposes one native OSD Remote entity.
- The Remote 3's actual `GET /api/cfg/device/button_layout` response confirms its dedicated hamburger button identifier is `MENU` (icon `uc:menu`, display name `Menu`).
- The integration default maps Remote 3 `MENU` to Symphony `MENU`; `HOME` is deliberately left unmapped.
- `BACK` maps to `BACK`; D-pad directions map to `UP/DOWN/LEFT/RIGHT`; `DPAD_MIDDLE` maps to `OK`.
- The temporary `.osd_menu` ButtonEntity, its registration, and its dedicated tests have been removed. The factory registers exactly one Remote. No OSD state sensor is planned.
- The user has physically tested the Symphony Remote buttons successfully.
- The user has now run the updated UC Simulator against the integration and reports that the Remote implementation works as expected.
- Tests workflow #414 passed compilation and all 105 tests on the then-current `tests-and-docs` test commit. The Remote runtime file was verified byte-identical across `feature-validation` and `tests-and-docs`.
- No change has been made to `main`; no release, tag, or manual ARM64 workflow was created.

### Current native Remote UI implementation

The existing `UI_PAGES` definition is already a single page named `OSD` with a 4-column × 6-row grid. It currently uses nine `type: text` items:

- MENU spans the entire top row.
- OPEN and CLOSE occupy the second row.
- UP / LEFT / OK / RIGHT / DOWN form a D-pad in the middle rows.
- BACK spans the entire bottom row.

This is only the initial functional layout. The next task is to redesign the on-screen page, not to revisit Remote command dispatch or physical button mapping.

### Next task: agree on a polished 4×6 layout

The user's intended direction is:
- Keep a 4×6 grid.
- Put BACK and MENU at the top.
- Use the five D-pad controls (UP, LEFT, OK, RIGHT, DOWN) in the bottom portion, arranged as a recognizable directional cross.
- Inspect how the pinned UCAPI / ucapi-framework code represents UI item types, icons, labels, locations, sizes, pages, and grid dimensions before proposing exact coordinates.
- Review examples from other integrations and confirm what Core/Remote 3 actually renders.
- Decide whether OPEN and CLOSE remain visible as separate controls, are placed elsewhere, or are omitted from the main screen. Do not silently remove commands; they remain available to Activities/simple-command integrations even if not shown on the dedicated page.
- Prefer clear directional icons if supported by the pinned library and device; confirm supported icon identifiers rather than guessing. Consider labels/accessibility and simulator rendering.
- The simulator's successful command-path test does not automatically prove pixel-perfect UI rendering on Remote 3. Keep simulator UI evidence and physical Remote display evidence distinct.

No implementation until the user agrees on the proposed layout. Do not alter command IDs, API behavior, physical mappings, Activity mappings, or add an OSD state sensor as part of the UI-only task unless separately approved.


---

## Approved OSD Remote screen layout — 15 December 2026

The user approved a two-page 4×6 layout.

- Primary `OSD` page: BACK and MENU icon buttons at the top; an icon-based directional cross below, with a larger 2×2 OK center.
- Secondary `Menu Controls` page: OPEN and CLOSE as large 2×2 text buttons.
- OPEN/CLOSE remain visible and usable, but are intentionally secondary because MENU covers the common toggle use case.
- All nine simple commands remain represented across the two pages. Command IDs, command dispatch, physical mappings, Activity behavior, API behavior, entity count, and the no-OSD-sensor decision are unchanged.
- Use the confirmed common Remote icon identifiers recorded in the layout implementation; do not add unsupported item types.

Implementation is limited to `UI_PAGES` in `intg_symphonyvp/remote.py`, with runtime changes on `feature-validation` and an exact runtime mirror on `tests-and-docs`. Focused test coverage belongs only on `tests-and-docs`. No change to `main`, releases, tags, or manual ARM64 workflow dispatch.


---

## Release workflow architecture — 16 December 2026

**Decision:** maintain two distinct build paths: a manual development/test build and an automatic official release build. The manual path defaults to `feature-validation`, rejects `main`, and uploads only a GitHub Actions artifact for optional local installation. It must not create Releases, attach release assets, or publish Docker images. The official path triggers only on `release.published`, checks out the exact release tag on `main`, runs the authoritative `tests-and-docs` suite, builds the ARM64 package once, and attaches that same-run artifact plus checksum to the GitHub Release.

**No tag-push trigger:** pushing a tag alone must not start an official release build. Pre-releases and normal releases both use the `published` event.

**No manual binary transfer:** GitHub Actions handles official release attachment. The user downloads a manual build artifact only when they want to install/test it locally.

**No silent overwrite:** official release publishing must fail safely if expected assets already exist; do not use `gh release upload --clobber`.

**Docker scope:** the audited Symphony VP workflow does not currently publish a Docker image. Do not add image publishing until its intended registry/image contract is confirmed. Do not infer that another repository's Docker release process applies here.

**Branch policy:** `main` remains production runtime/release only; `feature-validation` remains active runtime development and manual test-build source; `tests-and-docs` remains authoritative tests/docs plus byte-identical runtime mirror. Never merge `tests-and-docs` wholesale into `main`.

See [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md) for the detailed workflow inventory, requirements, and staged implementation plan. This decision authorizes documentation and design, not workflow dispatch, release/tag creation, merges, or workflow deletion.


---

## Decision — release-first workflow implementation (16 December 2026)

The user approved the release-first implementation. The official GitHub Release path is the primary goal; the manual development build is secondary.

Implemented:
- Shared package/test/build workflow: `.github/workflows/package-arm64.yml` on `tests-and-docs`.
- Official production caller: `.github/workflows/release-arm64.yml` on `main`, triggered only by `release.published`.
- Manual development dispatcher: `.github/workflows/test-build-arm64.yml` on `main`, default source `feature-validation`, read-only and artifact-only.

The manual dispatcher is on the default branch because GitHub requires `workflow_dispatch` workflow files to exist on the default branch. It does not package the main runtime; the shared workflow checks out the requested source and rejects commits already contained in `main`.

The release publisher consumes the exact same-run package artifact, has the only `contents: write` permission, verifies the local checksum, never uses `--clobber`, preserves already-existing byte-identical assets, fails on conflicting assets, and downloads/verifies both final release assets. The build manifest is retained in the Actions artifact and is not attached to the public Release.

No Docker publishing is added. v0.3.0, tags, and existing Release assets remain untouched. No workflow dispatch or production release run has been executed. Legacy duplicate packaging workflows remain until replacement validation and separate cleanup approval.


## Decision — leave v0.3.1 published and close release-workflow work (16 December 2026)

The user decided to leave v0.3.1 as published because it contains the same runtime code as v0.3.0. It remains the release-pipeline validation release; do not change its GitHub prerelease flag, tag, assets, or notes. The official release workflow [#49899909000](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49899909000) completed successfully, including tag validation, package/tests, and same-run asset publication. The archive and checksum sidecar are present on the Release; archive SHA-256 is `7f80c2c41e9ece45ff5633b4cb2c271cdeb41d61832ea53e1d67748f947da115`. Authoritative Tests [#49902606187](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49902606187) passed. No further build, tag, release, or dispatch is needed. Keep the branch policy and retain legacy packaging workflows unless separately approved for deletion.


## Decision — guarded Dashboard Toggle command (16 December 2026)

Add DASHBOARD_TOGGLE to the existing first-class Symphony VP OSD Remote, alongside the unchanged deterministic DASHBOARD_OPEN and DASHBOARD_CLOSE commands. Do not create another Remote entity or an OSD state sensor.

### State interpretation and behavior

Symphony VP v0.9.4 GET /api/menu distinguishes the Dashboard by the combination open: true and page: "dashboard"; open: true alone is insufficient. Regular controller pages report their page name, while the box's own first page can report owner: null and page: null. The Dashboard reports owner: null and page: "dashboard".

- If open is true and page is exactly "dashboard", call POST /api/menu/close.
- If the menu is closed, or another OSD page is open (including the box's own page where page is null), call POST /api/menu/open with {"page":"dashboard"}.
- Opening Dashboard while another OSD page is displayed replaces that page. The previous page is not restored when Dashboard is closed. This is confirmed by the v0.9.4 vposd.Menu.open_dashboard() implementation, which sets the displayed page to Dashboard and clears its navigation stack.
- Require a dictionary response, a real boolean open, and a present page whose value is null or a non-empty string. A closed response must have page: null. Missing, malformed, or inconsistent state fails without an action.
- Serialize the state read and resulting action under the existing _menu_lock, shared with MENU and explicit OSD/Dashboard operations.
- Never blindly retry a state-changing request after HTTP 503, timeout, or another ambiguous failure.

The toggle is Dashboard-specific: it does not close an unrelated OSD page. It replaces that page with Dashboard. Existing explicit OPEN/CLOSE remain deterministic and available for Activities.

### Remote UI

Add a visible DASHBOARD_TOGGLE text control at the top of the existing Menu Controls 4×6 page, spanning 4×2 cells. Keep explicit OPEN and CLOSE beneath it, each 2×2. Leave the primary Navigation page, physical button mappings, entity count, and Activity command model unchanged.

Runtime implementation belongs on feature-validation; mirror runtime files byte-for-byte to tests-and-docs. Tests and engineering documentation remain authoritative on tests-and-docs. main, v0.3.1, its tag, and its assets remain untouched. No release/build dispatch is authorized by this feature request.

## Dashboard Toggle implementation status — 16 December 2026

The guarded Dashboard Toggle policy and visible Menu Controls placement are implemented on feature-validation and mirrored byte-for-byte to tests-and-docs. The 17 runtime files under intg_symphonyvp/ have matching Git blob SHAs across those branches.

Tests workflow [#49929294547](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49929294547) passed compilation and all 120 unit tests on exact tests-and-docs commit fbe33772ea320b9d4b5c60d04e2badb7486d2e6d. No release, tag, ARM64 build, or main-branch modification was made. Simulator and physical Remote/live-device validation remain separate.


## Decision — follow the authoritative test-suite branch in manual development builds (16 December 2026)

The manual ARM64 Development Build dispatcher on `main` must follow `tests-and-docs` for its test suite instead of pinning a fixed test-suite commit. This prevents future test additions from being silently omitted from development-build validation. The selected runtime source remains independently configurable, with `feature-validation` as the normal source.

The dispatcher now supplies `tests_ref: tests-and-docs`. The reusable package workflow records the resolved checkout SHA in the job summary and build manifest (`test_suite_ref` and `test_suite_sha`), so each artifact still identifies the exact test code used. Keep the reusable package workflow itself pinned to an immutable commit. Validate the new moving-branch behavior in the next approved development build; no build was dispatched as part of this change.

