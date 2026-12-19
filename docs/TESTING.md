# Current validation checkpoint — v0.3.3 candidate (18 December 2026)

This section supersedes the older version and test-count summaries below where they conflict.

## Authoritative current state

| Branch | HEAD | Role |
|---|---|---|
| main | e4aa902715b456c0e6e8e9e2a422ac352887bc5f | Production runtime/release workflow |
| feature-validation | c2aacb7936a22aa10af5a6b21fe2f9adc2c0d4fd | Runtime development; version 0.3.3 |
| tests-and-docs | Documentation-only checkpoint updates after validated baseline 7b16d8c810b80272383a564bcb03c2d4e1a6d5c3 | Authoritative tests/docs and runtime mirror |

Tests workflow [#50420681078](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/50420681078) completed successfully on the exact tests-and-docs HEAD. Source compilation passed and the job log reports **Ran 127 tests**. The runtime files were verified byte-identical between feature-validation and tests-and-docs (17/17).

## Candidate fixes covered by the test baseline

- SSE reconnect backoff is reset only after a stream has remained active for at least 30 seconds.
- Numeric tune schema validation rejects booleans, non-finite values, invalid ranges, and non-positive steps.
- Web View fallback URL construction uses the configured server port.

The latest CI run establishes automated coverage only. It does not establish live processor behavior or physical Remote behavior.

## Explicitly deferred / not validated

At the user's direction, the following will not be performed now:
- Live Symphony VP /api/live cadence/heartbeat observation during idle and active processing.
- Live Compare freshness threshold behavior checks.
- Physical Remote smoke testing of the three candidate fixes.

Do not mark these as passed or as CI coverage. No ARM64 package for this candidate has been built/installed. Native OSD page visual validation is a separate item tracked in NATIVE_OSD_MENU.md.

## Release/promotion status

The latest published release is v0.3.2. Draft promotion review [PR #14](https://github.com/joemacjr92/uc-intg-symphonyvp/pull/14) is open from release/v0.3.3-runtime-promotion with exactly the three runtime files and two version metadata files. No PR workflow run or status checks were returned. No merge, ARM64 build dispatch, tag, or release publication has been performed or authorized by this checkpoint.

---

# Validation and release guide — Symphony VP integration

**Current workflow checkpoint:** The redesigned manual ARM64 development path passed run [#49890471466](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49890471466). Official release-publisher end-to-end validation remains outstanding. The v0.3.0 tag, pre-release, and assets are not to be modified. Historical feature-validation records below are retained for engineering context; the current workflow status is summarized at the end of this document and fully detailed in [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md).

## Current authoritative branch and CI baseline

See [HANDOFF.md](HANDOFF.md) for the complete release handoff and branch guardrails.

| Branch | HEAD | Role |
|---|---|---|
| `main` | `ca7649dde979bbf155d84f3103afe02e88f8d3a4` | Published v0.2.0 runtime and production release workflow |
| `feature-validation` | `dd6be423e18b1cdc9933602b06fb66a8f149d8d1` | Runtime branch containing Dashboard overlay commands |
| `tests-and-docs` | Current documentation branch HEAD (recheck live); validated runtime/test baseline: `f1fb2555be1eb5dcb6b6660ae537c8e1d19e5b6b` | Authoritative tests/CI/docs and runtime mirror |

- All 17 runtime files are byte-identical between `feature-validation` and `tests-and-docs`.
- Compared with `main`, only `device.py` and `remote.py` under `intg_symphonyvp/` differ, representing the intended Dashboard overlay commands.
- Tests workflow [#49859303879](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49859303879) passed on exact `tests-and-docs` HEAD `f1fb2555be1eb5dcb6b6660ae537c8e1d19e5b6b`: dependency installation, source compilation, and **111 unit tests**.

## Dashboard overlay feature — validation record

Implemented:
- `DASHBOARD_OPEN` calls `POST /api/menu/open` with `{"page":"dashboard"}`.
- `DASHBOARD_CLOSE` calls `POST /api/menu/close`.
- Both commands are dispatched through the existing OSD Remote and shared device/API layer.
- No new Remote entity, Button entity, state sensor or visible OSD UI control was added.
- Existing nine commands, two-page layout, physical mappings and Activity behavior remain intact.

Automated tests cover API request details and success/failure handling, and direct simple-command dispatch. All 111 tests passed.

Simulator:
- UC Simulator two-Remote regression test is on `joemacjr92/uc-simulator`, branch `tests-and-docs`, commit `1510f0cbddad5d73ae042090dc673d6fbfe5b0ba`.
- Simulator CI [#49874674897](https://github.com/joemacjr92/uc-simulator/actions/runs/49874674897) passed all **60 tests** and syntax validation.
- User confirmed that with two registered test devices the Dashboard buttons were present and worked. The multi-Remote concern is resolved for the simulator test setup.

Still separate / outstanding:
- Physical Remote validation of the new Dashboard commands: not recorded.
- Live Symphony VP validation via physical Remote: not recorded.
- ARM64 package build/install for this feature: not performed.
- Tag/release and release asset publication: not performed.

## Release gates

- [x] Dashboard overlay API behavior implemented on `feature-validation`.
- [x] Runtime mirror verified byte-identical on `tests-and-docs` (17/17 runtime files).
- [x] Integration unit tests and compilation passed (111 tests; Tests #49859303879).
- [x] Simulator two-Remote regression test added and passed (Simulator #49874674897; 60 tests).
- [x] User confirmed Dashboard buttons were found and worked in the simulator with two registered test devices.
- [ ] Confirm release version and update `driver.json` + `pyproject.toml` consistently.
- [ ] Review release notes and README against the exact release candidate.
- [ ] Review and approve runtime-only promotion from `feature-validation` to `main`.
- [ ] Confirm final Tests CI passes against the authoritative final runtime/test state.
- [ ] Decide/record whether physical Remote validation is required before publication; do not mislabel simulator evidence.
- [ ] Build and validate ARM64 package from the exact approved `main` release commit.
- [ ] Create the version tag only after explicit approval; verify tag SHA.
- [ ] Publish the GitHub Release only after the tag build succeeds; verify archive and checksum assets.
- [ ] Update the release tracker with exact commit, workflow, artifact, checksum and release URLs.

## Production release workflow behavior

The production workflow is `.github/workflows/release-arm64.yml` on `main`:
- Tag push (`v*`) runs metadata validation, authoritative tests from `tests-and-docs`, ARM64 build, archive validation, checksum generation and artifact upload.
- Publishing a GitHub Release for the tag triggers a separate run that builds the package for the release tag and attaches the archive and checksum to the Release.
- Manual dispatch requires an explicit `target_ref`; it builds/tests the selected ref but does not attach release assets.

Review the workflow's two-event behavior before the release. A successful tag-push artifact run alone does not mean assets are attached to the published GitHub Release.

---


**Historical checkpoint:** 14 December 2026 — P5 release preparation for v0.1.0. The dated baseline and checklist entries below are retained as engineering history.

---

**Historical checkpoint:** 14 December 2026 — P5 release preparation for v0.1.0. The dated baseline and checklist entries below are retained as engineering history; see the current test-ownership baseline at the end of this document.

This plan distinguishes implementation, automated coverage, simulator testing, physical Remote testing, and live-device verification. A passing unit suite or package build is not a substitute for physical validation.

## Current baseline

- `main`: `3a516079c158f56d74f617a5e9a77beae05fe896` (P5 release-preparation head; exact-head Tests #262 passed).
- `feature-validation`: `c2a86e7a73ffef449275b0a4bc7605f5a22297c6` (runtime-only branch through Priority 4).
- `tests-and-docs`: `70f441cdba2120401bd4797156674116d2c72ffb` (tests, workflows, mirrored runtime, development docs).
- Tests run #124 and ARM64 Test Bundle #88 both passed against exact commit `54fbada6b4d15485cc11ae7857da421970615936`.

Implemented runtime areas:

- 31 curated native sensors.
- Active Profile selector and Compare action (currently starts the 30-second bypass; early stop is not yet integrated).
- Curated schema-driven profile tuning and processor controls.
- Shared API client and `/api/live` SSE telemetry/recovery.
- Configurable Symphony API port, default 80.
- Embedded read-only Live Dashboard and Remote Web View entity.

## Validation evidence

- Priority 2.1 Tests run **#94** (ID `49314760650`) passed all **33 unit tests** on exact commit `1b275bf46c0b34c7cca698269e92933020e7193a`.
- Priority 2.1 ARM64 Test Bundle run **#58** (ID `49314760668`) passed on that same commit, including ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload.
- Tests run **#124** (ID `49322124519`) passed compilation and the full **35-test** suite on exact commit `54fbada6b4d15485cc11ae7857da421970615936`.
- ARM64 Test Bundle **#88** (ID `49322124501`) passed on the same commit, including ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload.
- The test branch's runtime `device.py` is byte-identical to `feature-validation` at this checkpoint (blob `c49d881fe9a005e18bbd8a430df1c53b45949ae4`).
- An initial physical Remote smoke test previously succeeded for several sensors and Web View launch. It did not exercise the Priority 1.1–1.3 hardening scenarios.
- The user has live-device/physical-Remote verified initial offline startup and established-connection recovery, and has also verified external settings synchronization. See the final validation-closure section below for authoritative statuses; remaining physical checks were explicitly deferred/skipped by user choice.

## Priority 1 — connection and write correctness

**Status: implementation and automated regression coverage complete.**

These are release blockers. Implement each with focused regression tests before moving on.

### 1. Recover when the processor is unavailable at initial connection

- [x] Allow native entities to be created while the processor is offline by retaining/caching the last known schema and using it for entity registration.
- [x] Add a per-device retry/recovery loop for initial API discovery and connection.
- [x] Retry after wake/subscribe without relying on a single immediate attempt; use bounded backoff so slow Wi-Fi and a processor that boots later can recover.
- [x] Ensure a successful later connection refreshes status, schema/settings as appropriate, and updates entity availability.
- [x] Test boot with processor off, processor becoming available later, slow connection, repeated failures, and recovery without another Remote subscribe/wake event.

### 2. Serialize concurrent control writes

- [x] Add a per-device write lock around the complete read-current-value → calculate-next-value → write sequence for increment/decrement controls.
- [x] Ensure concurrent presses cannot calculate from the same stale value and silently overwrite one another.
- [x] Report success only when the corresponding write succeeds; preserve clear error behavior.
- [x] Add a regression test with five concurrent brightness increments and assert the cumulative change is correct (five increments of 0.25 should total 1.25).

### 3. Prevent duplicate live connections

- [x] Add a per-device connection lock in the `connect()` override so concurrent wake and subscribe calls cannot both establish an SSE stream.
- [x] Make the connection operation idempotent across in-progress and already-connected states.
- [x] Ensure cancellation/failure releases the lock and allows a later retry.
- [x] Add concurrency, failure, and cancellation tests; concurrent calls establish one discovery sequence and one live stream.

## Priority 2 — external state synchronization and dashboard behavior

### 4. Refresh settings changed outside the integration

- [x] Treat `/api/live` as telemetry only; it does not carry profile/settings changes.
- [x] Refresh `/api/settings` on a roughly five-second cadence so profile changes made on the processor are reflected on the Remote.
- [x] Keep the settings refresh task separate from the SSE telemetry stream, using the existing shared API client/session, with request timeout/error handling and cancellation on offline/disconnect.
- [x] Avoid overlapping refresh requests; serialize refresh with control writes, validate responses, and retain last-known-good settings on transient failures. The device remains available with cached settings while refresh retries are logged.
- [x] Add regression tests for an external profile change, failed refresh, recovery, single-flight behavior, and task cleanup. All 33 unit tests pass in CI.
- [x] Update the earlier no-frequent-polling decision narrowly: retain SSE for high-rate telemetry, but accept a low-rate settings refresh because the stream does not publish settings changes.

### 5. Dashboard heartbeat and event-aware native update control

**Status: implemented and automated-CI tested.**

- [x] Send a named dashboard SSE heartbeat every two seconds, including when processor telemetry is unchanged.
- [x] Track dashboard stream activity separately from telemetry changes so an idle but healthy connection does not show stale data.
- [x] Coalesce routine native entity updates to approximately one per second using a per-device scheduler.
- [x] Publish input-section, output-section, processing, engine-running, and connection/availability transitions immediately. Multiple important transitions inside one interval are all published.
- [x] Preserve full-rate telemetry ingestion, latest in-memory status, and dashboard fanout. The SSE consumer is never delayed by native entity throttling.
- [x] Publish the latest complete status snapshot after coalescing routine measurements.
- [x] Add regression tests for idle heartbeat, routine coalescing/latest-value delivery, and repeated input transitions inside the interval.
- [x] Tests #124 and ARM64 Test Bundle #88 both passed on exact commit `54fbada6b4d15485cc11ae7857da421970615936`.

## Priority 3 — Web View and lifecycle resilience

- [x] Catch invalid `UC_SYMPHONY_WEBVIEW_URL` configuration in `create_webview`; a bad optional Web View URL logs a warning and suppresses only the Web View entity, leaving native sensors/controls registration independent.
- [x] Call `unregister_device()` when a configured device is actually removed; regression tests verify route/state cleanup and subscriber closure while ordinary disconnect preserves registration.
- [x] Add regression tests for invalid/valid URL overrides, P3.2 device-removal cleanup, dashboard bind-failure isolation, and two-device HTTP/SSE routing, telemetry isolation, and removal lifecycle.
- [x] Add an optional Embedded Web Control HTTP port field to the integration setup/configuration flow; default it to `9990`.
- [x] Validate the configured dashboard port as a whole number from `1` through `65535`. Do not attempt a setup-time connection or bind test: the embedded server is not running during setup.
- [x] Persist the selected dashboard port as integration-level configuration shared by all configured Symphony VP devices.
- [x] At runtime, bind the embedded server to the configured port; this bind is the definitive availability check.
- [x] If the port is occupied or the server otherwise fails to start, log the failure and continue native integration startup without advertising the Web View entity.
- [x] Ensure the Remote-advertised Web View URL uses the actual configured dashboard port, including when a published URL override is used.

## Priority 4 — setup and API validation

**Status: implementation, focused regression coverage, and automated CI complete.**

- [x] Normalize setup host input by trimming whitespace, accepting an optional `http://` scheme, and removing trailing slashes.
- [x] Reject unsupported schemes, paths, credentials, query/fragment components, embedded ports, malformed IP literals, and invalid hostnames with useful setup errors.
- [x] Handle bare and bracketed IPv6 literals; the shared API URL builder adds brackets where required.
- [x] Require `api_version` to be exactly integer `1`; missing, unsupported, boolean, floating-point, and string values are rejected.
- [x] Add focused tests for hostname, IPv4, bare/bracketed IPv6, whitespace, scheme/trailing-slash normalization, invalid hosts, IPv6 probe URLs, and API-version mismatch.
- [x] Preserve strict Symphony API port validation as a whole number from 1 through 65535.

## Priority 5 — release engineering and cleanup

### Release path and branch policy

- [x] Move automated Tests CI onto `main`; retain development documentation and the manual ARM64 Test Bundle on `tests-and-docs`.
- [x] Add the tag-triggered ARM64 release workflow on `main`. It builds and validates the exact tag, uploads the archive/checksum as workflow artifacts, and attaches them when the matching GitHub Release is published. It does not create tags or Releases.
- [x] Ensure normal Tests CI runs on `main`; the exact release-candidate head passed Tests workflow #287.
- [x] Validate the ARM64 archive layout, executable permissions, `driver.json`, and packaged dashboard assets in the successful manual release-package build. A tag-triggered build remains a separate, not-yet-run release gate.
- [x] Complete physical Remote package install/upgrade and package lifecycle validation. The user reported the package lifecycle test passed; do not infer additional individual test cases beyond that confirmation.

### Repository and documentation cleanup

- [x] Add the MPL-2.0 `LICENSE` file and align package metadata and README.
- [x] Audit and remove the obsolete root `web-control/` prototype, including `index.html.old`; confirm it is not used by packaging or runtime.
- [x] Remove obsolete `docs/WEB_CONTROL_PROMPT.md`.
- [x] Rewrite the README as user-facing release documentation with installation/update instructions and a concise feature/configuration overview.
- [x] Pin `aiohttp` to the exact tested version `3.14.5`; `requirements.txt` and `pyproject.toml` also pin `ucapi==0.8.0` and `ucapi-framework==1.10.0`.
- [x] Confirm `driver.json` and `pyproject.toml` agree on version `0.1.0`; the public README describes the 0.1.0 candidate. The tag/release has not yet been created.

## Final physical Remote validation

The following physical checks have explicit outcomes. Do not convert unperformed checks into passes or repeat checks the user deliberately deferred.

- [x] Start the integration while Symphony VP is unreachable; cached-schema entities register and recover automatically when the processor comes online. Initial `UNKNOWN` is expected until status is received.
- [x] Block the network path after an established connection; entities become `UNAVAILABLE` and recover automatically after access is restored, without integration restart or Remote reload.
- [ ] NOT VERIFIED — put the processor into standby and wake it; verify recovery without another subscribe event.
- [x] Change the active profile through the Symphony VP web UI; the Remote reflected the change in approximately 2–3 seconds (physical P2.1).
- [ ] DEFERRED TO PRODUCTION — physical rapid repeated brightness increments. Automated regression coverage exists; no physical pass is claimed.
- [ ] DEFERRED TO PRODUCTION — physical idle dashboard heartbeat verification. Automated regression coverage exists.
- [ ] DEFERRED TO PRODUCTION — physical event-aware/coalescing behavior verification. Automated regression coverage exists.
- [ ] NOT VERIFIED — invalid optional Web View configuration on the physical Remote. Automated factory-level regression coverage exists.

## Release gate

- [x] Full automated suite and compilation pass on the exact release candidate: Tests #287, run ID `49362188491`, passed all 75 tests on `main` commit `4d230b055ac7a7a16f969411efa30e1baa1ad4cd`.
- [x] Tests CI is active on `main`; the tag-triggered ARM64 workflow is implemented and configured to test/build the exact tag.
- [x] Manual ARM64 package build and archive validation passed. Artifact `release-package-0.1.0` (ID `16798381147`) has SHA-256 `88b149fcbf1566d86573420c3a87dbae1651fc6bea2610d078f7af5c4237a197`.
- [ ] NOT RUN — tag-triggered ARM64 build. The manual build is not a substitute for this release event.
- [ ] NOT ATTACHED — archive and checksum are not yet attached to a GitHub Release. The manual workflow artifact is not a published release asset.
- [x] ACCEPTED BY USER — simulator validation was not performed; standby/wake and invalid optional Web View physical checks remain unverified. The explicitly deferred physical P1/P2 checks remain deferred to production. These are disclosed scope limitations, not passes.
- [x] Release notes drafted in `docs/RELEASE_NOTES.md`, including implemented functionality and known limitations.
- [ ] PENDING SEPARATE EXPLICIT APPROVAL — create tag `v0.1.0` and publish the matching GitHub Release. Do not create either as part of documentation work.

## Commands

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python -m compileall -q intg_symphonyvp tests
python -m unittest discover -s tests -v
```

Record results against the exact commit tested. Use **Not tested**, **Pass**, **Fail**, or **Blocked** for individual checks, and retain logs/API responses for failures.


## Implementation log — Priority 1.1 (14 December 2026)

**Offline startup/schema recovery — implementation and automated regression coverage complete; simulator and physical validation remain outstanding.**

Runtime changes remain isolated to `feature-validation`:

- `d5e88715effdc4f1ae9ba3f8d203375e7b3a2d6e` adds the persisted per-device `schema_cache` configuration field.
- `31789aad8712d3d9c50097aaf8d9aa7a62e8ed2b` initializes the device from that cache, retains it across disconnects, allows the pinned `PollingDevice` worker to start after unavailable initial discovery, and retries discovery with bounded exponential backoff (1–30 seconds).

Regression coverage is maintained on `tests-and-docs`, with matching runtime files so CI exercises the same implementation:

- `953a719c02f87ba55e7b50bbb1f97fe874e901ff` covers repeated offline attempts and verifies recovery creates only one live SSE stream.
- `7f30b969da6d752e9f43691e0a4cbe1a5beb9be7` verifies schema-derived tune controls are built from the persisted schema cache.
- `d145506b90f42f3561978ccf8517bb206e37017e` exercises the pinned framework's `async_add_configured_device()` path and verifies the cached brightness entity is registered while the processor is offline.
- `bf8fbc0af26c381939a4348fb6c5795b4481795b` adds a slow initial-discovery test.
- `e9dc539879922409a5562d1fc2513530a26124de` verifies the cached entity is unavailable while offline and becomes available after automatic recovery, without another connect or subscribe call.

**Automated validation:** GitHub Actions Tests run **#60**, ID `49310282853`, passed on exact current branch head `a40f61ef4cfce056d3f63c3718f982c401ad0a8c`. Dependency installation, `compileall`, and the full unit-test suite passed using Python 3.11 and the repository-pinned UCAPI dependencies. ARM64 Test Bundle run **#24**, ID `49310282827`, also passed on that exact commit: test/compile, ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload all succeeded.

**Still not tested:** Unfolded Circle simulator, physical Remote, and recovery against the user's live Symphony VP processor. The final physical Remote checklist remains a release gate; automated success does not substitute for that validation.

Priority 1.1 automated coverage is complete. Proceed to Priority 1.2 (concurrent control-write serialization) while keeping physical validation outstanding.


## Implementation log — Priority 1.2 (14 December 2026)

**Concurrent control-write serialization — implemented and covered by passing CI.**

Runtime changes remain isolated to `feature-validation`:

- `6a0acbed15c176766cd2a52f5c871d4764634b3c` adds a per-device `asyncio.Lock`, serializes absolute profile writes, and introduces an atomic numeric adjustment operation. The lock encloses the latest-value read, step calculation/rounding, validation, and API write.
- `c5dd4ded02f650832585775ce828c5a97c28efe7` routes NumberEntity increment/decrement commands through that device-level atomic adjustment. Absolute SET_VALUE remains supported and is serialized against adjustments. API exceptions retain the existing logged failure path; a failed write returns a server error and the async context manager releases the lock.

Tests and documentation remain on `tests-and-docs`; matching runtime files are mirrored there for CI. New tests in `tests/test_tune.py` issue five simultaneous +0.25 brightness commands from 0.5 and assert five successful writes and a final value of 1.75 (cumulative +1.25). A focused failure test forces the first API write to fail, verifies the lock is released, and confirms a subsequent adjustment succeeds.

GitHub Actions Tests run **#75** (ID `49312196573`) passed on exact commit `01c4e6417ba5445a029ace9ac8c0b3d8e3fc56f3`: dependency installation, compilation, and all **32 unit tests** passed. This includes the five-way brightness increment, failed-write/lock-release, concurrent connection, failure retry, cancellation retry, and offline-recovery tests. ARM64 Test Bundle run **#39** (ID `49312196300`) also passed against that same exact commit, including PyInstaller build, Remote bundle preparation, archive creation, and artifact upload. Simulator and physical Remote validation remain outstanding.


## Implementation log — Priority 1.3 (14 December 2026)

**Connection idempotence and duplicate SSE prevention — implemented and covered by passing CI.**

Before changing the lifecycle, the exact source for the pinned `ucapi-framework==1.10.0` tag (`v1.10.0`) was inspected. Its `PollingDevice.connect()` checks `_poll_task` before awaiting `establish_connection()`, then creates the polling task after that await. There is no lock spanning the check and await. Two concurrent calls can both pass the initial check and both start poll loops. The framework's existing check is sufficient for sequential repeated calls after a poll task exists, but not concurrent first-time calls.

Runtime change remains on `feature-validation`:

- `b101fe2ae4e190e2a609afc883debee7540f06f4` adds a per-device `_connect_lock` and overrides `connect()` to hold it across the complete framework connection operation. The framework's existing idempotence check is preserved; the second caller waits and then observes the first caller's active poll task. The async context manager releases the lock on setup failure or cancellation.

Regression tests on `tests-and-docs` cover simultaneous connect calls (one discovery call and one SSE stream), failure followed by retry, and cancellation followed by retry. Matching runtime files are mirrored to the test branch.

GitHub Actions Tests run **#75** (ID `49312196573`) passed on exact commit `01c4e6417ba5445a029ace9ac8c0b3d8e3fc56f3`; all 32 tests passed, including the three Priority 1.3 lifecycle regressions. ARM64 Test Bundle run **#39** (ID `49312196300`) also passed against that same commit, including the ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload.


### CI follow-up note

The first run after adding the Priority 1.3 tests exposed a timing assumption in the pre-existing offline-recovery test: `PollingDevice.is_connected` becomes true when its worker starts, before the worker has necessarily opened the SSE request. The test now waits explicitly for the test server to observe the stream before asserting it exists. The corrected full suite passed on `01c4e6417ba5445a029ace9ac8c0b3d8e3fc56f3`.


## Current next steps

See [HANDOFF.md](HANDOFF.md) for the exact next-chat scope and operating constraints. Priorities 1.1–1.3 and 2.1–2.2 are implemented and automated-CI tested. The next planned work is simulator and physical Remote validation; do not merge to `main` or tag a release without explicit approval.



## Implementation log — Priority 2.1 (14 December 2026)

**External settings synchronization — implemented, regression-tested, and CI-passing.**

Runtime changes are isolated to `feature-validation` and mirrored byte-for-byte to `tests-and-docs`:

- A dedicated per-device task refreshes `GET /api/settings` every five seconds while the processor is live. The high-rate `/api/live` SSE path remains unchanged.
- The task uses the existing shared API client/session and awaits each request before starting the next, so refreshes cannot overlap.
- Refresh and all control writes share the per-device write lock. This prevents an in-flight settings read from overwriting a newer profile or processor write response.
- A response is validated before replacing cached settings. HTTP/transport/validation failures are logged and retain last-known-good settings; the task retries on the next interval.
- Entity/dashboard updates are published only when the settings payload changes.
- The task is cancelled and awaited on SSE loss and explicit disconnect before the shared API session is closed.

Regression coverage added in `tests/test_device.py` for externally changed active profiles, transient HTTP failure with last-known-good retention, recovery after failure, no overlapping refresh requests, and task cleanup. GitHub Actions Tests run #94 and ARM64 Test Bundle run #58 both passed on exact commit `1b275bf46c0b34c7cca698269e92933020e7193a`; all 33 tests passed and the ARM64 bundle was created successfully.

Simulator and physical Remote validation remain separate outstanding release gates.


### Priority 2.1 CI evidence update

- GitHub Actions Tests run **#93** (ID `49314728725`) passed on commit `64ec738e8f230c19b3a80758683ab570b34bb478`; all **33 unit tests** passed, including the new external settings refresh lifecycle test.
- GitHub Actions Tests run **#94** (ID `49314760650`) passed on `1b275bf46c0b34c7cca698269e92933020e7193a`; the workflow log confirms **33 tests**, all successful.
- ARM64 Test Bundle run **#58** (ID `49314760668`) passed on that same commit. The ARM64 PyInstaller build, Remote install bundle preparation, archive creation, and artifact upload all succeeded.
- The automated tests validate external profile changes appearing in the cached settings, transient HTTP failure retaining the last-known-good settings, recovery after failure, no overlapping refreshes, and task cancellation/restart across disconnect and SSE recovery.


## Latest verified checkpoint — 14 December 2026

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` (unchanged).
- `feature-validation`: `2be696c7c80703fc81baaaf2d9b3bcedd84cab75` (runtime through Priority 2.1).
- `tests-and-docs`: `a07a159583158b5983b982ee3be3bccda7306726` before this documentation refresh.
- Runtime `intg_symphonyvp/device.py` matches between `feature-validation` and `tests-and-docs`, blob `c49d881fe9a005e18bbd8a430df1c53b45949ae4`.
- Tests #104 (ID `49315333649`) and ARM64 Test Bundle #68 (ID `49315333650`) both passed against the exact `tests-and-docs` head above.
- Priority 2.1-specific evidence: Tests #94 and ARM64 bundle #58 both passed against `1b275bf46c0b34c7cca698269e92933020e7193a`; all 33 tests passed.
- Simulator and physical Remote validation remain outstanding, including external profile change propagation.


## CI follow-up — offline recovery test discrepancy resolved

The historical failures and their resolution are documented immediately below. Tests #112 and ARM64 Test Bundle #76 both passed on the corrected test commit `063c6a70872a5994ec46356ce84b7a1038e0dff9`. No runtime change was needed.


## CI discrepancy investigation — 14 December 2026

- Tests #107 failed in `test_goes_offline_and_recovers`; the same test failure caused ARM64 Test Bundle #75 to stop during its preliminary unit-test job, before the bundle build.
- Tests #111 passed all 33 tests on exact source commit `2d6882aaad5459be77249b8de7dfcd867d836684`, which was also the source commit for ARM64 run #75. The runtime and test blobs were unchanged, so the different outcomes are consistent with a timing-sensitive assertion rather than a source-code difference.
- Root cause in the test synchronization was identified: the test treated `device.is_connected`, settings worker creation, and an entity update as proof that the replacement SSE request had reached the server. Those occur earlier in the lifecycle.
- Corrected `test_goes_offline_and_recovers` to wait explicitly until the mock server observes its second `/api/live` request, then assert one active stream. Test-only commit: `063c6a70872a5994ec46356ce84b7a1038e0dff9`.
- Tests run #112 (ID `49318032205`) passed all 33 tests on exact corrected commit `063c6a70872a5994ec46356ce84b7a1038e0dff9`.
- ARM64 Test Bundle run #76 (ID `49318032426`) passed on the same commit, including compilation, all unit tests, ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload.
- The discrepancy is resolved as a test synchronization race; no runtime change was required. The suite is green on the corrected commit.


## Live physical Remote / Symphony VP validation — 14 December 2026

**Outage and recovery: PASS.** The user blocked access to Symphony VP at `10.0.0.56:19082` while leaving the integration and Remote running. The integration stayed up; native entities remained registered and correctly changed to `UNAVAILABLE`. The Live Dashboard remained accessible and retained the last information received. Restoring access led to automatic recovery in approximately five seconds; native values and dashboard telemetry resumed without restarting the integration or reloading the Remote.

**Offline startup and recovery: PASS.** With Symphony VP still unreachable, the user stopped and restarted the integration. The web-control server and UC driver started, cached-schema entities appeared on the Remote, and the dashboard was available but empty. Entities initially showed `UNKNOWN`, which is accepted as the UC convention when no status has yet been established. Once access was restored, all native sensors and profile/tuning controls populated automatically. No restart or resubscribe was required.

**Interpretation / scope:**
- `UNKNOWN` during initial offline startup is expected; it is not a defect. Do not change it to `UNAVAILABLE` or add a synthetic status update.
- An established connection that subsequently drops correctly produces `UNAVAILABLE`.
- An empty dashboard on offline startup is expected because no last-known telemetry snapshot is persisted. Dashboard persistence is not part of this validation and should not be added without separate authorization.
- This live test covers P1.1 recovery behavior and established-connection outage recovery. It does not cover P1.2 concurrent writes, P1.3 duplicate-connect race, P2.1 external settings refresh, or the detailed P2.2 heartbeat/coalescing requirements.
- No runtime changes were made for this validation.


## Validation closure — 14 December 2026 (user-directed scope)

This section is authoritative over earlier forward-looking physical-validation checklists in this document. The user has ended the current physical validation effort; do not keep the following items as prerequisites for the next development step. If a related issue appears in production, investigate and fix it then.

| Validation item | Final status | Evidence / notes |
|---|---|---|
| P1.1 — startup while Symphony VP is offline and automatic recovery | **PASS** | Cached-schema entities registered; initial `UNKNOWN` was expected; recovery populated entities without restart or Remote reload. |
| P1.1 — established connection outage and recovery | **PASS** | Entities became `UNAVAILABLE`; dashboard remained accessible; recovery took approximately five seconds without restart or Remote reload. |
| P1.2 — rapid brightness increments on physical Remote | **DEFERRED to production** | Automated regression test covers five concurrent +0.25 increments; no physical test claimed. |
| P1.3 — connection idempotence on physical Remote | **SKIPPED** | Automated tests cover concurrent connect, failure retry, and cancellation retry; physical race not exercised. |
| P2.1 — external profile/settings synchronization | **PASS** | Profile changed in Symphony VP web UI appeared on Remote in approximately 2–3 seconds, without manual refresh or restart. |
| P2.2 — heartbeat and event-aware update behavior on physical Remote | **DEFERRED to production** | Automated regression coverage exists; no physical test claimed. |
| Unfolded Circle simulator | **NOT PERFORMED / DEFERRED** | No simulator validation claimed. |

The previous physical checklist should be read with these final statuses: P1.1 offline-start and outage/recovery are complete; external profile synchronization is complete; standby/wake, physical rapid-write testing, detailed idle-heartbeat/update-coalescing checks, and optional Web View failure testing were not performed as part of this validation closure. These unperformed checks are not represented as passes.

The user has explicitly chosen not to spend additional time on the deferred tests. Do not resume them or block progress on them unless the user asks. This does not waive unrelated implementation/release-engineering work still listed under Priorities 3–5.


## Implementation log — Priority 3.1 (14 December 2026)

**Invalid optional Web View URL isolation — implemented and regression-tested; CI result pending at this checkpoint.**

- Runtime implementation is on `feature-validation`. `create_webview()` now resolves the optional published URL before constructing the entity. An expected `ValueError` from URL validation is logged as a warning and returns an empty Web View entity list.
- The exception boundary is deliberately narrow: it catches URL-resolution validation only, not unrelated errors from Web View entity construction.
- Native sensor and tune entity factories are unchanged; the optional Web View factory is independent in driver registration.
- Added regression coverage on `tests-and-docs` for malformed `ftp://` override suppression and successful construction with a valid HTTPS override.
- Mirrored `intg_symphonyvp/webview.py` byte-for-byte from `feature-validation` to `tests-and-docs`.
- Physical Remote validation of invalid URL behavior was not performed and is not claimed.



---

## Control change — Display Peak Number entity (14 December 2026)

**Implemented, regression-tested, and CI-passing.**

- Replaced the curated Display Peak Select entity with a Number entity.
- Advertised range is 0–10,000 nits, step 1 nit, with the value readable from the active profile.
- The entity prefers the stepper presentation for precise entry across the 10,001-position range. The UC Number entity also supports slider presentation through a user display-mode override or an activity slider widget bound to the same value feature.
- The device's suggested schema `stops` are no longer treated as the allowed values. Absolute writes accept any value within the advertised range and round to the one-nit step.
- Increment/decrement use the same serialized per-device write lock as other profile writes. They default to one nit and clamp at 0 and 10,000.
- Regression tests cover factory entity type/options, arbitrary in-range values, out-of-range rejection, and increment/decrement behavior at both range boundaries.
- Runtime files `intg_symphonyvp/device.py` and `intg_symphonyvp/tune.py` are mirrored byte-for-byte between `feature-validation` and `tests-and-docs`.
- GitHub Actions Tests run **#142** (ID `49335359896`) passed all **40 tests** on exact commit `a108ce9f7265e9427ec524a78725085ca2f4fd24`.
- ARM64 Test Bundle run **#104** (ID `49335360018`) passed on the same exact commit, including unit tests, PyInstaller ARM64 build, Remote bundle preparation, archive creation, and artifact upload.
- No physical Remote validation is claimed yet.



## Display Peak Number entity — automated validation (14 December 2026)

The curated Display Peak control is now a Number entity rather than a Select:

- Minimum `0`, maximum `10000`, step `1`, unit `nits`.
- The schema's suggested `stops` do not limit the accepted/writable range.
- Preferred presentation is stepper. Slider presentation is supported by overriding the Number entity's display mode or using an activity slider widget bound to its `value` feature.
- Absolute writes accept arbitrary in-range one-nit values and reject values outside the advertised bounds.
- Increment/decrement defaults to one nit, uses the per-device serialized write path, and clamps at 0 and 10,000.

Regression coverage in `tests/test_tune.py` verifies Number entity creation/options, arbitrary in-range values, out-of-range rejection, and increment/decrement behavior at both bounds.

**CI evidence:** Tests run #142 (ID `49335359896`) passed all 40 tests on exact code commit `a108ce9f7265e9427ec524a78725085ca2f4fd24`. ARM64 Test Bundle run #104 (ID `49335360018`) passed on the same exact commit, including tests, ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload. Later documentation-only commits do not alter the tested runtime code.

**Physical Remote validation: PASS (14 December 2026).** The user confirmed the Number entity works on the physical Remote: changes were sent successfully and the updated value appeared in the Symphony VP web UI. This confirms the Remote-to-integration-to-processor write path for the tested Display Peak control. It does not claim exhaustive boundary testing, simulator validation, or completion of the previously deferred P1/P2 checks.


## Implementation log — Priority 3.2 (14 December 2026)

**Configured-device dashboard cleanup — implemented, regression-tested, and CI-passing.**

- Inspected the exact pinned `ucapi-framework==1.10.0` source at tag `v1.10.0`.
- `BaseConfigManager.remove()` invokes its configured remove handler only after the device configuration is removed. `clear()` invokes the same handler with `None` after clearing configuration.
- The framework's `BaseIntegrationDriver.on_device_removed()` delegates to `remove_device()` for one device and `clear_devices()` for a full configuration clear. Its default cleanup removes framework entities and schedules `device.disconnect()`, but does not clean the integration's independent dashboard registry.
- `SymphonyVPDriver.on_device_removed()` captures the affected device instance(s), delegates to the framework implementation, and calls `web_control_server.unregister_device()` for only those removed instances. A full configuration clear unregisters every captured instance.
- Ordinary disconnect/reconnect and Remote standby/wake continue to use the normal device connection lifecycle and do not unregister dashboard state.
- `WebControlServer.unregister_device()` now drains any queued telemetry before enqueueing the close sentinel. This guarantees an active SSE subscriber is signalled even when its bounded queue is full.
- Regression tests cover single-device removal, full configuration clear, ordinary disconnect preservation, active SSE stream closure, route removal, and a full subscriber queue.
- Runtime files `intg_symphonyvp/driver.py` and `intg_symphonyvp/web_control/__init__.py` are byte-identical between `feature-validation` and `tests-and-docs`.
- Tests run **#167** (ID `49337989051`) passed on exact source commit `3514011bbdcc46c997e369959ca0afc2c610a2ca`.
- ARM64 Test Bundle run **#131** (ID `49337989078`) passed on the same commit, including compilation, unit tests, ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload.


## Dashboard idle-state curve reset — 14 December 2026

**Fix implemented and automated CI-passing.**

- The Web Control dashboard previously reset metric values and changed the curve status label when the processor became idle, but retained the last LUT in lastCurve and left the SVG curve/fill/markers rendered.
- The dashboard now clears the cached LUT, tone-curve path, fill, endpoint marker, and Tesseract markers whenever engine_running is explicitly false or there is no active input telemetry.
- An explicit present: false now takes precedence over any stale frame metric fields when determining whether an input is active.
- The axes, chart layout, and selected graph style remain visible. When processing resumes, the next received LUT draws the curve again. Switching graph tabs while idle cannot restore the stale curve because the cached LUT is cleared.
- Regression test checks that the dashboard script contains the idle clear path and clears each cached/rendered curve element.
- Physical Remote validation is not required for this client-side dashboard rendering change; visual confirmation in the Web Control page is the relevant manual check.


---

## Manual visual validation closure — Web Control idle-curve reset (14 December 2026)

**Status: PASS — user-confirmed after installing the updated ARM64 bundle.**

The user verified the complete expected behavior:

1. When content stops, the graph clears back to the empty startup state.
2. Switching graph tabs while idle does not restore the previous curve.
3. When content processing resumes, the graph repopulates with the new curve.

This is the relevant manual validation for the client-side dashboard rendering change. A physical Remote control-path test is not applicable. The check complements, but does not replace, automated CI:

- Tests #177 (run ID `49340109440`) passed on exact source/test commit `061912aff6d417058eefa4a7e685307e3db6b117`.
- ARM64 Test Bundle #141 (run ID `49340110011`) passed on that same commit, including ARM64 build, Remote bundle preparation, archive creation, and artifact upload.

The idle-curve fix is now closed: implementation, regression coverage, CI, ARM64 bundle build, and user visual confirmation are complete.

## Next implementation priorities

Priority 3 dashboard resilience is now implemented and automated-CI tested, including multi-device isolation. The next planned implementation work is Priority 4 setup/API validation. Do not repeat the completed idle-curve visual check or the P1/P2 physical tests the user deferred/skipped.

1. **Priority 4 — setup and API validation.** Normalize host input (whitespace, optional HTTP scheme, trailing slash), handle bare IPv6 literals, and require the setup probe to report `api_version == 1`. Add focused tests for valid and invalid host forms and API-version mismatch. Inspect the existing setup/API flow and present a narrow plan before coding.

Simulator and physical Remote validation remain separate release gates only where explicitly retained in the current plan; do not reopen deferred/skipped checks. Keep automated CI, simulator, physical Remote, ARM64 package, and production observations distinct. Do not merge to main, tag, release, or change branch policy without explicit approval.


## Dashboard bind-failure isolation — P3 implementation and CI evidence (14 December 2026)

**Implemented and automated-CI passing.**

- WebControlServer.start() now binds using the resolved self.port, rather than re-reading only the environment/default. This ensures the saved integration-level dashboard port is the actual listener port when no environment override is present.
- Runner setup and TCP site startup are protected by the same failure cleanup path. A failure attempts runner cleanup, clears both runner and site references, logs cleanup errors without masking the original startup exception, and re-raises the startup failure.
- The integration's existing optional-server exception boundary remains in place: native UC API initialization and configured-device registration proceed after dashboard startup failure.
- Web View creation continues to require web_control_server.is_running, so an unavailable dashboard is not advertised.
- New regression tests cover configured-port listener selection, runner setup failure cleanup, bind failure cleanup, a subsequent successful start, native initialization after dashboard bind failure, and Web View suppression.
- Runtime source commit: 24f6e74cf32c6c999c0919e0a372675db6a1d852 on feature-validation.
- Mirrored runtime and tests commit: 78e5777558205a9a95bb0291c5571b88c1122951 on tests-and-docs.
- Tests workflow #213 (run ID 49346498187) passed on exact commit 78e5777558205a9a95bb0291c5571b88c1122951: compilation succeeded and all 63 unit tests passed.
- ARM64 Test Bundle was not dispatched. Simulator, physical Remote, and live Symphony VP validation were not performed for this change.
- Multiple-device HTTP/SSE isolation remains the next P3 task.


## Implementation log — Priority 3 multi-device dashboard isolation (14 December 2026)

**Implemented, regression-tested, and CI-passing.**

- Dashboard HTTP routes continue to resolve the requested device ID against the per-device registry. Two-device tests verify independent dashboard pages/assets and distinct initial SSE connection/status state.
- Telemetry tests publish to each device independently and assert that neither device's subscriber receives the other device's update.
- Removal tests verify that removing device A closes A's SSE stream and removes A's route/registry entry while device B's route, subscriber, and telemetry continue to operate.
- Existing driver-removal coverage verifies ordinary disconnect does not unregister dashboard state. A lifecycle test verifies disconnected/connected status updates reuse the same subscriber without increasing its queue registration count.
- A deliberately delayed `StreamResponse.prepare()` test reproduced a race where a device could be unregistered before its SSE queue was added. The handler now re-checks that the exact device instance remains registered immediately after response preparation; if not, it closes the response without creating a subscriber.
- Runtime source commit: `bd820d241380c494f3d6d33ebf21c2a8c959a621` on `feature-validation`.
- The changed runtime file `intg_symphonyvp/web_control/__init__.py` is mirrored byte-for-byte on `tests-and-docs` (blob `9a2776e5153d5fda875ce62df34a12cd2c73feec`). The other runtime files were not changed.
- Tests workflow #228 (run ID `49350780551`) passed compilation and all 68 unit tests on exact test commit `b26f1cbdb3b740fec0ba508ede6bc67e32ebaa7e`.
- ARM64 Test Bundle was not dispatched. No simulator, physical Remote, or live Symphony VP validation was performed for this task.
- P3 multi-device dashboard isolation is closed for automated regression coverage. Do not infer physical/live-device validation from CI.


## Implementation log — Priority 4 setup and API validation (14 December 2026)

Runtime changes are on `feature-validation` and mirrored byte-for-byte to `tests-and-docs`:

- `config.py` centralizes host normalization and base-URL construction. It accepts hostnames, IPv4, bare/bracketed IPv6, whitespace, optional `http://`, and trailing slashes. It rejects malformed or ambiguous URL/host input before a connection attempt.
- `setup_flow.py` validates and normalizes the host before probing and persists the normalized bare host.
- `api_client.py` and `probe.py` use the same URL builder, including IPv6 bracket formatting.
- `probe.py` requires the `/api/info` response to contain exact integer `api_version: 1` and returns specific errors for missing or unsupported versions.
- API port validation remains 1–65535 and continues to reject booleans, fractional values, malformed strings, and out-of-range values.

Tests added in `test_setup_flow.py`, `test_api_client.py`, and `test_probe.py`. Seven focused test methods were added across the three test modules. Tests #251 (run ID `49353439201`) passed compilation and all 75 unit tests on exact source/test commit `031ae6b30ba97ad483e5daf6f3c83efb51e6f6d4`. No ARM64 bundle, simulator, physical Remote, or live-device validation was performed for P4.


**Priority 4 CI closure:** Tests #251 (run ID `49353439201`) completed successfully on `tests-and-docs` commit `031ae6b30ba97ad483e5daf6f3c83efb51e6f6d4`. Dependency installation, `compileall`, and all 75 unit tests passed. The ARM64 Test Bundle was not dispatched.


## P5 release engineering — main branch checkpoint (2026-12-14)

- `main` now contains the P4 runtime baseline, all nine automated test modules, and `.github/workflows/tests.yml` with a `main` push trigger and pull-request trigger.
- The first `main` CI run, Tests #256, passed compilation and all 75 tests on commit `7605b7cc9270c7cf12cd91fcb1342499032c4919` ([run](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49355513397)).
- The later `main` candidate includes only release-preparation changes after that run: README accuracy, `aiohttp==3.14.5` in both dependency manifests, and CI workflow cleanup/timeout. Runtime and test source are unchanged. A fresh run against the exact latest main SHA is still required before treating that SHA as CI-validated.
- Current `main` head at this checkpoint: `4c8b40b69e595e1e5a8fdcaf933d53f2104fc3ac`.
- The ARM64 Test Bundle remains manual-only; no dispatch was performed. No tag or release was created.
- Still outstanding: exact-head CI validation; tag-triggered ARM64 release workflow with archive validation and SHA-256/GitHub Release assets; license selection; final obsolete-prototype/reference audit; package lifecycle validation on the physical Remote; release notes and separate approval before tagging/publishing.

Do not convert deferred/skipped P1/P2 physical behavior checks into passes or repeat them as part of this phase. Package lifecycle validation is a separate release gate.


## Compare action — behavior clarification and proposed follow-up (14 December 2026)

**Current implementation (verified):** The UC `Compare (30 s)` button starts Symphony VP's temporary bypass by sending `POST /api/compare` with `seconds: 30`. It does not currently stop an active bypass early or toggle its behavior. Symphony VP automatically restores processing after the duration. The upstream endpoint supports early stop with `seconds: 0`, but the integration does not yet expose it.

**Agreed design direction (not implemented):** Use one fixed-label UC button, not a dynamically relabelled/state button. Pressing it should start the 30-second bypass when inactive and stop it immediately when active. The Remote is used to start/stop; the user compares the processed and bypassed pictures by viewing the display.

Before implementation, inspect the actual availability and freshness of `compare_s` (or equivalent state) in the existing `/api/live` SSE/status flow. Do not add frequent polling or a second API session. Define handling for unknown/stale state and command failures. Add focused regression coverage for start, early stop, automatic expiry, state transitions, and failures. This is a follow-up enhancement; it is not a release-readiness claim and should not displace the current P5 release-engineering work unless explicitly reprioritized.

## P5 release-engineering checkpoint — 14 December 2026

- Live heads: `main` `3a516079c158f56d74f617a5e9a77beae05fe896`; `feature-validation` `c2a86e7a73ffef449275b0a4bc7605f5a22297c6`; `tests-and-docs` `70f441cdba2120401bd4797156674116d2c72ffb`.
- Tests workflow #262 (run ID `49356032963`) passed compilation and all 75 tests on the exact current `main` head. [Workflow run](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49356032963).
- All 16 runtime files were verified byte-identical across all three branches. Do not infer strict branch ancestry from that content check.
- Remaining P5 gates: tag-triggered ARM64 release workflow with artifact/layout/permission/metadata/checksum validation and GitHub Release asset upload; obsolete root prototype/reference audit; license selection; physical Remote package lifecycle validation; release notes. No tag or release without separate explicit approval. ARM64 Test Bundle remains manual-only; do not dispatch it without explicit approval.
- Previously deferred/skipped P1/P2 functional tests remain closed by user decision and must not be repeated. Package lifecycle checks are separate.


## P5 update — ARM64 release workflow implemented (14 December 2026)

**Workflow implementation: complete. ARM64 release execution: not yet tested.**

- Added `.github/workflows/release-arm64.yml` to `main` at commit `ae5a0a62e83266f6712118675804cb85d20b5834`.
- Trigger paths: version-tag push (`v*`), manual dispatch with an explicit `target_ref`, and GitHub Release publication. There is no ordinary branch-push or pull-request trigger.
- Tag push: checks out the exact tag, validates tag version against `driver.json` and `pyproject.toml`, runs compilation/unit tests, builds the ARM64 Remote package using `docker.io/unfoldedcircle/r2-pyinstaller:3.11.12-0.3.0`, validates archive layout/executable/dashboard assets, generates and checks SHA-256, and uploads the package/checksum as workflow artifacts.
- Manual dispatch: builds the explicitly selected ref and uploads the validated package/checksum as workflow artifacts. It does not create or publish a Release.
- Release publication: rebuilds the exact published release tag and attaches the archive/checksum to that existing Release. The workflow does not create tags or Releases.
- The workflow is registered and active in GitHub Actions. Tests run **#268** (ID `49360123245`) passed compilation and the unit-test suite on exact `main` commit `ae5a0a62e83266f6712118675804cb85d20b5834`.
- The existing ARM64 Test Bundle workflow on `tests-and-docs` remains manual-only and was not dispatched.
- **Not yet tested:** tag-triggered or manual release workflow execution, actual ARM64 archive creation, archive validation on a produced package, checksum artifact, and Release attachment. Do not mark these release gates complete until an authorized workflow run succeeds and the package is inspected/installed.
- No tag, GitHub Release, or manual ARM64 workflow dispatch was created.

The approved branch-policy exception is limited to keeping the release workflow on `main`; development documentation and the existing Test Bundle remain on `tests-and-docs`. Do not merge the divergent development branch wholesale.


## Prototype cleanup verification — 14 December 2026

**PASS — cleanup completed with explicit user approval.** Removed all seven files under the root `web-control/` directory and `docs/WEB_CONTROL_PROMPT.md` from `tests-and-docs`. The packaged runtime at `intg_symphonyvp/web_control/` and `docs/WEB_CONTROL.md` remain. README and dashboard documentation no longer describe the prototype as retained. A fresh recursive repository-tree check confirmed that no root `web-control/` paths or `docs/WEB_CONTROL_PROMPT.md` remain. No runtime code or packaging inputs were changed.

## License decision — 14 December 2026

- The repository is licensed under the Mozilla Public License 2.0 (MPL-2.0), consistent with the licensing approach used by the HTP-1 and Fire TV integration projects.
- The full, unmodified MPL-2.0 text is provided in the root `LICENSE` file.
- `pyproject.toml` declares the package license as `MPL-2.0`; the public README links to the license.
- This is a repository licensing/documentation change only. No runtime implementation or dependency code was changed. Existing third-party dependencies retain their own licenses.

---

## Release validation closure and remaining work — 14 December 2026

The release candidate is prepared, and the documentation/schema-cache review is closed. The following evidence applies to the exact `main` release candidate, not to the documentation branch head:

- [x] Public README and user-facing installation/configuration documentation updated.
- [x] MPL-2.0 license added; `LICENSE`, `pyproject.toml`, and README are aligned.
- [x] Dependency pins are exact and consistent: `ucapi==0.8.0`, `ucapi-framework==1.10.0`, and `aiohttp==3.14.5`.
- [x] Exact-head Tests CI: workflow #287 (run ID `49362188491`) passed all 75 tests on `main` commit `4d230b055ac7a7a16f969411efa30e1baa1ad4cd`.
- [x] Manual ARM64 release-package workflow run `49366193894` succeeded against that exact `main` commit, including dependency install, compilation, all 75 tests, ARM64 PyInstaller build, Remote bundle validation, archive layout/permissions/assets checks, SHA-256 generation, and artifact upload.
- [x] Uploaded workflow artifact: `release-package-0.1.0`, ID `16798381147`, approximately 16.5 MB. SHA-256: `88b149fcbf1566d86573420c3a87dbae1651fc6bea2610d078f7af5c4237a197`. This is a temporary workflow artifact, not a GitHub Release asset.
- [x] Physical Remote install/upgrade validation passed. The user confirmed sensors, selects, and Web Control behaved as expected, and explicitly reported the package lifecycle test passed.
- [x] Backup schema-cache review completed. Decision: retain the full per-device cache in configuration/backup. The backup was 46,655 bytes; no runtime or backup-format change was made. See `docs/DECISIONS.md`.
- [x] Release notes drafted in `docs/RELEASE_NOTES.md`.

Explicitly not claimed as passed:

- No Unfolded Circle simulator validation.
- No physical standby/wake recovery verification.
- No physical invalid optional Web View configuration test.
- Physical rapid brightness increments, dashboard heartbeat, and event-aware/coalescing checks remain deferred to production by user decision.

Remaining release actions:

- A tag-triggered ARM64 build has not been run. The successful manual build is separate evidence and does not replace it.
- No version tag exists and no GitHub Release exists. The release workflow attaches files only after the matching Release is published; it does not create tags/releases.
- The user has accepted the stated validation scope. Separate explicit authorization is still required before creating `v0.1.0` and before publishing the matching GitHub Release.

Do not dispatch another manual ARM64 build without a specific reason and explicit approval. Do not create a tag or publish a Release as part of this documentation update.


## Optional Web View URL failure isolation — regression coverage closed (14 December 2026)

The current runtime already handles malformed optional `UC_SYMPHONY_WEBVIEW_URL` values: `create_webview()` catches the expected URL-validation `ValueError`, logs a warning, and returns no Web View entity. This guard is present in both `main` and `feature-validation`; their `intg_symphonyvp/webview.py` blobs were confirmed identical (`de7f5300e03738ec1be5eb6354abf25949c9e9b0`). No runtime patch was required.

Regression coverage is complete on `tests-and-docs`: malformed override suppression and warning, continued native sensor/tune entity registration, and valid URL override entity creation are covered. Tests workflow #302 (run ID `49385332783`) passed on exact commit `4d2da0dcc12bf3c9e4dd9af69ac2e694d39c6888`.

Keep exception handling narrow; do not catch arbitrary exceptions that could hide programming errors. This follow-up is closed and is not a release blocker.


## Final independent release-readiness audit — 14 December 2026

Live GitHub heads at audit time:
- `main`: `4d230b055ac7a7a16f969411efa30e1baa1ad4cd` (approved release candidate).
- `feature-validation`: `4ae7d4e0f1b32c37c813f495ec9100d0b071855f`.
- `tests-and-docs`: `4d2da0dcc12bf3c9e4dd9af69ac2e694d39c6888` before this documentation-only update.

Exact-candidate validation:
- Tests #287 (run ID `49362188491`) passed compilation and all 75 tests on the exact `main` candidate.
- Release ARM64 Package #1 (run ID `49366193894`) was manually dispatched against that same `main` SHA and passed dependency installation, compilation, all 75 tests, ARM64 PyInstaller build, Remote bundle/archive validation, executable permission and dashboard-asset checks, SHA-256 generation/check, and artifact upload.
- Artifact `release-package-0.1.0` (ID `16798381147`) is approximately 16.5 MB and has SHA-256 `88b149fcbf1566d86573420c3a87dbae1651fc6bea2610d078f7af5c4237a197`. It is a temporary workflow artifact, not a Release asset, and expires 30 days after upload.
- Physical Remote package lifecycle validation passed per the user's confirmation.

Version/dependency consistency:
- `driver.json` and `pyproject.toml` both declare `0.1.0`.
- `requirements.txt` and `pyproject.toml` agree on `ucapi==0.8.0`, `ucapi-framework==1.10.0`, and `aiohttp==3.14.5`.
- README and `docs/RELEASE_NOTES.md` accurately describe the current feature set and known limitations; README does not hard-code a separate version number.

Workflow trigger audit:
- The main-branch release workflow currently supports `push.tags: v*`, `workflow_dispatch` with explicit `target_ref`, and `release.published`. Manual dispatch is proven by run #1. The tag-triggered and Release-publication paths remain untested.
- The tests-and-docs ARM64 Test Bundle currently has only `workflow_dispatch`. Historical push-triggered run #152 used the older workflow revision at commit `6b5fddec19f90a50c3ddcb08ab61cb31e9321454`, which still included push triggers; the current workflow was subsequently changed to manual-only.
- Tests workflow #302 passed on the current tests-and-docs head `4d2da0dcc12bf3c9e4dd9af69ac2e694d39c6888`, including the optional Web View URL regression coverage.

No `v0.1.0` tag, GitHub Release, or open PR was present at audit time. The only release-specific technical gate remaining is the tag-triggered ARM64 build, followed by publication and independent verification of the Release assets. Validation-scope acceptance is complete. Separate explicit authorization to create the tag and publish the Release remains required. No tag, Release, or `main` update is authorized by this audit.

## Corrective follow-up — Display Peak schema bounds (14 December 2026)

The post-v0.1.0 Display Peak range correction removes the former 0–10,000 nit override. The entity now receives `min`, `max`, and `step` directly from the device schema, whose current Display Peak contract is 20–4000 nits in one-nit increments. The fixture now carries those schema fields; factory assertions verify the exposed bounds; command tests reject values below 20 and above 4000; and increment/decrement coverage verifies clamping at 20 and 4000.

The implementation and test changes have been committed to `feature-validation` and `tests-and-docs` respectively, with the runtime file mirrored byte-for-byte (blob `9d70626d43828b21365a6034ac57ee2116b7d445`). Tests workflow #313 passed compilation and all 75 unit tests on exact source/test commit `a632cf781dd70bccf890f86fa7acf61917c89813`. Live-server and physical Remote boundary validation remain outstanding. This correction does not alter the published `v0.1.0` release or `main`.


## Corrective follow-up — Compare start/stop toggle (14 December 2026)

The Compare action retains its existing fixed-label Button entity and entity ID for Remote configuration compatibility. Its PUSH command now toggles the temporary bypass using fresh compare_s telemetry:

- The authoritative Symphony VP API exposes compare_s in /api/status and in the existing /api/live SSE snapshots (four per second). POST /api/compare with seconds: 30 starts the temporary bypass; seconds: 0 stops it immediately. Symphony VP automatically expires the bypass.
- The integration rejects toggles when compare_s is absent, invalid, or more than two seconds old. It does not infer Compare state from the saved Processing setting.
- The command response is validated and reconciled immediately. The existing SSE stream then tracks countdown and expiry. Routine countdown changes do not force native Remote updates; active/inactive transitions do.
- Regression coverage added for start, early stop, automatic expiry through SSE, unknown/stale telemetry, API failure, and Button command routing.

**Validation status:** Tests workflow #323 (run ID `49415001255`) passed compilation and all 80 tests on exact commit `52086d015e32652a979be1fd66939de95cf38165`. Live Symphony VP validation and physical Remote validation are not yet performed and must be recorded separately. No ARM64 workflow was dispatched, and no tag, Release, or main update was made.


## Corrective follow-up — disconnect during initial connection (14 December 2026)

The existing per-device `_connect_lock` now serializes the full `disconnect()` teardown against `connect()` and its awaited initial discovery. Disconnect acquires the lock before stopping workers, so a connection cannot create a settings worker or poll task after teardown has started.

A deterministic event/barrier regression test blocks initial discovery, requests disconnect, releases discovery, and verifies that disconnect completes with `is_connected == False`, no live status, no settings worker, and no poll task. It also verifies that the settings worker created by the delayed connection is fully stopped and that no late state reappears.

Existing concurrent-connect, failed-connect retry, cancellation/retry, and recovery coverage remains. A separate test verifies a completed disconnect can be followed by a fresh connection and a single new SSE stream. Compare coverage also verifies the saved Processing=BYPASS setting is not mistaken for an active temporary Compare timer. Tests workflow #328 (run ID `49415877082`) passed compilation and all 83 tests on exact commit `7e01de98915880d8f7f60370589ad1df9a0199fa`. No ARM64 workflow was dispatched.


---

## Post-v0.1.1 current baseline — 14 December 2026

### Release and branch heads

- Published release: [v0.1.1](https://github.com/joemacjr92/uc-intg-symphonyvp/releases/tag/v0.1.1), source `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`.
- `main`: `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2` — release-only.
- `feature-validation`: `196bfdf667ebfe2c3f01b2d0c586af298ac17ce2` — runtime only.
- `tests-and-docs`: `b9589097382d06e3ecfe13bad3291f6f4beda349` before this documentation update — tests, workflows, development docs, and runtime mirror.

### Authoritative test suite and reconciliation

The tests on `tests-and-docs` are authoritative. They are intentionally not copied to `feature-validation`.

- `tests/test_tune.py`: retain the 14-method `tests-and-docs` version, not the 13-method `feature-validation` version. It adds Compare button routing and more complete Display Peak boundary rejection.
- `tests/test_device.py`: retain the 17-method `tests-and-docs` version, not the 10-method `feature-validation` version. It adds delayed-initial-connect disconnect serialization, reconnect after disconnect, and five additional Compare lifecycle/error scenarios.
- The other seven test files are byte-identical across the two branches.
- Total current suite: **83 test methods**.

Tests workflow #330 (run ID `49416233814`) passed compilation and the full unit-test step on exact commit `b9589097382d06e3ecfe13bad3291f6f4beda349`. This is the exact CI evidence for the current test/docs suite before this documentation-only update. A fresh workflow must validate the final documentation commit.

### Runtime synchronization

A recursive Git tree comparison confirms all 16 paths under `intg_symphonyvp/` have identical blob SHAs on `main`, `feature-validation`, and `tests-and-docs`. Keep them byte-identical. Do not add tests to `feature-validation` or make runtime edits on `tests-and-docs`.

### v0.1.1 package evidence

Release ARM64 Package workflow #6 (run ID `49425687673`) passed on exact `main` release SHA `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`. Compilation, unit tests, ARM64 executable build, Remote bundle validation, archive layout checks, SHA-256 generation, and artifact upload passed. The published Release contains:

- `intg-symphonyvp-0.1.1-arm64.tar.gz`
- `intg-symphonyvp-0.1.1-arm64.tar.gz.sha256`

The successful build is package evidence, not proof of physical Remote installation or live Symphony VP validation for every corrective behavior.

### Validation status by category

| Category | Current evidence |
|---|---|
| Automated tests and compilation | Passed: 83-test suite on #330; release workflow #6 also passed its test/compile steps |
| ARM64 build and archive validation | Passed: release workflow #6 on the exact v0.1.1 source SHA |
| Physical Remote package lifecycle for v0.1.1 | Not independently confirmed in this checkpoint |
| Live Symphony VP verification of corrected Display Peak boundaries, Compare toggle, and disconnect race | Separate checks; do not infer from unit/CI |
| Simulator validation | No new evidence recorded |

### Remaining work

1. Complete the documentation cleanup and verify the final documentation commit with CI.
2. Review branch ancestry and the branch inventory without merging or rewriting history.
3. Recommend and agree on the next development baseline before starting implementation.
4. Preserve the branch policy and require explicit approval before deletion, reset, force-push, merge, tag, or publication.


---

## Post-merge baseline update — 15 December 2026

The approved PR [#2](https://github.com/joemacjr92/uc-intg-symphonyvp/pull/2) merged `main` into `feature-validation` with a normal merge commit:

- Merge commit: `ca1c3f330446a0c1696fa8409b825e8dfe0e2d8d`.
- `main` remains at `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`.
- `feature-validation` is now two commits ahead and zero behind `main`; comparison reports no file differences.
- Both package metadata files on `feature-validation` declare 0.1.1.
- All 16 runtime files remain byte-identical across all three branches.
- The merge did not alter the authoritative tests on `tests-and-docs`.

No push workflow run was returned for the merge commit; do not claim CI passed on `ca1c3f3`. The latest authoritative suite result remains Tests #343 (run ID `49442702081`), passed on exact `tests-and-docs` commit `3b367c0e056295e4b636185ad75e1334c69bac75`, with compilation and all 83 tests successful.

The next runtime development baseline is now `feature-validation` at `ca1c3f330446a0c1696fa8409b825e8dfe0e2d8d`. Continue to keep tests and development documentation on `tests-and-docs`.


---

## Current test ownership and validation baseline — 14 December 2026

### Branch responsibilities

| Branch | Contents | Test ownership |
|---|---|---|
| `main` | Release runtime and `.github/workflows/release-arm64.yml` | No tests or Tests workflow |
| `feature-validation` | Runtime implementation/validation | No tests or test workflows |
| `tests-and-docs` | Authoritative test suite, Tests CI, manual ARM64 Test Bundle, engineering docs, runtime mirror | Sole source of truth |

Do not restore tests or the Tests workflow to `main` or `feature-validation`. Runtime changes are made on `feature-validation` and mirrored byte-for-byte to `tests-and-docs`; tests and development documentation are maintained only on `tests-and-docs`.

The ARM64 release workflow on `main` checks out `tests-and-docs` as a separate working directory, records its exact SHA, compiles the release runtime and authoritative tests, and runs unittest discovery against `tests-source/tests` before packaging. The manual ARM64 Test Bundle on `tests-and-docs` remains manual-only.

### Verified branch heads

- `main`: `8f3d04d8ef84aa58d8f9b9bc3d657d3fba8f1263`.
- `feature-validation`: `66971e336206100bc6d0338221fe1b4fb61ec88f`.
- `tests-and-docs`: `17e5c2b4041a64a98bdcc638d6017af554063cdb`.

These are the heads verified immediately before this documentation-only change. Recheck live refs after the change; do not carry these SHAs forward as current once new commits are created.

### Authoritative suite and CI

- Nine test modules; **83 test methods**.
- Latest confirmed run before this documentation change: [Tests #347](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49443462170), successful on exact `tests-and-docs` SHA `17e5c2b4041a64a98bdcc638d6017af554063cdb`.
- The run passed dependency installation, compilation, and the full unit-test suite.
- A fresh Tests workflow run must pass on the final documentation commit before this cleanup is considered closed.

### Runtime synchronization invariant

All 18 files under `intg_symphonyvp/` have identical Git blob SHAs on `main`, `feature-validation`, and `tests-and-docs`. Preserve this invariant. Do not copy tests into the runtime branches or make runtime-only changes directly on `tests-and-docs`.

### Release workflow caveat

The published v0.1.1 release remains unchanged. The release workflow now obtains tests from `tests-and-docs`, but that cross-branch checkout has not yet been validated by a new tag-triggered or Release-publication run. Do not claim that the modified release path has been exercised until such an authorized run succeeds.

Historical test counts, branch heads, release checklists, and validation checkpoints earlier in this file are chronological records, not current instructions.


## Logging cleanup regression checks — 15 December 2026

The logging follow-up adds automated checks that:
- framework DEBUG output from `ucapi.entities` and `ucapi.api` is suppressed at the configured runtime level, while INFO and higher remain eligible;
- an OSD MENU command emits a handler receipt message plus explicit execution-start and execution-result messages.

After CI passes, perform a physical Remote check:
1. Restart/install the updated integration and confirm startup reports that HOME is mapped to MENU.
2. Press physical Home once. Confirm an `OSD Remote command: MENU` receipt and a subsequent `OSD command MENU started` / result entry.
3. Confirm routine sensor `attributes updated` and `entity_change` DEBUG records no longer flood the log, while sensor values continue changing.
4. If no receipt appears, reconfigure/reload the Remote entity's button mapping in the Core; do not treat absence of the API action log as evidence that the Symphony VP API rejected the request.

This is not yet physical validation. Record CI and physical results separately.


## Targeted telemetry logging regression checks — 15 December 2026

Verify the filter suppresses only the repeated DEBUG sensor-attribute and Core entity-change records. Confirm unrelated framework DEBUG records (including Remote command dispatch and entity/control diagnostics) remain eligible, and INFO/WARNING/ERROR records are unaffected. Run with `UC_LOG_LEVEL=DEBUG` to validate interaction diagnostics.


---

## OSD Remote and temporary Menu Button validation — 15 December 2026

### Automated CI

Tests workflow [#397](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49578761255) passed on exact `tests-and-docs` commit `ebf546674ed91e706305476066c51aabd94b548`:

- Dependency installation: PASS.
- Source compilation: PASS.
- Unit tests: **108 passed**.

Four tests cover the temporary native Menu Button: device subscription/state synchronization, successful PUSH dispatch to `toggle_menu()`, disconnected-device rejection, and unsupported command rejection.

### Physical test — outstanding

The user has not yet confirmed installation or physical operation of the new Menu Button. Do not mark any of the following PASS until the user reports it:

- Button entity registered and visible in the Remote.
- Button entity available while Symphony VP is connected.
- First PUSH opens the OSD; second PUSH closes it.
- Button receipt/result logs appear.
- Remote physical Home/Up command dispatch works.

The earlier physical Remote problem remains: Home/Up did not produce Remote command receipt logs while the Remote entity was shown as `UNAVAILABLE`. The temporary Button is intended to separate the API/menu-toggle path from the Remote command mapping path.

Automated CI is not physical Remote, simulator, ARM64 package, or live-device validation.


---

## Current OSD Remote / temporary Menu Button validation checkpoint — 15 December 2026

### Automated CI

Tests workflow [#400](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49579646587) passed on exact `tests-and-docs` commit `8b6a155815a64b1848082fed0ffc7b8a89d1b84b`:

- Dependency installation: PASS.
- Source compilation: PASS.
- Unit tests: **108 passed**.
- Four tests cover temporary Button subscription/state synchronization, successful PUSH dispatch to `toggle_menu()`, disconnected-device rejection, and unsupported command rejection.

### Physical validation — not yet established

The user has not yet reported the physical Menu Button test. Do not mark any of these PASS without direct confirmation:

- Menu Button appears in the Remote and is available while Symphony VP is connected.
- First PUSH opens the native OSD; second PUSH closes it.
- Logs show Button command receipt and execution outcome.
- Native Remote state is available and physical Home/Up commands reach its handler.
- The OSD navigation keys operate correctly.

The previously observed failure remains: Remote showed `UNAVAILABLE`; Home/Up did not produce handler receipt logs, while the Display Peak number entity command did reach the integration. Remote state initialization and callback signature corrections have already been attempted and did not resolve it.

### Next physical test sequence

The user is bringing Symphony VP up locally. Once running:

1. Verify integration connection to the intended local Symphony instance.
2. Test the temporary Menu Button first (visible/available; PUSH opens; second PUSH closes).
3. Capture integration logs and the relevant menu API response on failure.
4. Test Remote state and Home/Up independently. If there is no handler receipt, collect Core-side command dispatch/mapping evidence before changing code.
5. Record the exact failure boundary and only then propose an implementation change.

Do not infer live API success/failure from a missing handler log. Keep CI, simulator, physical Remote, live-device, and ARM64 package evidence separate.


---

## Remote simulator coverage and current validation blocker — 15 December 2026

### Simulator audit

Inspected repository `joemacjr92/uc-simulator`, branch `feature/number-entity-support`, commit `736ee5c74682a65745eb0db4e387d9d4265f841f`.

- The simulator reports `remote` in its supported entity types, but has no Remote entity model, Remote UI, Remote-specific initial/dynamic registration, or Remote command-dispatch implementation.
- Button, Switch, and Number have explicit entity support. Button has a model, Push UI, command builder, and dispatch path.
- As a result, the current simulator can exercise Button commands but cannot exercise the native Remote command path. Do not report simulator Remote validation as passed.
- This finding is a test-coverage limitation, not proof of the physical Remote root cause.

### Evidence categories

| Category | Current status |
|---|---|
| Symphony integration unit tests / CI | Tests #406 passed: 108 tests; docs update requires a fresh run |
| Simulator Button support | Implemented in inspected simulator branch |
| Simulator Remote support | Not implemented; advertised capability only |
| Physical temporary Menu Button | Not tested; local Symphony Cube cannot currently be started |
| Physical native Remote / Home / D-pad | Unresolved; prior no-receipt / UNAVAILABLE observation remains |
| Live Symphony API | No new evidence |
| ARM64 package | Not validated by this work |

### Next validation work

1. In a separate simulator workstream, audit the pinned UCAPI Remote protocol and implement Remote discovery/model/UI/command dispatch with focused tests.
2. Do not treat simulator success as physical Core validation.
3. When Symphony is available, test the temporary Menu Button first and record visibility, availability, PUSH receipt/result, and open/close behavior.
4. Test the native Remote separately. If the integration receives no command receipt, obtain Core-side mapping/dispatch evidence before changing the integration.
5. Keep all evidence categories separate in test reports and handoffs.


---

## Remote 3 MENU mapping and single-entity cleanup — 15 December 2026

### Implementation under test

- Default physical Menu mapping now uses the actual Remote 3 identifier `MENU` (hamburger icon), not `HOME`.
- `HOME` is intentionally left untouched.
- D-pad directions, D-pad middle, and Back retain their existing mappings.
- The temporary `.osd_menu` ButtonEntity and its four dedicated unit tests have been removed.
- The Remote factory returns exactly one `SymphonyVPRemote`.
- The existing guarded `MENU` command remains the sole OSD toggle path; no OSD state sensor is added.

### Evidence already supplied by the user

- The Remote 3 live button-layout response explicitly contains `button: MENU`, `icon: uc:menu`, and `name: Menu`.
- The user reports that the Symphony Remote physical buttons now work.
- The UC Simulator Remote support has been implemented and the user has successfully tested it in a local Symphony instance.

### Required automated checks

- Compile the runtime and run the authoritative full suite on `tests-and-docs`.
- Verify `BUTTON_MAPPING` contains `MENU` → `MENU` and no `HOME` mapping.
- Verify the Remote factory registers exactly one Remote entity.
- Verify no temporary `.osd_menu` Button class, imports, registration, or Button-specific tests remain.
- Verify `intg_symphonyvp/remote.py` is byte-identical between `feature-validation` and `tests-and-docs`.

Keep CI, simulator, physical Remote, live Symphony VP, and ARM64 package evidence separate. Do not dispatch the manual ARM64 Test Bundle or change `main` without separate approval.


---

## Current Remote UI baseline — 15 December 2026

The user confirms the UC Simulator test of the current native OSD Remote looks good. Tests workflow #414 passed compilation and 105 tests on the tested commit. The user previously confirmed physical Remote button operation, and the live Remote 3 layout response established the `MENU` identifier.

Current native UI is a 4×6 grid of text controls: MENU spans the top row; OPEN/CLOSE are in row two; D-pad occupies the middle; BACK spans the bottom. This is a functional baseline, not the final design.

Next work is UI design/review only:
- Inspect pinned UCAPI 0.8.0 and ucapi-framework 1.10.0 UI item/page definitions and rendering behavior.
- Inspect integration examples for icon/text controls and coordinate/size conventions.
- Propose a 4×6 layout with BACK and MENU at the top and the five D-pad controls arranged as a directional cross in the bottom section.
- Decide and document the visual placement of OPEN/CLOSE; do not silently remove their commands.
- Validate the actual rendered layout in the simulator and, if available, on Remote 3 separately from command-path tests.

No UI code changes until the user approves the proposed coordinates, item types, and icon choices. Do not change command dispatch, API behavior, button mapping, Activities, or add a menu state sensor during this UI-only task.


---

## OSD Remote two-page layout regression coverage — 15 December 2026

Added `test_two_page_ui_layout_and_command_bindings` to `tests/test_remote.py`. It verifies:

- Exactly two pages, each with a 4×6 grid and the agreed page IDs/names.
- Page 1 icon types, exact icon identifiers, command bindings, positions, and cell sizes for BACK, MENU, and the five D-pad controls.
- Page 2 text types, labels, command bindings, positions, and 2×2 sizes for MENU_OPEN and MENU_CLOSE.
- The union of UI command bindings equals the complete nine-command `SIMPLE_COMMANDS` inventory.

This is a structural serialization/layout test. It does not prove the Core/Remote 3's visual rendering or swipe behavior. Simulator command-path testing and physical Remote 3 visual acceptance must be recorded separately.


---

## Release workflow redesign — validation requirements (16 December 2026)

The manual development build and official release build are separate validation targets. Full requirements are recorded in [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md).

### Manual development/test build acceptance

- [ ] Manual dispatch defaults to `feature-validation`.
- [ ] A selected non-`main` branch/commit is built exactly as selected.
- [ ] A request to build `main` through the manual path is rejected before packaging.
- [ ] Authoritative tests and compilation pass against the selected runtime source.
- [ ] ARM64 package structure, executable permission, driver metadata, and static Web Control assets are validated.
- [ ] Archive extraction and SHA-256 verification pass.
- [ ] A GitHub Actions artifact is uploaded with source ref/SHA identifiable in its name and summary.
- [ ] No GitHub Release is created or modified; no release assets are uploaded; no Docker image is published.
- [ ] Manual workflow permissions remain read-only and no production publishing credentials are available.

### Official release acceptance

- [ ] Only `release.published` triggers the production workflow; tag push alone does not.
- [ ] Both pre-release and normal published Release events are supported.
- [ ] The exact Release tag resolves to the intended commit on `main`; tag/version and driver/project metadata agree.
- [ ] The exact authoritative test-suite SHA is recorded; compile checks and the complete test suite pass.
- [ ] One ARM64 package is built, validated, archived, and checksummed.
- [ ] The publish job downloads the artifact from the same workflow run; it does not rebuild.
- [ ] Existing asset names are detected and not silently overwritten.
- [ ] The archive and checksum are attached automatically and verified after upload.
- [ ] Only the publish job has `contents: write`; package/test jobs are read-only.
- [ ] A failed package job cannot publish assets; a partial publish failure is reported clearly and safely handled.

Keep unit/CI evidence, simulator/physical Remote evidence, manual ARM64 package evidence, and official release evidence distinct. No new production release is authorized by this test plan. Do not dispatch a production release workflow, create a tag, or modify v0.3.0 without separate approval.


---

## Release workflow implementation and validation status — 16 December 2026

### Implemented workflow files

| Branch | Workflow | Role |
|---|---|---|
| `tests-and-docs` | `.github/workflows/package-arm64.yml` | Shared tests, ARM64 build, bundle validation, checksum, manifest, Actions artifact |
| `main` | `.github/workflows/release-arm64.yml` | `release.published` only; verifies tag on main; same-run artifact publishing |
| `main` | `.github/workflows/test-build-arm64.yml` | Manual dispatcher; defaults to `feature-validation`; artifact only |

The shared workflow records the source SHA, authoritative `tests-and-docs` SHA, version, builder image, archive name, and SHA-256 in `build-manifest.json`. The release workflow attaches only the archive and checksum. The publisher has `contents: write`; package/build jobs are read-only.

Release asset handling is retry-safe: identical existing assets are preserved, conflicting existing assets fail without overwrite, missing assets upload without `--clobber`, and both remote assets are downloaded and compared against the same-run artifact after upload.

### Current implementation commits

- `main`: `3d5e305064c51bb85b8eee1045733daa54b3e393`
- `feature-validation`: `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad` (unchanged)
- `tests-and-docs`: `b433ce7dcf20fadbec1667e5b7c002ac827a3eb5` (includes workflow and documentation implementation)

### Validation status

- [x] Workflow files implemented and committed.
- [x] Existing `tests.yml` retained unchanged.
- [ ] Static YAML/Actions semantic validation complete.
- [ ] Tests-only CI on the updated `tests-and-docs` head.
- [ ] Manual ARM64 build on `feature-validation`, including inspection of artifact, manifest, archive, and checksum.
- [ ] Release path validation without publishing a production release.
- [ ] Separately approved test-release end-to-end publish validation, if needed.
- [ ] Legacy duplicate workflow cleanup, only after replacement validation and explicit approval.

No manual or production workflow dispatch has been run. No tag or Release was created or modified. v0.3.0 remains untouched. Do not claim package-build or release-publish success until corresponding run evidence is recorded.

GitHub dispatch constraint: the manual entry point is on `main` because GitHub requires `workflow_dispatch` workflows to exist on the default branch. The selected source defaults to `feature-validation`; the main runtime is explicitly rejected by ancestry check.


## Validation update — 16 December 2026

- Tests-only CI run [#49886098224](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49886098224) completed successfully on exact `tests-and-docs` commit `0042bb1a1417f09384c9780791153790941fab17`.
- The GitHub Actions API recognizes the replacement production release workflow and manual dispatcher as active workflows.
- This CI result validates the existing test-only workflow and documentation/runtime tree at that commit. It does **not** execute the new reusable ARM64 workflow or validate package creation/publishing.
- Manual ARM64 build, reusable-workflow execution, and release publisher behavior remain untested pending explicit approval for a manual build.


## Final implementation checkpoint — 16 December 2026

The shared package workflow now qualifies Actions artifact names with the source-ref slug and resolved eight-character commit SHA. The artifact also contains `build-manifest.json` and the SHA-256 sidecar; the package summary reports the artifact name. The release publisher downloads using the reusable workflow's returned artifact name, then publishes only the archive and checksum.

Tests-only CI [#49886705142](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49886705142) passed on exact `tests-and-docs` workflow implementation commit `b1f2a410acc2822283bd961c3f5d22f2fca642df`. The later documentation-only updates do not change runtime or test code. The ARM64 reusable workflow itself has not yet been executed; no manual or production workflow dispatch occurred.

Branch heads at this checkpoint: `main` `000bd1a6deed285b21c9b892bb4ff0c20d735954`; `feature-validation` `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad`; `tests-and-docs` `b1f2a410acc2822283bd961c3f5d22f2fca642df` (before this documentation-only commit).


## Corrected ARM64 build evidence and workflow review — 16 December 2026

### What the successful manual run actually exercised

The successful ARM64 run [#49887767648](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49887767648) was manually dispatched from **feature-validation**, so GitHub executed the legacy workflow at `feature-validation/.github/workflows/test-build-arm64.yml` (workflow name: **Build ARM64 Test Package**). It did **not** execute the new default-branch dispatcher on `main`, nor the new reusable workflow on `tests-and-docs`.

Run evidence:
- Source branch and commit: `feature-validation` / `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad`.
- Result: success; 111 authoritative unit tests passed.
- ARM64 package archive and SHA-256 sidecar were built and independently verified.
- The downloaded Actions artifact was named `symphonyvp-test-1` and contained the archive and checksum only; it did not contain `build-manifest.json`.
- This matches the legacy workflow definition: it hardcodes `symphonyvp-test-${{ github.run_number }}` and uploads only the archive and checksum.
- Artifact: [symphonyvp-test-1](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49887767648/artifacts/17041154097).

**Correction:** the missing manifest and generic artifact name are not defects in the newly implemented workflow. They are expected behavior from the legacy feature-validation workflow that was actually run. The prior successful build remains valid evidence for the ARM64 build/package process and 111-test result, but it does not validate the new reusable workflow, its manifest upload, or its source-qualified artifact name.

### Current replacement workflow inspection

Read-only inspection of the current branch files confirms:
- `main/.github/workflows/test-build-arm64.yml` is the new thin dispatcher named **Manual ARM64 Development Build**. It defaults `source_ref` to `feature-validation`, uses a run-specific artifact prefix, and invokes the reusable package workflow on `tests-and-docs`.
- `tests-and-docs/.github/workflows/package-arm64.yml` appends the selected source-ref slug and resolved eight-character SHA to the artifact name. Its upload step explicitly includes the archive, `.sha256` sidecar, and `build-manifest.json`.
- The old `feature-validation/.github/workflows/test-build-arm64.yml` remains unchanged. Its continued presence explains why dispatching that branch runs the legacy implementation. Do not delete or disable it without separate approval.

### Official release workflow — static review only

Read-only review of `main/.github/workflows/release-arm64.yml` found the intended separation intact:
- Trigger is only `release.published`.
- The published tag is checked against the checked-out commit and must be an ancestor of `origin/main`.
- The shared package workflow is called once with the exact release tag and version check; the publisher consumes its returned same-run artifact name and archive output.
- Build/package permissions are read-only; only the publisher job has `contents: write`.
- The publisher verifies the checksum, preserves byte-identical existing assets, fails on conflicting assets, uploads only missing archive/checksum assets without clobbering, then downloads and verifies the final assets.
- `build-manifest.json` stays in the Actions artifact and is not attached to the public Release.
- No Docker publishing is present.

This is a source-level review, **not** a successful execution of the release workflow. No release, tag, or production dispatch was created or modified; v0.3.0 and its assets remain untouched.

### Remaining validation

- [x] Legacy ARM64 build path passed 111 tests and produced a valid ARM64 archive/checksum.
- [x] Identified why that run had the legacy artifact name and no manifest.
- [x] Inspected the current replacement dispatcher, reusable package workflow, and official release workflow.
- [ ] Run the new manual dispatcher from the **main** branch, keeping its source input at `feature-validation`, to validate the replacement reusable workflow, manifest, and qualified artifact name. This requires a new explicit user approval; the previous approval was used for the legacy run.
- [ ] Validate the official release workflow end-to-end without touching v0.3.0. Actual release publication requires separate explicit approval.
- [ ] Request separate approval before retiring either legacy packaging workflow.

No workflow code change is indicated by the artifact discrepancy: the replacement files already specify the desired manifest and artifact naming behavior. The next code change should be driven by evidence from a run of the replacement workflow, not by changing already-correct YAML based on output from the legacy workflow.



---

## Current release-workflow validation — 16 December 2026

The full workflow inventory, branch-selector instructions, release publication behavior, and cleanup recommendations are maintained in [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md). This section records the test/build evidence relevant to this guide and supersedes older release-workflow checklists above.

### Successful redesigned manual ARM64 build

[Run #49890471466](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49890471466) used the new `main` dispatcher with `source_ref=feature-validation`.

- Runtime SHA: `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad`.
- Reusable workflow and authoritative test-suite SHA: `c00c3aa610b684216ea1ba9ebe6b62117c34dd94`.
- Compilation passed; **111 unit tests passed**.
- ARM64 executable verified as ELF 64-bit LSB, ARM aarch64.
- Bundle and extracted archive validation passed; SHA-256 sidecar verified.
- Artifact: `symphonyvp-dev-49890471466-1-feature-validation-4c1040bc`.
- Archive checksum: `7e3074e5f38519d9e04190d20ea84f1f8bf5025f625807f81118bb784e9461bc`.
- Artifact includes archive, checksum sidecar, and `build-manifest.json`.

This validates the new manual dispatcher and reusable package path, not the official release publisher.

### Remaining validation

- [ ] Validate the job-summary quoting correction at `79c2f3fc874f2ae6efb8d41fc60c773e6d17d175` during the next meaningful development ARM64 build. Do not dispatch a build solely for this cosmetic fix.
- [ ] Validate official release publication using a separately approved test release/tag; do not modify v0.3.0.
- [ ] Obtain separate approval before removing either legacy package workflow.
- [x] Keep the authoritative `tests.yml` workflow and the shared `package-arm64.yml` workflow.


**Additional workflow-summary follow-up:** Static inspection found six analogous backtick substitutions in the official release workflow's validation and publisher summary `echo` statements. The reusable package workflow's six statements were corrected in `79c2f3f`; the separate release-workflow statements remain unchanged and should be corrected before the first approved release-publisher run. This is a job-summary presentation issue, not a package integrity issue. Do not dispatch solely to test it.


## Release publisher summary formatting — 16 December 2026

The six literal-backtick shell substitutions in `main/.github/workflows/release-arm64.yml` were corrected in commit [`b967f4633dff6ad55da13f219432814045204dc7`](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/b967f4633dff6ad55da13f219432814045204dc7). The change affects only Markdown formatting in the validation and publisher-success job summaries. The remote file and exact six-line diff were re-verified. No release workflow was dispatched; validate the rendered summaries only during a separately approved, meaningful publisher run. Do not create a release solely for this cosmetic check.


## Release workflow failure and retry validation

The official release workflow now reports all failed stages in a dedicated summary job: tag validation, package/tests, and publication. The summary job runs even when an upstream failure causes the publisher to be skipped.

For reproducibility, both the official release workflow and manual development dispatcher pin the reusable package workflow and authoritative test checkout to `tests-and-docs` commit `8432697e161be1c1eb64b5474695ebf492ac8295`. The build manifest records the package workflow ref, test-suite ref, and resolved test-suite SHA.

Retry guidance:
- If only publication failed, use **Re-run failed jobs** to reuse the successful package artifact from that run.
- If validation or package/tests failed, fix the cause and use **Re-run all jobs**.
- If an existing release asset has different content, do not overwrite or delete it as an automatic retry step; investigate the mismatch first.
- A partial upload can be retried through the publisher after confirming the package job succeeded. Existing identical assets are retained and missing assets are uploaded without clobbering.

This is workflow source/documentation validation only. No release dispatch or tag was created, and `v0.3.0` was not modified.


## Docker Hub anonymous builder-pull retry — 16 December 2026

The v0.3.1 official release workflow failed twice at the ARM64 builder-image pull. The second attempt (run [#49899909000, attempt 2](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49899909000/attempts/2)) returned Docker Hub's explicit response: `toomanyrequests: too many failed login attempts for username or IP address`. Tag validation, source/version checks, compilation, and all authoritative unit tests passed; PyInstaller and subsequent package/publish steps did not start. The exact public builder tag remains `unfoldedcircle/r2-pyinstaller:3.11.12-0.3.0`.

### Corrected remediation

The initial authenticated-pull proposal was reversed because it would have introduced a Docker Hub account and mandatory repository secrets that the other project workflows do not require.

The shared package workflow now:
- Uses the existing public, pinned Unfolded Circle builder image anonymously.
- Runs an explicit `docker pull --platform=linux/arm64` before the build.
- Retries the pull up to five times, with bounded delays of 15, 30, 60, and 120 seconds between attempts.
- Runs the builder with `--pull=never`, ensuring Docker does not silently perform a second un-retried pull.
- Does not require Docker Hub credentials or repository secrets.

The shared workflow change is committed on `tests-and-docs` at `a8b1b3a247e24dbd18713c9d7809f16113cf1273`. Both callers on `main` (official release and manual development dispatcher) now reference that immutable commit for the reusable workflow and authoritative test checkout, and no longer forward Docker Hub secrets:
- Official release caller update: `a0b2c280b58f65bffda1a541e04711fdff5f8de1`.
- Manual development caller update: `51e66be843a003f6eb47bf0d742713313bd2711e`.

### Validation status and limitations

No secrets need to be created. The workflow changes are committed and require no user-side account setup. A successful ARM64 pull/build has not yet validated the retry behavior. Retries can recover from transient throttling, but cannot guarantee recovery if Docker Hub applies a longer shared-IP restriction; if that happens, inspect the pull logs before choosing a different registry/cache strategy.

No workflow was dispatched as part of this correction. No tag or release was created or modified, and v0.3.0 and its assets remain untouched. Validate the new anonymous retry path during the next separately approved manual development build; retry the official v0.3.1 release only after the package path has been proven.


## Final v0.3.1 release-workflow validation — 16 December 2026

**Status: COMPLETE.** The user elected to leave v0.3.1 as published. It is a release-pipeline validation release with no runtime-code change compared with v0.3.0; it is not being reclassified or republished.

- GitHub Release: [Symphony VP Integration v0.3.1](https://github.com/joemacjr92/uc-intg-symphonyvp/releases/tag/v0.3.1), published 16 December 2026.
- Release source/tag commit: `1e78b563f863ff776b3f23416117965edb4814c9`.
- Official ARM64 Release workflow [#49899909000](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49899909000): **success**. Tag-on-main validation, ARM64 package/test job, and release asset publisher all succeeded. The workflow's failure-summary job was correctly skipped.
- Published assets:
  - `intg-symphonyvp-0.3.1-arm64.tar.gz` — 16,613,203 bytes; SHA-256 `7f80c2c41e9ece45ff5633b4cb2c271cdeb41d61832ea53e1d67748f947da115`.
  - `intg-symphonyvp-0.3.1-arm64.tar.gz.sha256` — uploaded sidecar (101 bytes).
- The publisher workflow completed its same-run artifact publication and final asset verification. The Release API confirms both assets are present and reports the archive digest above.
- Authoritative Tests workflow [#49902606187](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49902606187) passed on `tests-and-docs` commit `ea1dcad5849c3164ce5d09f39cf0968d15b8fd7a`. The successful redesigned manual ARM64 build [#49890471466](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49890471466) separately validated all 111 unit tests and the ARM64 executable/package/manifest path.
- Builder dependency: `docker.io/unfoldedcircle/r2-pyinstaller:3.11.12-0.3.0`. This is the Unfolded Circle ARM64 PyInstaller build environment, not a Symphony VP runtime image and not a Docker image published by this repository. The workflow uses an anonymous ARM64 pull with bounded retries and `--pull=never`; no Docker Hub credentials or secrets are required. The builder tag is deliberately independent of the integration version. No upstream-latest claim is made.
- Release classification: GitHub currently reports `prerelease=false`. The user explicitly chose to leave v0.3.1 as published. Do not edit its classification, assets, tag, or release notes as part of this closure.

### Closure and remaining boundaries

The redesigned official release workflow is validated end-to-end. No further release build, tag, or workflow dispatch is needed for this documentation closure. The two legacy manual packaging workflows remain retained; deleting them still requires separate approval. The release-summary cosmetic fix should be observed during a future meaningful publisher run, not by creating a test release. Live-device and physical Remote validation remain separate from CI/package validation and are not claimed here.

The release pipeline work is closed. Preserve the established branch policy: `main` is release runtime/workflows, `feature-validation` is active runtime development, and `tests-and-docs` is authoritative tests/docs plus byte-identical runtime mirror. No runtime source was changed by this documentation update.


## Dashboard Toggle feature validation — 16 December 2026

### Required behavior

DASHBOARD_TOGGLE is a Dashboard-specific toggle, not a generic menu toggle:

| GET /api/menu state | Expected action |
|---|---|
| open: false, page: null | Open Dashboard |
| open: true, page: "dashboard" | Close Dashboard |
| open: true, another non-empty page | Open Dashboard, replacing the current OSD page |
| open: true, page: null | Open Dashboard (the box's own first OSD page is displayed) |
| Missing/malformed/inconsistent open or page | Fail without an open/close request |
| State GET fails | Fail without an open/close request |

The previous OSD page is not restored after Dashboard is closed. This follows the upstream vposd.Menu.open_dashboard() implementation, which changes the active page to Dashboard and clears the navigation stack.

### Automated coverage

The authoritative tests/test_remote.py suite covers:
- Dashboard closed → open; Dashboard open → close.
- Another OSD page open → replace it with Dashboard.
- Box-owned first OSD page (page: null) → open Dashboard.
- Missing, malformed, or inconsistent open/page values → no action.
- State-read failure → no action.
- Ambiguous HTTP 503 and timeout during open/close → one action attempt only.
- Two rapid Dashboard toggles → serialized GET/action pairs, resulting in open then close.
- Command inventory, Remote UI control placement, direct command dispatch and Activity SEND_CMD dispatch.
- Existing explicit Dashboard OPEN/CLOSE and regular MENU toggle regression coverage.

### Validation record

- Runtime development and mirror branches: feature-validation and tests-and-docs.
- Tests workflow result: pending.
- Runtime mirror byte-identity: pending final verification.
- UC Simulator validation: pending.
- Physical Remote/live Symphony VP validation: pending user test.
- No ARM64 package build, release, tag, or main-branch change is required or authorized for this feature.

### Dashboard Toggle CI and source-mirror result

Tests workflow [#49929294547](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49929294547) passed on exact tests-and-docs commit fbe33772ea320b9d4b5c60d04e2badb7486d2e6d. Compilation succeeded and all 120 unit tests passed. The runtime tree contains 17 Python/runtime files; every corresponding Git blob SHA matches between feature-validation and tests-and-docs.

The test run covers guarded Dashboard state interpretation, replacement of another OSD page, malformed/missing state, read failure, ambiguous 503/timeouts, serialization, UI placement, direct/Activity dispatch, explicit Dashboard OPEN/CLOSE regression, and the unchanged regular MENU toggle.

Still pending: UC Simulator verification and physical Remote/live Symphony VP verification. No ARM64 build or release is needed for this validation.


## Manual development build — authoritative test branch tracking (16 December 2026)

The dispatcher on `main` now sets `tests_ref: tests-and-docs` rather than pinning a historical test-suite commit. This ensures future tests added to the authoritative branch are picked up automatically by subsequent manual ARM64 Development Build runs. The runtime source remains independently selected through `source_ref` (normally `feature-validation`).

The reusable package workflow resolves the checked-out test branch to its actual commit SHA and records it in the job summary and `build-manifest.json` as `test_suite_sha`, alongside `test_suite_ref`. Review these values in every development artifact; the branch name identifies the moving source, while the SHA identifies the exact tests executed. The reusable package workflow itself remains pinned to its immutable commit. This dispatcher change has not yet been exercised by a new build; validate it during the next approved development build. The prior successful run #5 / ID `49931608488` used the former pinned test-suite SHA and does not validate branch tracking.

