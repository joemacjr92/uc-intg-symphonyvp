# Current authoritative handoff — v0.3.3 promotion candidate (18 December 2026)

This section supersedes the older release handoffs below.

## Live branch and release state

| Branch | Current HEAD | Purpose |
|---|---|---|
| main | e4aa902715b456c0e6e8e9e2a422ac352887bc5f | Release-ready runtime and production release workflow |
| feature-validation | c2aacb7936a22aa10af5a6b21fe2f9adc2c0d4fd | Active runtime; 0.3.3 metadata |
| tests-and-docs | Documentation-only checkpoint updates after validated baseline 7b16d8c810b80272383a564bcb03c2d4e1a6d5c3 | Authoritative tests/docs and byte-identical runtime mirror |

Latest published release is **v0.3.2**. The feature-validation metadata files driver.json and pyproject.toml are both **0.3.3**.

## Candidate runtime scope

The candidate contains only three fixes from [af7f514](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/af7f514b7c3cf4248b6ed1d0f47c6215235f5edd):
1. Delay SSE reconnect-backoff reset until the live stream has remained active for at least 30 seconds.
2. Reject invalid numeric schema values, including non-finite values and non-positive steps, before constructing tune number entities.
3. Correct the Web View base-URL fallback to use web_control_server.port instead of undefined self.port.

The promotion candidate is open as draft [PR #14](https://github.com/joemacjr92/uc-intg-symphonyvp/pull/14), branch release/v0.3.3-runtime-promotion, head d69de1bf4185d9cf403cfff61005eb92a764e099. Its diff was inspected and contains exactly those three runtime files plus driver.json and pyproject.toml set to 0.3.3. No PR workflow run or status checks were returned. Do not merge either divergent development branch wholesale. Do not include README, Remote/OSD, tests, docs, or workflow changes in the runtime promotion PR.

## Validation and deferred items

- Tests workflow [#50420681078](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/50420681078) passed compilation and **127 tests** on tests-and-docs commit 7b16d8c810b80272383a564bcb03c2d4e1a6d5c3.
- Runtime parity between feature-validation and tests-and-docs was verified for all 17 runtime files.
- Live Symphony VP SSE cadence/heartbeat and Compare freshness checks are **deferred at the user's direction**.
- Physical Remote smoke validation of these fixes is **deferred / not validated**.
- Native OSD visual validation is separate and remains tracked in NATIVE_OSD_MENU.md.
- No ARM64 package for this candidate has been built or installed.

## Next steps and approval boundaries

1. Prepare and inspect the narrowly scoped promotion branch/PR from current main.
2. Confirm its exact five-file diff and successful CI.
3. Present the PR for user review.
4. Wait for separate explicit approval before merging.
5. Wait for separate explicit approval before any ARM64 workflow dispatch, tag creation, or release publication.

No merge, tag, release, workflow dispatch, or modification of main is authorized by this handoff.

---

# Historical handoff — v0.3.0 release preparation

## Current authoritative handoff — v0.3.1 release workflow closed (16 December 2026)

The v0.3.1 release-pipeline test is complete. The user chose to leave v0.3.1 as published; it has no runtime-code change compared with v0.3.0. Do not alter its GitHub Release classification, tag, assets, or notes.

- Official ARM64 Release run [#49899909000](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49899909000) succeeded: tag validation, package/tests, and release publisher all passed.
- Published archive: `intg-symphonyvp-0.3.1-arm64.tar.gz`, SHA-256 `7f80c2c41e9ece45ff5633b4cb2c271cdeb41d61832ea53e1d67748f947da115`; checksum sidecar is also attached.
- Authoritative Tests run [#49902606187](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49902606187) passed on `tests-and-docs` SHA `ea1dcad5849c3164ce5d09f39cf0968d15b8fd7a`. The successful manual ARM64 validation [#49890471466](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49890471466) separately passed 111 tests and validated the ARM64 artifact/manifest.
- Docker is only the pinned Unfolded Circle PyInstaller builder dependency (`unfoldedcircle/r2-pyinstaller:3.11.12-0.3.0`), not a Symphony VP runtime image. Anonymous pull retry is implemented; no Docker credentials/secrets are required.
- No further build, tag, release, or workflow dispatch is required. Legacy workflow deletion remains a separate approval item; keep `tests.yml`.

Branch policy remains unchanged: runtime work on `feature-validation`, production runtime/release workflow on `main`, authoritative tests/docs and byte-identical runtime mirror on `tests-and-docs`. This closure is documentation-only. See [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md), [TESTING.md](TESTING.md), and [POST_RELEASE_FOLLOW_UPS.md](POST_RELEASE_FOLLOW_UPS.md) for the full evidence record.


## Current authoritative handoff — 16 December 2026

The release-workflow redesign is implemented. The new manual ARM64 development workflow passed run [#49890471466](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49890471466), dispatched from `main` with `source_ref=feature-validation`; 111 tests passed and the ARM64 archive, checksum, and build manifest were validated. The official release publisher has only static review. Do not modify v0.3.0 or its assets.

Runtime branch heads remain `main` `000bd1a6deed285b21c9b892bb4ff0c20d735954` and `feature-validation` `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad`. The `tests-and-docs` branch has received documentation-only reconciliation commits after the validated package workflow; no runtime or test source was changed.

Next: validate the package summary correction during the next meaningful approved development build; correct the six analogous summary substitutions in `main/.github/workflows/release-arm64.yml` before the first approved release-publisher run; plan official release validation without touching v0.3.0; request separate approval before removing either legacy package workflow. Preserve `tests.yml`. See [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md) for the complete inventory and rationale.

---


**Recorded:** 16 December 2026  
**Repository:** [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

## Current release-preparation state

The user approved **v0.3.0**. This is approval for release preparation and version metadata only; it is **not** approval to create a tag, publish a GitHub Release, or manually dispatch a workflow.

| Branch | Reference commit | Purpose |
|---|---|---|
| `main` | `ca7649dde979bbf155d84f3103afe02e88f8d3a4` | Published v0.2.0 runtime and production release workflow |
| `feature-validation` | `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad` | Runtime development; v0.3.0 metadata and Dashboard overlay commands |
| `tests-and-docs` | `4321d75d055eed41468fdaf140a80dcc3bb667ed` (CI-tested; subsequent commits are documentation-only) | Authoritative tests, CI, docs, and runtime mirror; fresh 111-test CI passed |

Version metadata is **0.3.0** in both `driver.json` and `pyproject.toml` on `feature-validation` and `tests-and-docs`. Current heads above include these changes.

## v0.3.0 runtime scope

The only runtime changes relative to `main` are the intended native Dashboard overlay commands in:
- `intg_symphonyvp/device.py`: explicit open/close calls through the shared menu lock and API client; open posts `/api/menu/open` with `{"page":"dashboard"}`; close posts `/api/menu/close`.
- `intg_symphonyvp/remote.py`: adds `DASHBOARD_OPEN` and `DASHBOARD_CLOSE` to the existing OSD Remote simple-command list and dispatch.

No additional Remote entity, Button entity, OSD state sensor, visible OSD page controls, or toggle was added. The existing nine OSD commands, two-page layout, physical mappings, and Activity behavior remain unchanged. The native Symphony Dashboard overlay is distinct from the integration's embedded Live Dashboard Web View.

All 17 runtime files were previously verified byte-identical between `feature-validation` and `tests-and-docs`. Recheck this after all final commits.

## Validation evidence

- Integration Tests workflow #486 (run ID `49877544968`) passed on `tests-and-docs` commit `4321d75d055eed41468fdaf140a80dcc3bb667ed`; **111 unit tests passed** and source compilation passed.
- UC Simulator regression workflow #49874674897 passed **60 tests**. The regression covers separate Remote panels and per-entity dispatch. The user personally confirmed both registered test devices exposed working Dashboard commands.
- Physical Remote/live Symphony VP validation of the two Dashboard commands is not yet recorded.
- No ARM64 package containing this new runtime has been built/installed.
- No v0.3.0 tag or GitHub Release exists.

## Release workflow and v0.2.0 record

The production workflow remains `.github/workflows/release-arm64.yml` on `main`. Its tag-push and `release.published` events are separate: the tag event builds/validates an artifact; publishing the Release triggers asset attachment. Manual dispatch requires an explicit `target_ref` and does not publish assets.

The v0.2.0 GitHub Release is published and has both archive and checksum assets. GitHub's asset API reports the archive digest as:
`sha256:918862222aebdd42f13bba0f24512942d497972048f4d2ddb318b2c4656bdec4`.
The earlier checksum recorded in this document's historical release notes was incorrect and has been corrected. The `.sha256` sidecar content itself was not independently retrieved during this audit.

## Promotion PR

- PR #7: [Release v0.3.0: add native Dashboard overlay commands](https://github.com/joemacjr92/uc-intg-symphonyvp/pull/7).
- Promotion branch: `release/v0.3.0-runtime-promotion`, head `55671ca78cecf1615f807410ece32fd6cf1e7a58`.
- PR diff was verified against `main`: exactly four files (`driver.json`, `pyproject.toml`, `intg_symphonyvp/device.py`, `intg_symphonyvp/remote.py`); no workflow files or docs/tests.
- PR is open and unmerged. No PR-specific workflow run was returned by the commit/event lookup; authoritative tests CI is the successful `tests-and-docs` run above.

## Remaining sequence

1. Review PR #7 and obtain explicit approval before merging it to `main`.
2. After merge, verify the exact main release commit and that `.github/workflows/release-arm64.yml` remains intact.
3. Decide/record whether physical Remote validation is required before release. Do not represent simulator validation as physical validation.
4. Build and validate the ARM64 package from the exact approved release commit using the established workflow, only after the required approval for the workflow action.
5. Obtain separate explicit approval before creating the v0.3.0 tag and before publishing the GitHub Release. Verify tag target SHA, both workflow events, archive/checksum assets, and digest.

## Repository guardrails

- Runtime implementation: `feature-validation`; mirror runtime files byte-for-byte to `tests-and-docs`.
- Tests, CI, and engineering documentation: `tests-and-docs`.
- `main` is production release branch. Do not merge `tests-and-docs` wholesale or merge the divergent feature branch directly.
- No merge, rebase, reset, force-push, branch deletion, tag creation, Release publication, or manual ARM64 workflow dispatch without explicit user approval.
- Preserve the production release workflow on `main`.
- GitHub is authoritative. Verify live branch heads and exact SHAs before each operation. The local Windows worktree has not been inspected and must not be assumed clean/current.

---


# Current repository handoff — authoritative baseline (15 December 2026)

Repository: [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

## Live branch state

| Branch | Current HEAD | Purpose |
|---|---|---|
| `main` | `8f3d04d8ef84aa58d8f9b9bc3d657d3fba8f1263` | Release-ready runtime only; unchanged |
| `feature-validation` | `6230a4094810a0944a978edc7ffbf14be701fbcf` | Active runtime development and validation |
| `tests-and-docs` | `169bd475ad0c734e12db448f805110f4503bc005` | Authoritative tests, CI, engineering docs, and byte-identical runtime mirror |

- Current published release remains v0.1.1. No tag, release, package, merge, or change to `main` was made for the OSD work.
- Runtime changes are made only on `feature-validation` and mirrored byte-for-byte to `tests-and-docs`.
- Tests, CI, and engineering docs belong only on `tests-and-docs`. Do not merge that branch wholesale into a runtime branch.
- Never merge, rebase, reset, force-push, delete branches, tag, publish, or dispatch the manual ARM64 Test Bundle without explicit approval.
- Local Windows worktree/branch state has not been inspected in this handoff. Verify it before local operations; do not assume it is clean or current.

## Latest completed work — temporary native Menu Button

The OSD Remote physical-button path did not dispatch Home/Up commands on the user's physical Remote. The Remote entity was showing `UNAVAILABLE` even though other integration entities were available. A state/callback correction was committed, but physical validation still did not succeed.

As a diagnostic and practical workaround, a separate native Button entity has now been added while retaining the Remote entity:

- Runtime commit on `feature-validation`: `6230a4094810a0944a978edc7ffbf14be701fbcf` — `feat: add temporary native OSD Menu button`.
- Exact runtime mirror on `tests-and-docs`: `7c2c832a287f579c1cf560809573fd31e1c251d7`.
- Test commit: `ebf546674ed91e706305476e066c51aabd94b548` — four Button entity tests added.
- Documentation commit: `169bd475ad0c734e12db448f805110f4503bc005`.
- Runtime file `intg_symphonyvp/remote.py` was verified byte-identical between `feature-validation` and `tests-and-docs` (blob `5f61d2a82bfa79d77e4eb1f86888cb5bdfc6dd84`).

The new entity is a native `ButtonEntity`, displayed as **Menu**, with entity ID `button.<device_identifier>.osd_menu`. Its PUSH command calls the existing `device.toggle_menu()` path. That method obtains a fresh `GET /api/menu` state, validates the boolean `open` field, then calls explicit open or close. It does not blindly toggle or replay an ambiguous action. The Button tracks device connection availability via the device subscription.

The existing OSD Remote remains registered and unchanged in its command inventory/mapping. This Button is explicitly temporary; do not remove or redesign the Remote until the user has tested the Button and the underlying dispatch issue is diagnosed.

## CI and automated validation

- Tests workflow [#397](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49578761255) completed successfully on exact `tests-and-docs` commit `ebf546674ed91e706305476066c51aabd94b548`.
- Dependency installation: PASS.
- Source compilation: PASS.
- Unit tests: **108 passed** (`Ran 108 tests ... OK`).
- This is automated test evidence only. It is not ARM64 package, simulator, physical Remote, or live Symphony VP validation.
- The README and handoff documentation commit followed the test run; it changed documentation only. Runtime and tests were the exact content validated by #397.

## Immediate next action — physical validation

1. Pull `feature-validation` locally:
   ```powershell
   git status
   git switch feature-validation
   git pull --ff-only origin feature-validation
   ```
2. Restart/reinstall the integration using the user's normal validation workflow.
3. Find the new **Menu** Button entity (friendly name will be `<configured device name> Menu`; entity ID suffix is `.osd_menu`).
4. Add it to an Activity and press it once with the Symphony VP OSD closed; confirm it opens. Press again; confirm it closes.
5. Check logs for `OSD Menu button command: PUSH` and the corresponding succeeded/failed result.
6. Record whether the Button entity is visible, available, and whether the command reaches the API.
7. Separately recheck the Remote entity state and its Home/Up dispatch only if useful; do not infer Remote success from Button success.

If the Button works, we have isolated the problem to the Remote command/physical mapping path rather than the Symphony menu API path. If the Button does not work, inspect its entity registration/availability and logs, then the API request/response. Do not change command mappings speculatively.

## OSD Remote design retained

- Exactly one OSD Remote entity plus the temporary Menu Button.
- Remote commands: `MENU_OPEN`, `MENU_CLOSE`, `UP`, `DOWN`, `LEFT`, `RIGHT`, `OK`, `BACK`, `MENU`.
- `MENU` is the safe integration-level toggle (fresh state read then explicit open/close); it is not the raw API menu key.
- Navigation does not auto-open the menu.
- Existing default Remote physical mapping: D-pad directions → directional commands; D-pad middle → OK; Back → BACK; Home → MENU.
- Do not commandeer the Movie Activity's other physical buttons; those remain available for Kodi.
- Preserve configured Symphony HTTP port (default 80), shared API client/session, and existing `/api/live` telemetry. No separate event worker was added.
- Dedicated menu lock and no blind retry after ambiguous timeout/HTTP 503 remain in the device menu implementation.

## Remaining validation / follow-up

- [ ] Physical Remote: Menu Button appears and is available.
- [ ] Physical Remote: first PUSH opens OSD; second PUSH closes OSD.
- [ ] Logs show button command receipt and outcome.
- [ ] Recheck Remote entity availability and physical Home/Up dispatch; capture Core-side command delivery if no receipt is logged.
- [ ] Decide whether to retain the temporary Button, remove it after Remote dispatch is fixed, or promote it to a supported permanent entity.
- [ ] Only after the physical test, diagnose/fix the Remote command dispatch issue with captured evidence.
- [ ] Keep simulator, physical Remote, live-device, and package validation statuses separate.

## Required reading for the next development session

Read `docs/HANDOFF.md`, `docs/NATIVE_OSD_MENU.md`, `docs/DECISIONS.md`, and `docs/TESTING.md`. Recheck all live branch heads and latest CI before editing. Do not assume this document's branch SHAs remain current after future work.

---

# Historical development handoff archive

The dated checkpoints below are retained for chronology. Their branch heads, test locations, and instructions are historical wherever they conflict with the authoritative section above.


Repository: [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

The dated checkpoints below are retained as historical notes. Use the authoritative current handoff at the top of this file, then verify live GitHub branch heads and workflow runs before making changes.

## Current branch checkpoint (rechecked 14 December 2026)

| Branch | Head | Purpose |
|---|---|---|
| `main` | `bca18c93835ae10347004800aa4bdb09a85c8777` | Release target; unchanged |
| `feature-validation` | `24f6e74cf32c6c999c0919e0a372675db6a1d852` | Runtime through P3 dashboard bind-failure isolation |
| `tests-and-docs` | Current head — recheck before work | Tests, CI/build workflows, docs, runtime mirror |

All 16 runtime files were rechecked and are byte-identical between `feature-validation` and `tests-and-docs`. Tests #213 passed compilation and all 63 unit tests on exact source/test commit `78e5777558205a9a95bb0291c5571b88c1122951`; the current `tests-and-docs` head includes documentation-only updates after that tested commit.

This file retains historical handoff notes below for chronology. The authoritative current handoff is the final **Post-v0.1.1 development baseline** section. Earlier checkpoint instructions are historical and superseded where they conflict with that section. Recheck live heads and workflows before work; never assume an older checkpoint remains current.

## Completed implementation

### Priority 1 — connection and write correctness

1. **P1.1 Offline startup and schema recovery**
   - Persisted per-device schema cache allows schema-derived entities to register while Symphony VP is offline.
   - Device starts its recovery worker and retries initial discovery with bounded backoff.
   - Successful later discovery updates state/availability without requiring another subscribe/connect request.

2. **P1.2 Concurrent control-write serialization**
   - Per-device write lock serializes profile writes, active-profile selection, and numeric read/modify/write adjustments.
   - Increment/decrement reads the latest value only after acquiring the lock and holds it through calculation, schema-step rounding, validation, and API write.
   - Regression coverage includes five concurrent +0.25 brightness adjustments and lock release after a failed write.

3. **P1.3 Connection idempotence**
   - Pinned `ucapi-framework==1.10.0` has a connect race across discovery await.
   - Per-device `_connect_lock` spans `super().connect()`, preventing duplicate initial discovery/SSE workers.
   - Tests cover concurrent connect, failure/retry, and cancellation/retry.

### Priority 2.1 — external settings synchronization

Implemented on `feature-validation`, mirrored to `tests-and-docs`, and CI-passing.

- `GET /api/live` remains the high-rate telemetry source.
- A dedicated per-device worker refreshes `GET /api/settings` every five seconds while the processor is live.
- It uses the existing shared API client/session; no second long-lived Symphony connection is created.
- Requests are sequential and share the per-device write lock with control writes.
- Response shape is validated before cached settings are replaced.
- HTTP, transport, or validation failures are logged; last-known-good settings remain available and the next interval retries.
- Updates are published only when settings change.
- The worker is cancelled and awaited on SSE loss and explicit disconnect before the shared API client closes.
- Regression tests cover external profile changes, transient failure and recovery, no overlapping requests, and worker cleanup/restart.

Runtime commits:
- `cc7498dac408174a1a27a325782b144e33db355d` — settings refresh worker.
- `2be696c7c80703fc81baaaf2d9b3bcedd84cab75` — serialize refresh with processor writes.

Test commits include `f604c1ad7cc6c5aa73fc393c0176343d064021a3` and `64ec738e8f230c19b3a80758683ab570b34bb478`.

## Priority 2.2 — dashboard heartbeat and event-aware native updates

Implemented on `feature-validation`, mirrored to `tests-and-docs`, and CI-passing.

- Dashboard SSE clients receive a named heartbeat every two seconds even when there are no telemetry changes. The server uses a per-client queue timeout; no extra Symphony API request or background heartbeat task is created.
- Dashboard stale detection tracks all SSE activity (bridge, status, and heartbeat events), not just status payloads.
- A per-device one-second scheduler coalesces routine native entity refreshes. The SSE consumer and cached status are never throttled.
- Any change in the `input` section, `output` section, `processing`, or `engine_running` publishes the native entities immediately. Each important transition is published, even if another transition occurred moments earlier.
- Routine measurement updates are coalesced and the next native sync reads the latest complete status snapshot. The Remote may skip intermediate measurement samples, but it does not remain stuck on an older value.
- Settings/control and connection lifecycle publications remain immediate. A pending timer is cancelled when an immediate publication occurs and on disconnect.
- Regression tests cover routine coalescing/latest-value behavior, multiple input transitions inside the interval, and idle dashboard heartbeat.

## Automated validation

Latest relevant workflow evidence:
- [Tests #107](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49315849934) failed in `test_goes_offline_and_recovers`.
- [Tests #111](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49316098046) passed all 33 tests on `2d6882aaad5459be77249b8de7dfcd867d836684`.
- [ARM64 Test Bundle #75](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49316098096) failed in its preliminary unit-test job on that same commit; the ARM64 bundle build was skipped.
- The failure was traced to the test asserting the second SSE stream before the mock server had observed its request. Runtime discovery marks the device connected and starts the settings worker before the poll loop opens the SSE request.
- Test-only correction committed to `tests-and-docs` as `063c6a70872a5994ec46356ce84b7a1038e0dff9`: wait for `live_streams_started == 2` before asserting one active stream.
- Tests run #112 (ID `49318032205`) passed all 33 tests, and ARM64 Test Bundle run #76 (ID `49318032426`) passed the full ARM64 packaging workflow on the exact corrected commit `063c6a70872a5994ec46356ce84b7a1038e0dff9`. The discrepancy is resolved as a test synchronization race; runtime remains unchanged. See `TESTING.md` for details.

## Validation still outstanding

Automated success is not physical validation. Keep these categories separate:

- Unfolded Circle simulator validation of offline recovery, repeated writes, connection races, and external profile synchronization: **outstanding**.
- Physical Remote validation of those scenarios: **outstanding**.
- Live Symphony VP verification of the new hardening and external settings synchronization: **outstanding**.
- An earlier physical Remote smoke test covered several sensors and Web View launch only; it does not validate these new failure/concurrency paths.

The physical Remote checklist is in `TESTING.md`.

## Resolved — offline-recovery test synchronization

- Confirmed the corrected test waits for the mock server to observe the second `/api/live` request before asserting `live_streams_started == 2` and `active_live_streams == 1`.
- Tests #112 passed all 33 tests and ARM64 Test Bundle #76 passed the full package workflow on exact commit `063c6a70872a5994ec46356ce84b7a1038e0dff9`.
- No runtime change was necessary. The discrepancy was the test asserting stream count before the replacement request reached the mock server.
- Next: proceed with simulator/physical Remote validation of P1/P2.1/P2.2. Priority 2.2 is implemented and CI-tested.

Priority 2.2 is now implemented and automated-CI tested. Simulator and physical Remote validation of P1/P2.1/P2.2 remain outstanding release gates.

## Operating rules

- Read `docs/DECISIONS.md` and `docs/TESTING.md` before changing code.
- Inspect live branch heads, recent commits, relevant Actions runs, and runtime synchronization before proceeding.
- Runtime changes go only on `feature-validation`.
- Tests, workflows, and development docs go on `tests-and-docs`.
- Mirror changed runtime files from `feature-validation` to `tests-and-docs` so CI tests the same runtime implementation.
- Keep tests and development docs off `main`.
- Do not merge, tag, publish, force-push, or change branch policy without explicit approval.
- Do not modify the external Symphony VP firmware/API repository or open upstream PRs.
- Do not make speculative changes to framework/API behavior; inspect the pinned framework and documented Symphony API when relevant.
- Avoid gratuitous Git housekeeping. Make engineering progress while preserving branch boundaries.
- Report implementation, unit/CI testing, simulator testing, physical Remote testing, and live-device verification as distinct evidence categories.

## Useful local checks

```bash
python -m pip install -r requirements.txt
python -m compileall -q intg_symphonyvp tests
python -m unittest discover -s tests -v
```


## Current handoff checkpoint — Priority 2.2 complete

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` — unchanged release target.
- `feature-validation`: `47824a07bc3b04a5d0816bcab18865f09ea22887` — P2.2 runtime implementation.
- `tests-and-docs`: current head — recheck before work; contains the docs/runtime mirror and 35-test suite. The code/test source commit validated by Tests #124 and ARM64 #88 is `54fbada6b4d15485cc11ae7857da421970615936`.
- Tests #124 and ARM64 Test Bundle #88 both passed against exact commit `54fbada6b4d15485cc11ae7857da421970615936`.
- The immediate next work is simulator/physical Remote validation of P1/P2.1/P2.2, unless a new engineering priority is explicitly selected.
- Keep `main` untouched. No merge, tag, release, force-push, or external Symphony VP repository change was made.


---

# Handoff update — 14 December 2026 (live offline/recovery validation)

This section supersedes earlier statements in this file that all physical/live validation of offline recovery remains outstanding.

## Live branch checkpoint

| Branch | Head | Purpose |
|---|---|---|
| `main` | `bca18c93835ae10347004800aa4bdb09a85c8777` | Release target; unchanged |
| `feature-validation` | `47824a07bc3b04a5d0816bcab18865f09ea22887` | Runtime through Priority 2.2 |
| `tests-and-docs` | `f7c39ff0d7cd856a60b8b227b6f00e740ed58b4d` | Mirrored runtime, tests, workflows, and docs; this documentation update advances this branch |

No runtime code was changed. No merge, tag, release, force-push, branch-policy change, or external Symphony VP repository change was made.

## Newly completed live validation

The user tested with the physical Unfolded Circle Remote and live Symphony VP at `10.0.0.56:19082`.

1. **Established connection outage/recovery — PASS**
   - Network access to Symphony VP was blocked while the integration and Remote remained running.
   - Integration remained running; entities stayed registered and changed to `UNAVAILABLE`.
   - Dashboard remained reachable and displayed the last telemetry received.
   - Restoring access caused automatic recovery in approximately five seconds; entity values and dashboard updates resumed without restart or Remote reload.

2. **Integration startup while Symphony VP is offline — PASS**
   - With the Symphony network path still blocked, the integration was stopped and restarted.
   - Driver and dashboard server started, cached-schema entities registered on the Remote, and the dashboard loaded but had no telemetry.
   - Entities initially displayed `UNKNOWN`. This is accepted UC behavior when no status is known yet, not a defect.
   - After network access was restored, all sensors and profile/tuning controls populated automatically without restarting or resubscribing.

3. **Dashboard empty on offline startup — expected**
   - The dashboard has no persisted last-known telemetry snapshot. Its availability with an empty view during offline startup is expected and is not a defect.
   - Do not add telemetry persistence or change initial entity state without a separate request.

These tests provide live-device/physical-Remote evidence for P1.1 recovery and established-connection outage recovery. They do not validate the other concurrency, settings-refresh, or dashboard timing behaviors.

## Remaining validation priorities

Continue validation before proposing more runtime work:

1. **P1.3 — connection idempotence:** exercise repeated/concurrent connection triggers if the simulator/test setup permits, and confirm no duplicate SSE stream or duplicate discovery sequence. Automated tests already cover the race, failure retry, and cancellation retry.
2. **P2.1 — external settings synchronization:** change the active profile directly on Symphony VP (outside the integration) and confirm the Remote selector and related tuning state update within the approximately five-second refresh interval.
3. **P1.2 — concurrent writes:** exercise rapid repeated brightness increments and confirm no increments are lost. The deterministic five-way +0.25 regression is already CI-covered.
4. **P2.2 — dashboard/native update behavior:** leave the dashboard idle and verify it does not report stale while SSE heartbeats continue; during playback, confirm input/output and processing transitions remain immediate while routine telemetry remains responsive.

Simulator validation remains outstanding. Keep implementation, CI, simulator, physical Remote, and live-device evidence separate.

## Next-chat instructions

Start by reading `docs/DECISIONS.md`, `docs/TESTING.md`, and this handoff from `tests-and-docs`. Then inspect live branch heads and latest workflow runs; do not assume the SHAs above are still current. Do not make runtime changes as a default next step—the immediate task is to continue the remaining live validation, beginning with P1.3 and then P2.1. If a test exposes a real defect, report the exact observation and propose a narrow fix before changing code.

Preserve all branch boundaries:
- Runtime implementation only on `feature-validation`.
- Tests, CI, and development documentation only on `tests-and-docs`, with runtime files mirrored byte-for-byte when runtime changes are authorized.
- Never modify or merge into `main`, tag, release, force-push, or modify the external Symphony VP project without explicit approval.


---

# Handoff update — 14 December 2026 (physical validation closed by user)

## Current validation outcome

The user has decided to stop further simulator/physical validation at this stage. Do not continue the deferred tests or treat them as blockers for the next development work. If a corresponding defect appears in production, investigate and address it then.

| Item | Status |
|---|---|
| P1.1 — offline startup and automatic recovery | **PASS** |
| P1.1 — established outage and recovery | **PASS** |
| P1.2 — rapid brightness increments on physical Remote | **DEFERRED to production**; automated regression coverage passed |
| P1.3 — connection idempotence physical test | **SKIPPED**; automated regression coverage passed |
| P2.1 — external settings synchronization | **PASS**; profile change via Symphony VP web UI appeared on Remote in approximately 2–3 seconds |
| P2.2 — heartbeat/event-aware physical behavior | **DEFERRED to production**; automated regression coverage passed |
| Unfolded Circle simulator validation | **NOT PERFORMED / DEFERRED** |

P1.1 details: offline startup registered cached-schema entities, initially `UNKNOWN` as expected; dashboard was available but empty until telemetry arrived. Restoring network access populated entities without restart/reload. For an established outage, entities became `UNAVAILABLE`, dashboard remained accessible with last received telemetry, and recovery took approximately five seconds.

P2.1 details: user changed the active profile through the Symphony VP web UI; the physical Remote reflected it in approximately 2–3 seconds, without manual refresh or integration restart.

The skipped/deferred physical tests are not passes. Priorities 1.1–1.3 and 2.1–2.2 remain implemented and automated-CI tested. Do not change runtime behavior merely to satisfy tests the user has chosen to defer. This validation decision does not automatically close unrelated Priority 3–5 implementation/release-engineering tasks.

## Next-chat instructions

Start by reading `docs/DECISIONS.md`, `docs/TESTING.md`, and this file from `tests-and-docs`. Verify the live branch heads and latest relevant CI runs; the SHAs in older sections are historical checkpoints, not assumed current values. Confirm runtime files remain byte-identical between `feature-validation` and `tests-and-docs` before any runtime work.

The immediate next task should be a release-readiness / remaining-work review, not more P1/P2 physical validation. Identify the next concrete item from Priorities 3–5 in `TESTING.md` and propose a narrow plan before changing code. Do not assume the user has approved a release, merge, tag, or branch-policy change.

Preserve branch boundaries:
- Runtime implementation only on `feature-validation`.
- Tests, workflows, and development documentation only on `tests-and-docs`; mirror runtime files byte-for-byte when runtime changes are authorized.
- Keep tests and development docs off `main` unless the user explicitly approves a policy change.
- Never merge to `main`, tag, publish/release, force-push, change branch policy, or modify the external Symphony VP project without explicit approval.
- Keep implementation, automated CI, simulator, physical Remote, and live-device evidence distinct.


---

# Handoff update — 14 December 2026 (Priority 3.1 complete)

## Current implementation checkpoint

- `feature-validation`: P3.1 runtime fix committed; invalid optional `UC_SYMPHONY_WEBVIEW_URL` configuration now logs a warning and suppresses only the Web View entity.
- `tests-and-docs`: contains the byte-identical runtime mirror, regression tests for invalid and valid URL overrides, and updated `TESTING.md`.
- `main`: unchanged. No merge, tag, release, or branch-policy change.

## P3.1 behavior

- URL validation occurs before Web View entity construction.
- Only the expected URL-validation `ValueError` is caught. Unrelated entity-construction errors are not hidden.
- The Web View factory returns no entity for an invalid optional URL; native sensor and tune factories are unchanged and remain independently registered.
- Automated tests cover invalid FTP override suppression and valid HTTPS override entity creation.
- Physical Remote validation of malformed URL behavior was not performed.

## Next work

Proceed to **P3.2 — unregister a device only when the configured device is actually removed**. Inspect the pinned framework lifecycle/removal path before coding. Ensure ordinary disconnect/reconnect does not unregister dashboard state. Keep the runtime/tests/docs branch boundaries and byte-identical runtime mirror.



---

# Handoff update — 14 December 2026 (Display Peak numeric control)

## Implementation and CI validation complete

The user requested replacing the Symphony VP Display Peak Select with a Number entity.

Verified branch checkpoint after the documentation updates:
- `feature-validation`: `4f77aafa31c32011b1928c82f3b0ed8c435b5983`.
- `tests-and-docs`: `fabf27027ec821bead6cdec9fd50a9878c8bc8c8`.
- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` (unchanged).

CI passed on exact code/docs checkpoint `a108ce9f7265e9427ec524a78725085ca2f4fd24`; the later commits on `tests-and-docs` update documentation only.

- `feature-validation` now creates `number.<device>.tune_display_peak` with min 0, max 10,000, step 1, unit `nits`, and preferred `stepper` display mode.
- The schema's suggested `stops` no longer restrict the entity's advertised/writeable values.
- The same Number entity supports slider presentation through a user display-mode override or an activity slider widget bound to its value feature.
- Absolute writes validate the requested bounds and one-nit step. Increment/decrement use the per-device write lock and default to one nit, clamped at 0 and 10,000.
- `device.py` and `tune.py` are mirrored byte-for-byte to `tests-and-docs`.
- `tests/test_tune.py` covers entity type/options, arbitrary in-range writes, out-of-range rejection, and increment/decrement clamping at both bounds.
- `DECISIONS.md` and `TESTING.md` reflect the revised decision and implementation.
- Tests run **#142** passed all 40 tests on exact commit `a108ce9f7265e9427ec524a78725085ca2f4fd24`.
- ARM64 Test Bundle run **#104** passed on that same exact commit, including ARM64 build and archive upload.
- Physical Remote validation passed on 14 December 2026: the user confirmed Display Peak changes were sent successfully and appeared in the Symphony VP web UI.

## Next steps

1. Display Peak physical Remote validation is closed as PASS for the tested write path.
2. P3.2 dashboard removal cleanup is implemented and CI-passing; the next remaining P3 work is dashboard port configuration/persistence, bind-failure isolation, and multiple-device routing.

All standing branch rules remain in force: runtime only on `feature-validation`; tests/docs and runtime mirrors on `tests-and-docs`; `main` untouched; no merge, tag, or release without explicit approval.



---

# Handoff update — 14 December 2026 (Display Peak Remote validation passed)

## Current state

Physical Remote validation passed. The user confirmed that Display Peak Number entity changes were sent successfully and the updated value appeared in the Symphony VP web UI.

- `feature-validation` contains the runtime implementation.
- `tests-and-docs` contains the byte-identical runtime mirror, regression tests, CI workflows, and updated docs/README.
- Display Peak is a Number entity: 0–10,000 nits, step 1, unit `nits`; preferred presentation is stepper. Slider presentation is available through a Number display-mode override or an activity slider bound to `value`.
- Suggested schema `stops` do not restrict the allowed value range. Increment/decrement uses the serialized write path and clamps at both bounds.
- Tests #142 and ARM64 Test Bundle #104 passed on exact code commit `a108ce9f7265e9427ec524a78725085ca2f4fd24`; all 40 tests passed and the ARM64 package artifact was produced. Later docs commits do not change runtime code.

## Next-chat instructions

First inspect the live branch heads and read `docs/DECISIONS.md`, `docs/TESTING.md`, `docs/HANDOFF.md`, and `README.md` from `tests-and-docs`. Do not assume any historical SHA in this handoff is still the current branch head.

Display Peak physical Remote validation is complete and recorded as PASS for the tested write path. P3.2 configured-device dashboard cleanup is implemented and CI-passing. Continue with the remaining P3 work only; do not repeat P1/P2 physical tests the user has explicitly deferred.

## Branch and safety rules

- Runtime changes only on `feature-validation`.
- Tests, CI, README, and development documentation only on `tests-and-docs`; mirror runtime files byte-for-byte when runtime changes are authorized.
- Keep `main` untouched. No merge, tag, release, force-push, branch-policy change, or external Symphony VP repository modification without explicit approval.
- Distinguish implementation, automated CI, simulator, physical Remote, and live-device evidence.



---

# Handoff update — 14 December 2026 (P3.2 lifecycle cleanup complete)

## Current verified checkpoint

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` (unchanged).
- `feature-validation`: `f9beb4b19cb2651186c01fb77a7f938bd4526ace` (P3.2 plus Web Control idle-curve reset).
- P3.2 source/test checkpoint on `tests-and-docs`: `3514011bbdcc46c997e369959ca0afc2c610a2ca`. Dashboard idle-curve reset source/test is being validated on `tests-and-docs` commit `061912aff6d417058eefa4a7e685307e3db6b117`.
- Runtime `driver.py` and `web_control/__init__.py` blobs are identical across the development branches.
- Tests #167 passed on exact commit `3514011bbdcc46c997e369959ca0afc2c610a2ca`.
- ARM64 Test Bundle #131 passed on the same commit, including ARM64 build and archive upload.
- P3.2 removes dashboard registration and closes SSE subscribers only when a configured device is removed or all configuration is cleared. Ordinary disconnect/reconnect does not unregister it. Full-queue subscriber close is covered.
- Display Peak Number entity physical Remote write-path validation passed: changes were reflected in the Symphony VP web UI.

## Next work

The Web Control idle-curve reset is implemented and CI-passing. Tests #177 and ARM64 Test Bundle #141 passed on exact source/test commit 061912aff6d417058eefa4a7e685307e3db6b117, including ARM64 bundle archive upload. The next planned task remains configurable dashboard HTTP port setup and integration-level persistence, followed by runtime bind-failure isolation and multiple-device routing coverage. Inspect setup/configuration architecture before implementation and preserve the current branch policy.

## Standing rules

Runtime changes only on `feature-validation`; tests/docs and byte-identical runtime mirrors on `tests-and-docs`; `main` untouched. No merge, tag, release, force-push, branch-policy change, or external Symphony VP repository change without explicit approval. Do not resume deferred/skipped P1/P2 physical tests.


## Additional dashboard fix — idle curve reset (14 December 2026)

- User reported that metric values returned to dashes when content stopped, but the graph retained its last curve.
- Root cause: idle handling updated only the status label; lastCurve and the SVG curve/fill/markers were retained.
- app.js now clears the cached LUT and all curve rendering when there is no active input or the engine is explicitly stopped. Explicit present: false overrides stale frame metrics.
- Axes/layout remain visible, and a new LUT repopulates the graph on resumed processing.
- Source commit: f9beb4b19cb2651186c01fb77a7f938bd4526ace.
- Mirrored source and regression test commit: 061912aff6d417058eefa4a7e685307e3db6b117.
- Tests #177 (ID 49340109440) and ARM64 Test Bundle #141 (ID 49340110011) both passed on exact source/test commit 061912aff6d417058eefa4a7e685307e3db6b117. The ARM64 bundle was created and uploaded.


---

# Handoff update — 14 December 2026 (Web Control idle-curve visual validation passed)

## Current verified checkpoint

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` — unchanged release target.
- `feature-validation`: `f9beb4b19cb2651186c01fb77a7f938bd4526ace` — runtime through P3.2 and Web Control idle-curve reset.
- `tests-and-docs`: `e8c7c56ebfcd21c3c64281a8452fac7b2a927792` — runtime mirror, regression tests, CI workflows, and development docs before this documentation-only update.
- Tests #177 (ID `49340109440`) and ARM64 Test Bundle #141 (ID `49340110011`) passed on exact source/test commit `061912aff6d417058eefa4a7e685307e3db6b117`. The ARM64 bundle was built and uploaded.
- The user installed the updated bundle and confirmed the graph clears when content stops, stays blank when switching graph tabs while idle, and repopulates when processing resumes. **Manual visual validation: PASS.** The idle-curve fix is closed.
- Display Peak Number physical Remote write-path validation: PASS. P1/P2 physical validation statuses remain as documented; do not repeat tests the user deferred/skipped.

## Immediate next task

Implement configurable Web Control dashboard HTTP port setup and integration-level persistence. The current default is `9990`. Before coding:

1. Inspect the existing UC setup flow, config manager, device configuration schema, and how configuration is persisted/shared across configured devices.
2. Propose the smallest coherent design for a user-entered dashboard HTTP port, default `9990`, with one integration-level setting used consistently by all configured devices.
3. Clarify how this setting interacts with `UC_SYMPHONY_WEBVIEW_PORT`, `UC_SYMPHONY_WEBVIEW_BIND`, and `UC_SYMPHONY_WEBVIEW_URL`; establish precedence and migration/default behavior before implementation.
4. Keep native integration startup independent from the optional dashboard server. After port configuration, the next P3 tasks are bind-failure isolation and multiple-device dashboard routing coverage.

Do not start coding until the setup/configuration architecture has been inspected and a narrow implementation plan is presented.

## Standing branch and validation rules

- Runtime implementation only on `feature-validation`.
- Tests, CI, README, and development documentation only on `tests-and-docs`; mirror runtime files byte-for-byte when runtime changes are authorized.
- Keep `main` untouched. No merge, tag, release, force-push, branch-policy change, or external Symphony VP repository modification without explicit approval.
- Keep automated tests/CI, ARM64 package build, simulator validation, physical Remote validation, and live-device verification distinct.
- Do not repeat deferred/skipped P1/P2 physical checks unless the user explicitly reopens them.


---

# Handoff update — 14 December 2026 (ARM64 bundle workflow made manual-only)

- Updated `.github/workflows/build-test-bundle.yml` on `tests-and-docs` so `Build ARM64 Test Bundle` is triggered only by `workflow_dispatch`; push triggers were removed.
- Routine commits continue to run the lightweight Tests workflow. The ARM64 build/test bundle is now run on demand when an installable bundle or package-level verification is needed.
- The manually dispatched ARM64 workflow still performs compilation and unit tests before the ARM64 PyInstaller build and archive upload.
- Workflow change commit: `ff85af3bd4492cecdeae2a4aa8c75406b65323e2`.
- No runtime files or `feature-validation` files were changed. `main` remains untouched. No ARM64 run has been dispatched as part of this change.

## Historical immediate next task — configurable dashboard HTTP port

Resume the setup/configuration design decision before implementation. The proposed approach is one integration-level persisted setting, default `9990`, exposed in the existing setup flow and shared across configured devices. Do not place it in each device's `SymphonyVPConfig`. Resolve precedence with `UC_SYMPHONY_WEBVIEW_PORT`; keep `UC_SYMPHONY_WEBVIEW_BIND` independent and `UC_SYMPHONY_WEBVIEW_URL` as an advertised URL override. Await user confirmation of the setup-screen placement and restart behavior before coding.


---

# Handoff update — 14 December 2026 (configurable Web Control port implemented)

## Completed implementation scope

- Added a shared integration-level dashboard port setting stored in `web_control.json` alongside the existing integration configuration.
- Added Dashboard HTTP Port to the existing add/update Symphony VP setup form. Default is `9990`; valid range is `1`–`65535`; changes require an integration restart.
- Environment precedence: `UC_SYMPHONY_WEBVIEW_PORT` overrides the saved value; otherwise the saved setting is used; otherwise default to `9990`.
- `UC_SYMPHONY_WEBVIEW_BIND` remains independent. `UC_SYMPHONY_WEBVIEW_URL` remains an advertised URL override and does not change the listener.
- The server and automatically generated Web View URLs use the same resolved port.
- Added unit tests for persistence/defaults/precedence/validation/setup and listener URL consistency.
- ARM64 Test Bundle remains manual-only. Do not dispatch it automatically.

## Current task status

Implementation, automated tests, runtime mirroring, and CI validation are complete for this task. Tests #202 (run ID `49343759827`) passed on `e2e0bc38c463ed62c3ed61682cc3ed19bdda75e5`; latest Tests #208 (run ID `49344138906`) passed on `9a6817a14d96392b5bedcb7cddd504a6589098d5`. Compilation and the full unittest suite passed. All five changed runtime files have matching blob SHAs across `feature-validation` and `tests-and-docs`. ARM64 bundle validation was intentionally not run.

## Next steps

1. Verify all changed runtime files are byte-identical between `feature-validation` and `tests-and-docs`.
2. Check the automatic Tests workflow on the latest `tests-and-docs` commit and fix any failures.
3. Once tests pass, continue with the remaining P3 tasks: dashboard bind-failure isolation and multiple-device dashboard routing coverage.
4. Update this handoff with exact branch heads and CI run evidence.

Standing branch policy remains unchanged: runtime only on `feature-validation`; tests/docs and byte-identical runtime mirrors on `tests-and-docs`; `main` untouched. No release, tag, merge, force-push, or external Symphony VP repository changes without explicit approval.


## Verified branch heads and validation — 14 December 2026

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` — untouched.
- `feature-validation`: `ab7b9629025fd57e3207e7ef4b39e905b78c8e3c` — configurable dashboard port runtime.
- `tests-and-docs` validation checkpoint: `9a6817a14d96392b5bedcb7cddd504a6589098d5` — tests, byte-identical runtime mirror, README and development docs; subsequent commits updated validation notes only.
- Runtime file blob identities match across the two development branches for `__init__.py`, `setup_flow.py`, `webview.py`, `web_control/__init__.py`, and `web_control/settings.py`.
- Tests #208 (run ID `49344138906`) passed on `tests-and-docs` checkpoint `9a6817a14d96392b5bedcb7cddd504a6589098d5`, including compilation and full unittest discovery.
- Tests #202 (run ID `49343759827`) also passed on the implementation checkpoint.
- ARM64 Test Bundle was not dispatched. Its workflow remains manual-only.


---

# Handoff update — 14 December 2026 (P3 dashboard bind-failure isolation complete)

## Current verified checkpoint

- main: bca18c93835ae10347004800aa4bdb09a85c8777 — untouched.
- feature-validation: 24f6e74cf32c6c999c0919e0a372675db6a1d852 — transactional dashboard startup and configured listener port.
- tests-and-docs: current head — recheck before work. It retains the byte-identical runtime mirror and P3 regression tests. The tested source/test commit remains 78e5777558205a9a95bb0291c5571b88c1122951.
- Tests #213 (run ID 49346498187) passed on exact commit 78e5777558205a9a95bb0291c5571b88c1122951. Compilation passed and all 63 unit tests passed.
- All 16 runtime files were verified byte-identical across feature-validation and tests-and-docs.
- ARM64 Test Bundle was not dispatched; its workflow remains manual-only. No simulator, physical Remote, or live Symphony VP validation was performed for this task.

## P3 bind-failure implementation

- WebControlServer.start() now uses self.port, so the actual listener follows the resolved integration setting/environment precedence instead of independently reading the environment/default.
- AppRunner.setup() and TCPSite.start() are both inside the protected startup sequence.
- Any startup failure triggers best-effort runner cleanup, resets runner/site references, and re-raises the original exception.
- The existing integration-level handler logs the optional dashboard startup failure and continues native UC initialization and configured-device registration.
- The Web View factory suppresses dashboard advertisement when is_running is false.
- Tests cover runner setup failure, TCP bind failure, cleanup, retry after failure, native initialization despite dashboard failure, and Web View suppression.

## Immediate next task — P3 multiple-device routing and SSE isolation

Inspect current routing/registration behavior, then add focused tests using at least two configured Symphony VP devices. Verify:

1. Each dashboard HTTP route resolves only to its configured device.
2. Each SSE subscription receives only its device's initial state and subsequent telemetry/connection events.
3. Publishing device A telemetry does not update device B subscribers, and vice versa.
4. Removing one device closes only its subscribers and removes only its routes.
5. Disconnect/reconnect does not unregister either device's dashboard state.

Keep the implementation narrow. Runtime changes only on feature-validation; tests and docs only on tests-and-docs; mirror runtime files byte-for-byte. Inspect the live branch heads and CI before making further changes.

## Standing rules

- Do not modify main, merge, tag, publish a release, force-push, or modify the external Symphony VP project without explicit approval.
- Do not dispatch the ARM64 Test Bundle unless specifically requested/approved.
- Do not repeat physical Remote tests previously deferred or skipped.
- Keep implementation, unit tests/CI, simulator testing, physical Remote testing, ARM64 builds, and production observations distinct.


---

# Handoff update — 14 December 2026 (P3 multi-device dashboard isolation complete)

## Current verified checkpoint

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` — unchanged.
- `feature-validation`: `bd820d241380c494f3d6d33ebf21c2a8c959a621` — narrow SSE removal-race guard added.
- `tests-and-docs`: documentation is being updated after the passing test checkpoint `b26f1cbdb3b740fec0ba508ede6bc67e32ebaa7e`; recheck the live head before the next task.
- The changed runtime file `intg_symphonyvp/web_control/__init__.py` is byte-identical across `feature-validation` and `tests-and-docs`, blob `9a2776e5153d5fda875ce62df34a12cd2c73feec`. The other runtime files were not changed; the previously verified 16-file runtime mirror remains intact.
- Tests #228 (run ID `49350780551`) passed compilation and all 68 unit tests on exact test commit `b26f1cbdb3b740fec0ba508ede6bc67e32ebaa7e`.
- No ARM64 Test Bundle was dispatched. No simulator, physical Remote, or live Symphony VP validation was performed for this task.
- No merge, tag, release, force-push, branch-policy change, or external Symphony VP project modification occurred.

## P3 multi-device result

- Two-device dashboard routes/assets and independent initial SSE status/connection events are covered.
- Telemetry isolation is explicitly checked in both directions; subscribers receive only their own device's updates.
- Removing device A closes A's stream and removes A's route while B remains registered, reachable, and able to receive telemetry.
- Ordinary disconnect does not unregister dashboard state. Simulated disconnect/reconnect transitions reuse the existing SSE subscriber; its registration count remains one.
- The delayed `StreamResponse.prepare()` regression test reproduced a real race: removal could occur during the await, followed by late queue registration for the removed device.
- Runtime now checks that the registry still maps the ID to the exact same device instance after response preparation. If not, it ends the response without adding a subscriber.
- The race guard is the only runtime change in this task and is mirrored byte-for-byte to `tests-and-docs`.

## Next task — Priority 4 setup and API validation

Before coding, inspect the current setup flow and API client implementation, then present a narrow plan. The current plan in `docs/TESTING.md` calls for:

1. Normalize setup host input by trimming whitespace, removing an optional `http://` scheme and trailing slashes, and clearly rejecting unsupported schemes or paths.
2. Handle bare IPv6 literals correctly when constructing the API base URL, including brackets where required.
3. Require the setup probe response to contain `api_version == 1`; return a useful setup error for missing or unsupported versions.
4. Add focused tests for hostnames, IPv4, bare IPv6, whitespace, scheme/trailing-slash normalization, invalid hosts, and API-version mismatch.
5. Preserve integer port validation from 1 through 65535.

Do not start coding until the setup/API architecture has been inspected and the narrow plan has been presented. Do not expand this into unrelated connection, dashboard, or release work.

## Standing rules

- Runtime implementation only on `feature-validation`.
- Tests, workflows, README, and development documentation only on `tests-and-docs`; mirror runtime files byte-for-byte whenever runtime changes are made.
- Keep `main` untouched. No merge, tag, release, force-push, branch-policy change, or external Symphony VP repository modification without explicit approval.
- Do not dispatch the ARM64 Test Bundle unless there is a specific reason and explicit approval.
- Do not repeat P1/P2 physical Remote tests the user previously deferred or skipped.
- Keep implementation, unit tests/CI, simulator, physical Remote, ARM64 package, and live-device evidence distinct.


---

# Handoff update — 14 December 2026 (Priority 4 setup/API validation implemented)

## Implementation

The user approved the P4 plan after the setup flow, API client, probe, configuration model, and existing tests were inspected.

- Host input is trimmed; an optional `http://` scheme and trailing slashes are accepted and removed.
- Host validation rejects unsupported schemes, paths, credentials, query/fragment components, embedded ports, malformed IPv4/IPv6, and invalid hostnames with actionable setup errors.
- Normalized hosts are stored as bare hostname/IP values.
- The API client and setup probe share a base-URL builder. Bare IPv6 literals are bracketed in HTTP URLs; bracketed IPv6 input is normalized.
- Setup requires `/api/info` to return `api_version` as the exact integer `1`. Missing and unsupported versions are rejected.
- Existing strict API port validation from 1 through 65535 is preserved.

## Branches and runtime mirroring

- `main` remains unchanged at `bca18c93835ae10347004800aa4bdb09a85c8777`.
- `feature-validation` contains the P4 runtime implementation; current runtime commit before this handoff update: `c2a86e7a73ffef449275b0a4bc7605f5a22297c6`.
- Four changed runtime files are byte-identical across `feature-validation` and `tests-and-docs`: `intg_symphonyvp/config.py`, `setup_flow.py`, `api_client.py`, and `probe.py`.
- Tests were added on `tests-and-docs` in `tests/test_setup_flow.py`, `tests/test_api_client.py`, and `tests/test_probe.py`.
- The P4 source/test commit was `031ae6b30ba97ad483e5daf6f3c83efb51e6f6d4`; Tests #251 passed compilation and all 75 unit tests on that exact commit. Later commits update documentation only.

## Validation scope

Automated tests cover hostname, IPv4, bare/bracketed IPv6, whitespace, optional scheme/trailing-slash normalization, invalid host inputs, IPv6 probe URL formatting, missing/unsupported API versions, and existing API port constraints. Await the Tests workflow for compilation and full-suite confirmation.

No ARM64 Test Bundle was dispatched. Simulator, physical Remote, and live Symphony VP validation were not performed for P4. Do not repeat P1/P2 physical tests the user previously deferred or skipped.

## Next step

Check the latest Tests workflow on the final `tests-and-docs` commit, review its job result, and fix any P4 regression before calling the task complete. Then verify all runtime files remain byte-identical between the two development branches and record the exact final branch heads and CI run evidence. Priority 5 release engineering remains separate and is not authorized by this P4 approval.

## Standing rules

- Runtime implementation only on `feature-validation`.
- Tests, workflows, README, and development docs only on `tests-and-docs`; mirror runtime files byte-for-byte whenever runtime changes are made.
- Keep `main` untouched. No merge, tag, release, force-push, branch-policy change, or external Symphony VP repository modification without explicit approval.
- ARM64 Test Bundle remains manual-only; do not dispatch it without a specific reason and explicit approval.
- Do not repeat deferred/skipped physical Remote tests.
- Keep implementation, automated CI, simulator, physical Remote, ARM64 package, and live-device evidence distinct.


## Final P4 checkpoint — 14 December 2026

- `main`: `bca18c93835ae10347004800aa4bdb09a85c8777` — unchanged.
- `feature-validation`: `c2a86e7a73ffef449275b0a4bc7605f5a22297c6` — P4 runtime implementation complete.
- `tests-and-docs`: the P4 source/test checkpoint was `99b64aa531327d5aae04de97840e921cf6708935`; subsequent commits update README and development documentation. Recheck the live head before continuing.
- All four changed runtime files were checked and have identical blob SHAs on the two development branches.
- Seven focused test methods were added across setup-flow, API-client, and probe tests. Existing API port validation remains in place.
- Tests #251 (run ID `49353439201`) passed compilation and all 75 tests on exact source/test commit `031ae6b30ba97ad483e5daf6f3c83efb51e6f6d4`.
- The available GitHub Actions lookup returned no Tests workflow run/status for the P4 commits. Compilation and full-suite CI are therefore **not yet confirmed**; do not describe P4 as CI-passing until a run is observed.
- ARM64 Test Bundle was not dispatched. No simulator, physical Remote, or live Symphony VP validation was performed.
- No merge, tag, release, force-push, branch-policy change, or external Symphony VP repository modification occurred.


## P4 CI closure — Tests #251

Tests #251 (run ID `49353439201`) completed successfully on exact source/test commit `031ae6b30ba97ad483e5daf6f3c83efb51e6f6d4`. Dependency installation, `python -m compileall -q intg_symphonyvp tests`, and all 75 unit tests passed. The workflow had one `unit-tests` job and it completed successfully.

No ARM64 Test Bundle was dispatched. P4 has automated implementation/test/CI closure; it does not claim simulator, physical Remote, or live Symphony VP validation.


## P5 release engineering handoff — 2026-12-14

Branch checkpoint:

- `main`: `4c8b40b69e595e1e5a8fdcaf933d53f2104fc3ac` — release-candidate branch now has the P4 runtime, nine test modules, Tests workflow, corrected public README, and `aiohttp==3.14.5` pin.
- `feature-validation`: `c2a86e7a73ffef449275b0a4bc7605f5a22297c6` — runtime-only development branch; unchanged by this P5 work.
- `tests-and-docs`: development docs/tests branch; runtime files remain mirrored byte-for-byte.

All 16 runtime files were checked by Git blob SHA and match across `main`, `feature-validation`, and `tests-and-docs`. `main` is three commits ahead of `feature-validation` only because of branch promotion/release-preparation commits; no runtime-file differences were introduced by P5.

The first `main` CI run (#256) passed compilation and 75 tests on `7605b7cc9270c7cf12cd91fcb1342499032c4919`. The current main SHA still needs an exact-head CI run. Do not claim the latest SHA is fully CI-validated until that run is observed.

Next work: get exact-head CI evidence, implement and review the tag-triggered ARM64 release workflow (not the manual Test Bundle), complete the packaging/reference cleanup audit, obtain the user's license decision, perform the package lifecycle checks on the Remote, then update release notes. Creating a tag or publishing a release remains a separate explicit approval. Keep `main` free of development-only documentation and do not merge the divergent `tests-and-docs` branch wholesale.


---

# Current handoff — P5 release engineering and Compare behavior clarification (14 December 2026)

## Verified live branch state

- `main`: `3a516079c158f56d74f617a5e9a77beae05fe896` — release-preparation branch.
- `feature-validation`: `c2a86e7a73ffef449275b0a4bc7605f5a22297c6` — runtime-only development branch through P4.
- `tests-and-docs`: `70f441cdba2120401bd4797156674116d2c72ffb` — development tests/workflows/docs and byte-identical runtime mirror.
- Tests workflow #262 (run ID `49356032963`) passed compilation and all 75 tests on the exact current `main` head. [View run](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49356032963).
- All 16 runtime files were checked by Git blob SHA and are byte-identical across `main`, `feature-validation`, and `tests-and-docs`. This verifies runtime file content, not strict branch ancestry.

## Current project status

- P1–P4 implementation and automated test/CI work is complete as recorded in this handoff and `TESTING.md`.
- P4 passed Tests #251 on exact source/test commit `031ae6b30ba97ad483e5daf6f3c83efb51e6f6d4` (compilation and 75 tests).
- P5 main-branch promotion/release preparation is in place; exact-head CI on `main` is now confirmed by Tests #262.
- ARM64 Test Bundle is still manual-only and was not dispatched for this checkpoint.
- No tag or GitHub Release exists. No LICENSE has been selected or added.
- No release workflow has yet been created. No physical Remote package lifecycle validation has been performed.

## Compare action — verified behavior and agreed future design

- Current native action: `Compare (30 s)`; it sends `POST /api/compare` with `seconds: 30` and starts the temporary processing bypass.
- The current integration action is start-only. It does not stop comparison early, does not toggle on a second press, and does not change its label. Symphony VP restores processing automatically after 30 seconds.
- Upstream API supports stopping early with `POST /api/compare` and `{"seconds":0}`.
- Agreed direction: a single fixed-label UC button should start comparison when inactive and stop it when active. Do not assume UC supports dynamically changing the button label/state. The Remote starts/stops the bypass; the visual A/B comparison is made by looking at the display.
- This toggle is not implemented. Before coding, inspect whether authoritative `compare_s` (or equivalent) is already available and reliably updated through the existing `/api/live` SSE/status flow. Do not add a second API session or frequent polling. Define behavior for unknown/stale state and command failures, then add focused tests for start, early stop, timeout/auto-restore, state transitions, and failures.

## Immediate next work — continue P5 release engineering

The next chat should resume P5, not reopen P1–P4 or start the Compare enhancement by default. Follow the authoritative checklist in `docs/TESTING.md` and inspect current files/workflows before editing.

1. Review the current `main` tree and existing ARM64 Test Bundle workflow. Design and implement a separate tag-triggered ARM64 release workflow that checks out the exact tag, validates the version against `driver.json` and `pyproject.toml`, installs/builds in the supported Unfolded Circle ARM64 environment, runs compile/tests, validates archive structure/executable permissions/required assets, generates SHA-256, and attaches archive plus checksum to a GitHub Release.
2. Keep the existing ARM64 Test Bundle workflow manual-only. Do not dispatch it unless explicitly approved.
3. (Completed 14 December 2026.) Audited and, with explicit user approval, removed the root `web-control/` prototype (including `index.html.old`) and `docs/WEB_CONTROL_PROMPT.md`. Kept `docs/WEB_CONTROL.md` and updated it to describe the packaged runtime as the sole dashboard implementation.
4. Ask the user to choose a license before adding a LICENSE file; do not choose one on their behalf.
5. Plan the separate physical Remote package lifecycle validation: clean install, startup, restart, upgrade, removal, and reinstall. Do not conflate this with the P1/P2 functional tests the user deferred/skipped.
6. Prepare release notes and a release-readiness summary. Obtain separate explicit approval before creating a version tag or publishing a GitHub Release.

## Standing rules

- Runtime changes: `feature-validation` only; mirror runtime files byte-for-byte to `tests-and-docs` and verify.
- Tests, workflows, and development docs: `tests-and-docs`. `main` remains the release target and already has the approved Tests workflow/test suite; do not merge divergent `tests-and-docs` history wholesale.
- No tag, release, force-push, unapproved branch-policy change, external Symphony VP repository change, or manual ARM64 workflow dispatch without explicit user approval.
- Do not repeat deferred/skipped P1/P2 physical functional tests.
- Keep implementation, unit/CI, ARM64 package build, simulator, physical Remote, and live-device evidence distinct.
- Before any work, read `docs/DECISIONS.md`, `docs/TESTING.md`, and this handoff, then recheck live branch heads and CI. Do not trust historical checkpoint SHAs without verification.


---

# Handoff update — 14 December 2026 (P5 ARM64 release workflow added)

## Verified branch and CI state

- `main`: `ae5a0a62e83266f6712118675804cb85d20b5834` — release workflow added.
- `feature-validation`: `c2a86e7a73ffef449275b0a4bc7605f5a22297c6` — runtime-only branch, unchanged.
- `tests-and-docs`: `4a9328fbf0d76a8fcea286d28dbe24fbfdd6b161` before this handoff documentation update.
- Tests #268 (run ID `49360123245`) passed on exact `main` commit `ae5a0a62e83266f6712118675804cb85d20b5834`.
- GitHub Actions recognizes `.github/workflows/release-arm64.yml` as an active workflow.
- No tag, GitHub Release, manual dispatch, or ARM64 package build was performed.

## Release workflow design

The user approved keeping the release workflow on `main`, without merging the divergent `tests-and-docs` history. The workflow has:
- `push.tags: v*` — build and validate the exact tagged commit; upload the archive and SHA-256 as workflow artifacts.
- `workflow_dispatch` — explicitly select a branch, tag, or commit; build and validate it; upload workflow artifacts only.
- `release.published` — rebuild the exact published release tag and attach the archive/checksum to the existing GitHub Release.
- No ordinary branch-push or pull-request trigger; no automatic tag or Release creation.

The pipeline validates version metadata, runs compileall and unit tests, uses the existing Unfolded Circle ARM64 PyInstaller image, checks the Remote bundle layout, executable bit, driver metadata and all dashboard static assets, creates the archive, and generates/checks SHA-256.

The existing `.github/workflows/build-test-bundle.yml` on `tests-and-docs` remains manual-only and was not changed or dispatched. The new workflow's actual ARM64 build and Release attachment remain **Not tested** until an authorized tag/manual/release event is run.

## Obsolete prototype audit

The former root `web-control/` directory was a standalone disposable PoC with its own server, requirements, and static files. The packaged runtime is exclusively under `intg_symphonyvp/web_control/`; the Test Bundle workflow packages only `intg_symphonyvp/web_control/static/`. The prototype and old `docs/WEB_CONTROL_PROMPT.md` handoff have since been removed with user approval. `docs/WEB_CONTROL.md` remains the current dashboard documentation.

Cleanup was completed with explicit user approval on 14 December 2026. All seven root `web-control/` files and `docs/WEB_CONTROL_PROMPT.md` were removed; README and `docs/WEB_CONTROL.md` were updated. Recursive tree verification confirmed the paths are absent.

## Next steps

1. Obtain approval for the proposed obsolete-prototype cleanup, then remove only those audited paths and update references.
2. Obtain the user's license selection before adding a LICENSE file.
3. Perform the separate physical Remote package lifecycle checks: clean install, startup, restart, upgrade, removal, and reinstall. Do not repeat the P1/P2 functional tests already deferred/skipped.
4. Prepare release notes/readiness summary.
5. Do not create a tag or publish a GitHub Release without separate explicit approval. Do not dispatch the new manual workflow unless specifically requested.

The Compare start/stop toggle remains a documented follow-up and must not displace P5 release engineering unless the user reprioritizes it.


## Handoff update — obsolete prototype cleanup completed (14 December 2026)

- Deleted all seven files from root `web-control/`, including `index.html.old`, and deleted `docs/WEB_CONTROL_PROMPT.md`.
- Kept `intg_symphonyvp/web_control/` and `docs/WEB_CONTROL.md`.
- Updated README and dashboard documentation. Recursive tree verification confirms no root prototype files or old prompt remain.
- No runtime code or package inputs changed. Tests #281 were triggered on the cleanup commit and should be checked for final status before the next release-engineering step.

## License decision — 14 December 2026

- The repository is licensed under the Mozilla Public License 2.0 (MPL-2.0), consistent with the licensing approach used by the HTP-1 and Fire TV integration projects.
- The full, unmodified MPL-2.0 text is provided in the root `LICENSE` file.
- `pyproject.toml` declares the package license as `MPL-2.0`; the public README links to the license.
- This is a repository licensing/documentation change only. No runtime implementation or dependency code was changed. Existing third-party dependencies retain their own licenses.

---

# Current handoff — Symphony VP 0.1.0 release approval pending (14 December 2026)

## Repository and branch policy

Repository: [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

- `main` is the release candidate branch. Verified release-candidate commit: `4d230b055ac7a7a16f969411efa30e1baa1ad4cd`.
- `feature-validation` is the runtime development branch. Last verified head: `4ae7d4e0f1b32c37c813f495ec9100d0b071855f`.
- `tests-and-docs` contains tests and development documentation; applicable runtime files are mirrored byte-for-byte from `feature-validation`.
- Do not merge the divergent `tests-and-docs` history wholesale into `main`.
- No force-push, unapproved runtime change, external Symphony VP project modification, tag, or GitHub Release.
- Documentation-only release-readiness updates in this handoff were made on `tests-and-docs`. Recheck the live branch heads before any further repository operation.

## Release candidate and evidence

The release candidate is `main` at:

`4d230b055ac7a7a16f969411efa30e1baa1ad4cd`

- Tests workflow #287 (run ID `49362188491`) passed compilation and all 75 unit tests on that exact commit.
- Manual ARM64 release-package workflow run #1 (run ID `49366193894`) successfully built and validated that exact `main` commit. Dependency installation, compilation, all 75 tests, ARM64 PyInstaller build, Remote install-bundle assembly, archive layout/permissions/dashboard assets, SHA-256 generation, and artifact upload all passed.
- Workflow artifact: `release-package-0.1.0`, artifact ID `16798381147`, approximately 16.5 MB. SHA-256: `88b149fcbf1566d86573420c3a87dbae1651fc6bea2610d078f7af5c4237a197`.
- The artifact is a temporary workflow artifact, not a GitHub Release asset; it expires 30 days after upload.
- Physical Remote package install/upgrade validation passed. The user confirmed sensors, selects, and Web Control behaved as expected and explicitly reported the package lifecycle test passed.
- Dependency pins: `ucapi==0.8.0`, `ucapi-framework==1.10.0`, `aiohttp==3.14.5`. `driver.json` and `pyproject.toml` agree on version `0.1.0`.
- Repository license: MPL-2.0. README and package metadata are aligned.
- No tag or GitHub Release exists. The release workflow does not create either.

Useful workflow links:
- [Tests #287](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49362188491)
- [Manual ARM64 package build #1](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49366193894)

## Documentation completed

- `docs/DECISIONS.md`: schema-cache review closed. Keep the complete per-device cache in the integration config/backup; no runtime or backup-format change.
- `docs/TESTING.md`: P5 release checklist reconciled with evidence; completed, unverified, deferred, manual-build, tag-build, and published-release states are distinguished.
- `docs/RELEASE_NOTES.md`: drafted 0.1.0 release notes and known limitations.
- This handoff updated to the current release-approval stage.

### Schema-cache decision

Retain the full schema cache. It is required for offline entity registration, survives disconnects, and is refreshed after successful discovery. The inspected integration backup was 46,655 bytes; the schema cache is metadata, not a current-settings snapshot or credentials. Moving or trimming it would add backup/restore and migration complexity while weakening offline registration.

Separate hardening findings are recorded for later: exact runtime API-version enforcement, deeper nested-cache validation, cache age/revision handling, and refreshing already-registered entities when schema definitions drift. These are not changes for 0.1.0.

## Validation scope and known limitations

Passed:
- Exact release-candidate CI: all 75 tests and compilation.
- Manual ARM64 package build and archive validation.
- Physical Remote package installation/upgrade and user-confirmed package lifecycle test.
- Native sensors, selects, and Web Control smoke validation.
- Previously completed offline startup and automatic recovery, established connection outage/recovery, and external profile synchronization checks.

Not performed or not verified:
- Unfolded Circle simulator validation.
- Physical standby/wake recovery.
- Physical invalid optional Web View configuration test.

Explicitly deferred to production by user decision:
- Physical rapid repeated brightness increments.
- Physical idle dashboard heartbeat verification.
- Physical event-aware/coalescing behavior verification.

Do not represent these as passes. Do not repeat deferred P1/P2 checks unless the user explicitly reopens them.

Known product limitations for 0.1.0:
- Compare starts a 30-second bypass; early-stop/toggle is not implemented.
- Live Dashboard is read-only.
- Dashboard telemetry is in-memory only; it can initially be empty after offline startup until new telemetry arrives.
- Symphony VP HTTP API version 1 is required. Keep the API and Remote on a trusted network.

## Remaining release sequence

1. Validation-scope acceptance is complete: the user accepted the documented simulator and physical checks not performed or deferred.
2. User reviews `docs/RELEASE_NOTES.md`.
3. Obtain separate explicit approval to create tag `v0.1.0` and publish the matching GitHub Release.
4. Only after that approval, create the version tag on the approved exact `main` commit. The tag-triggered workflow must build/test that exact tag and upload its archive/checksum as workflow artifacts.
5. Publish the matching GitHub Release. The release-published workflow then builds the same tag and attaches the archive and checksum to that existing Release.
6. Verify the published assets and checksum independently.

Do not dispatch another manual ARM64 build; the existing artifact already provides manual-build evidence. Do not create a tag, publish a Release, or move `main` as part of documentation work.

## Standing validation distinctions

Always distinguish implementation, unit/CI, simulator, physical Remote, live-device, manual ARM64 artifact build, tag-triggered build, and published Release evidence. A successful manual artifact is not a tag-triggered build and is not a published Release asset.


---

# Handoff update — malformed optional Web View URL review and release audit (14 December 2026)

## Finding and regression coverage closure

A review of the current implementation confirmed that malformed optional `UC_SYMPHONY_WEBVIEW_URL` values are already handled in both `main` and `feature-validation`. In `intg_symphonyvp/webview.py`, `create_webview()` validates the advertised base URL inside a `try` block, catches the expected `ValueError`, logs a warning, and returns no Web View entity. The two branches' `webview.py` files were confirmed byte-identical (blob `de7f5300e03738ec1be5eb6354abf25949c9e9b0`).

This is not a missing runtime fix and no duplicate exception handler should be added. The guard is deliberately narrow: unrelated construction/programming errors must not be swallowed.

The requested test-only follow-up is now complete on `tests-and-docs`:

1. A malformed override such as `192.168.1.5:9990`, with the dashboard server marked as running, suppresses the Web View entity and logs the configuration warning.
2. Native sensor and available tuning entity registration continues when the optional Web View is suppressed.
3. A valid advertised URL still creates the Web View entity.

Tests workflow #302 (run ID `49385332783`) passed on `tests-and-docs` commit `4d2da0dcc12bf3c9e4dd9af69ac2e694d39c6888`. No runtime patch was required. This regression coverage is not a release blocker.

## Current independently verified release checkpoint — 14 December 2026

Live branch heads:
- `main`: `4d230b055ac7a7a16f969411efa30e1baa1ad4cd` — exact release candidate; unchanged.
- `feature-validation`: `4ae7d4e0f1b32c37c813f495ec9100d0b071855f`.
- `tests-and-docs`: `4d2da0dcc12bf3c9e4dd9af69ac2e694d39c6888`.

Release evidence on the exact `main` candidate:
- Tests #287 (run ID `49362188491`) passed compilation and all 75 tests.
- Release ARM64 Package #1 (run ID `49366193894`), manually dispatched with `main` as its target, successfully installed dependencies, compiled, passed all 75 tests, built the ARM64 executable, validated the Remote bundle/archive and dashboard assets, generated/checked SHA-256, and uploaded the artifact.
- Artifact: `release-package-0.1.0`, ID `16798381147`, approximately 16.5 MB. SHA-256: `88b149fcbf1566d86573420c3a87dbae1651fc6bea2610d078f7af5c4237a197`.
- The artifact is a temporary workflow artifact, not a GitHub Release asset; it expires 30 days after upload.
- Physical Remote package lifecycle validation and user-confirmed sensor, select, and Web Control operation passed.
- `driver.json` and `pyproject.toml` both declare `0.1.0`; dependency pins are consistent; README and release notes describe the current implemented scope.

The release workflow trigger audit:
- `.github/workflows/release-arm64.yml` on `main` currently supports version-tag pushes (`v*`), manual dispatch with an explicit `target_ref`, and `release.published`. Its manual-dispatch path was exercised successfully by run #1. The tag-push path and published-Release attachment path have not yet been exercised.
- `.github/workflows/build-test-bundle.yml` on `tests-and-docs` currently has only `workflow_dispatch`. Historical run #152 (run ID `49341179265`) was a push-triggered run against commit `6b5fddec19f90a50c3ddcb08ab61cb31e9321454`, whose workflow revision still included push triggers. The workflow was subsequently changed to manual-only; this historical run does not describe the current trigger configuration.

No open PRs, `v0.1.0` tag, or GitHub Releases were present at this audit. No tag or Release was created. The user has accepted the documented validation scope but has not authorized either release action.

## Remaining release actions

1. User accepts the documented validation scope, including simulator validation not performed, physical standby/wake and malformed-URL checks not verified, and the physical P1/P2 checks explicitly deferred to production.
2. User reviews/accepts `docs/RELEASE_NOTES.md`.
3. Obtain separate explicit approval to create `v0.1.0` on the exact `main` commit above and publish the matching GitHub Release.
4. After approval, create the tag on that exact commit and verify the tag-triggered ARM64 build succeeds.
5. Publish the matching GitHub Release; verify the release-published workflow rebuilds the same tag and attaches the archive and checksum.
6. Independently download the published assets and verify the archive checksum.

Do not repeat the manual ARM64 build. Do not create a tag, publish a Release, move `main`, merge divergent branch histories, or modify runtime code without the corresponding explicit approval.


---

# Handoff update — 14 December 2026 (next-session focus: corrective items 2 and 4)

## Current corrective-release checkpoint

The v0.1.0 release remains immutable. The proposed corrective release is v0.1.1; no tag or release has been created.

- **Item 1 — Display Peak schema bounds:** implementation, schema-based regression tests, README/decision documentation, and CI are complete. Tests workflow #313 passed all 75 tests on exact source/test commit `a632cf781dd70bccf890f86fa7acf61917c89813`. The corrected physical Remote range/write check remains outstanding. Keep this separate from the original live-server observation that 137 was accepted and out-of-range values were rejected.
- **Item 2 — disconnect race:** not implemented in the repository. A candidate lock-based fix was observed in a scratch copy only. This is the first implementation focus for the next session.
- **Item 3 — public README:** complete on `feature-validation` (31 sensor entries and Dashboard HTTP Port setup). The `tests-and-docs` tracker records the documentation completion. Do not overwrite the public README with the older development README from `tests-and-docs`.
- **Item 4 — Compare start/stop toggle:** not implemented. This is the second implementation focus, after item 2.

## Immediate next-session work

Work only on corrective items 2 and 4, in that order. Start by verifying live branch heads and current files; the SHAs in earlier sections are historical and must not be assumed current.

### Item 2 — serialize disconnect with initial connection

1. Inspect current `intg_symphonyvp/device.py`, all connect/disconnect and recovery-worker paths, relevant tests, and the pinned `ucapi-framework==1.10.0` lifecycle/cancellation behavior.
2. Establish lock ordering and cancellation semantics before changing code. In particular, do not stop a worker before waiting for an in-progress connection if that connection could create the worker afterward. Avoid deadlocks and unbounded waits.
3. Add a deterministic event/barrier-based regression test: hold initial connection/discovery open, request disconnect, release the delayed attempt, and verify the device remains disconnected with no late live state or orphaned SSE/settings worker.
4. Retain coverage for normal connect, concurrent connect, failed-connect retry, cancellation/retry, and reconnect after a completed disconnect.
5. Implement the narrow runtime fix on `feature-validation`; mirror the changed runtime file byte-for-byte to `tests-and-docs`; add/update tests and development docs on `tests-and-docs`; run the automatic Tests workflow. Do not dispatch the manual ARM64 workflow unless separately approved.

### Item 4 — Compare start/stop toggle

Do not begin with UI assumptions or implement based only on the earlier handoff statement that `POST /api/compare` with `seconds: 0` stops Compare. Revalidate the current authoritative Symphony VP API and status/SSE schema first.

1. Inspect current integration command/entity code and `/api/live` SSE/status handling; inspect authoritative Symphony VP API documentation/source for Compare start, early stop, active state, and automatic expiry.
2. Identify a reliable active/inactive state signal, how its expiry is represented, and how disconnect/stale/unknown state must be handled. Reuse the existing SSE flow; do not add a frequent polling loop or a second API session.
3. Confirm the Unfolded Circle entity model supports the intended interaction. Prefer a fixed-label start/stop action if a genuine stateful toggle is unsupported; do not assume dynamic labels or a state button are available.
4. Define behavior for start, stop, automatic 30-second expiry, repeated commands, command failure, disconnect, and unknown/stale telemetry before implementation.
5. Add focused regression tests for those transitions, then update the public README and relevant development docs only where behavior is user-facing.
6. Validate against the live Symphony VP server and physical Remote as separate evidence gates; do not claim physical validation from unit tests.

## Branch and release boundaries

- Runtime implementation only on `feature-validation`.
- Tests, CI, and development documentation only on `tests-and-docs`; mirror any changed runtime files byte-for-byte.
- Keep `main` unchanged and the published `v0.1.0` tag/Release immutable.
- Do not merge, tag, publish, force-push, dispatch the manual ARM64 workflow, change branch policy, or modify the external Symphony VP project without explicit approval.
- Keep implementation, unit/CI, live-server, physical Remote, and ARM64 evidence distinct.
- Do not expand the corrective scope beyond items 2 and 4 without discussion.


---

# Current corrective checkpoint — Compare toggle implemented; disconnect race next (14 December 2026)

## Item 4 — Compare start/stop toggle

The implementation is on feature-validation and the test branch carries the byte-identical runtime mirror. The fixed-label button.*.compare entity and existing entity ID are preserved, avoiding an entity-type change and reconfiguration of the Remote control.

- Runtime commit: 2ab974df6b7340e4d1ca574895fea48ebc1103a0.
- Runtime files changed: intg_symphonyvp/device.py and intg_symphonyvp/tune.py.
- The command uses fresh compare_s state from the existing SSE/status path. It sends seconds: 30 when inactive and seconds: 0 when active.
- Missing, invalid, or more-than-two-second-old telemetry is treated as unknown; the command fails safely without issuing a request.
- The API response is validated and used for immediate reconciliation. Existing SSE updates track the timer and automatic expiry; countdown ticks do not trigger a native Remote update unless the active/inactive state changes.
- Focused tests cover start/stop, automatic expiry through SSE, stale/unknown state, API failure, and Button command routing.

Tests workflow #323 (run ID `49415001255`) passed compilation and all 80 tests on exact test/docs commit `52086d015e32652a979be1fd66939de95cf38165`. Live-server and physical Remote validation remain separate and outstanding. No ARM64 workflow was dispatched.

## Item 2 — disconnect race

This is now the next implementation focus. Use the previously reviewed lifecycle approach: acquire the existing _connect_lock at the beginning of disconnect(), then stop workers and complete framework teardown while holding it. Add the deterministic delayed-discovery barrier test first or in the same focused change. Preserve concurrent-connect, failed-connect retry, cancellation/retry, and reconnect coverage.

## Branch/release guardrails

- main remains at 4d230b055ac7a7a16f969411efa30e1baa1ad4cd; do not update it.
- feature-validation contains runtime implementation only; tests-and-docs contains tests/development docs and the byte-identical runtime mirror.
- The published v0.1.0 tag and Release remain untouched.
- No merge, tag, publication, force-push, or manual ARM64 workflow dispatch is authorized.


---

# Corrective checkpoint — items 4 and 2 implemented (14 December 2026)

## Item 4 — Compare toggle

- Runtime commit: `2ab974df6b7340e4d1ca574895fea48ebc1103a0`; README follow-up commit: `5dda9882121940d7de48fdec47df92e013334240`.
- Test/docs commit: `52086d015e32652a979be1fd66939de95cf38165`.
- Tests workflow #323 (run ID `49415001255`) passed compilation and all **80 tests** on that exact test/docs commit.
- The fixed-label existing Button entity and entity ID are preserved. Fresh `compare_s` selects start (30 seconds) or stop (zero seconds); stale/unknown state fails safely; the existing SSE stream tracks automatic expiry.
- Live Symphony VP and physical Remote validation remain outstanding. No ARM64 workflow was dispatched.

## Item 2 — disconnect race

- Runtime commit: `16a8fb4c362ee973ee3e270efb59263f34dcaac7`.
- Test/docs commit containing the deterministic race test: `ce13f4bb96ffeaa7d895a6b4cf0af0c275ae1294`.
- Follow-up regression test commit: `a7826ba49a6aa049358532460a1a0957d4d58ba6`; final test commit: `7e01de98915880d8f7f60370589ad1df9a0199fa`.
- Runtime change: `disconnect()` acquires the existing `_connect_lock` before any worker teardown and holds it through framework poll cancellation, state clearing, and API-client close.
- A deterministic delayed-discovery barrier test in `tests/test_device.py` verifies disconnect waits for connect, cleans up the settings worker created by the delayed connection, and leaves no live status or poll task. A separate test verifies reconnect after a completed disconnect. Compare coverage verifies a saved Processing=BYPASS setting is distinct from the temporary Compare timer.
- Tests workflow #328 (run ID `49415877082`) passed compilation and all **83 tests** on exact source/test commit `7e01de98915880d8f7f60370589ad1df9a0199fa`.

## Next steps

Both implementation items and their automated validation are now complete. Review the complete corrective tracker and prepare the next v0.1.1 release steps. Item 1's physical Display Peak boundary/write check remains outstanding. Item 4's live-server and physical Remote checks remain outstanding. Item 2's live-device lifecycle behavior should also be confirmed during the next deployment. Do not conflate these checks with unit/CI success.

## Branch/release guardrails

- Keep `main` at `4d230b055ac7a7a16f969411efa30e1baa1ad4cd`.
- Keep runtime files byte-identical between `feature-validation` and `tests-and-docs`.
- The published `v0.1.0` tag and Release remain untouched.
- No merge, tag, publication, force-push, or manual ARM64 workflow dispatch is authorized.


## Final branch checkpoint after items 4 and 2 — 14 December 2026

- `feature-validation`: `16a8fb4c362ee973ee3e270efb59263f34dcaac7` — runtime implementation for Compare toggle and disconnect serialization; public README Compare wording updated.
- `tests-and-docs`: code/test commit `7e01de98915880d8f7f60370589ad1df9a0199fa` (the exact 83-test CI head), followed by documentation finalization commit `25625764a340a0f497cc434a609e02c69a1f39f1`; runtime remains byte-identical to `feature-validation`.
- `main`: `4d230b055ac7a7a16f969411efa30e1baa1ad4cd` — unchanged.
- All 18 runtime paths are byte-identical between `feature-validation` and `tests-and-docs`. The main branch's runtime remains at the pre-corrective baseline.
- Tests #323 passed 80 tests for item 4; Tests #324 passed 81 tests after the initial item 2 race test; Tests #326 passed 82 tests including reconnect-after-disconnect coverage; Tests #328 passed 83 tests including saved-bypass/Compare distinction.
- No ARM64 workflow dispatch, merge, tag, Release publication, or external Symphony VP repository change occurred.

---

# Current handoff — post-v0.1.1 documentation and test baseline (14 December 2026)

## Published release

- v0.1.1 is published at https://github.com/joemacjr92/uc-intg-symphonyvp/releases/tag/v0.1.1.
- Release source: `main` commit `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`.
- Release is neither draft nor prerelease.
- Attached assets: `intg-symphonyvp-0.1.1-arm64.tar.gz` and `intg-symphonyvp-0.1.1-arm64.tar.gz.sha256`.
- Release ARM64 Package workflow #6 (run ID `49425687673`) passed on the exact release SHA. Compilation, unit tests, ARM64 executable build, Remote bundle validation, archive layout validation, SHA-256 generation, and artifact upload all succeeded.

## Verified branch state

| Branch | Head | Role |
|---|---|---|
| `main` | `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2` | Published release source; release-only |
| `feature-validation` | `196bfdf667ebfe2c3f01b2d0c586af298ac17ce2` | Runtime implementation only |
| `tests-and-docs` | `b9589097382d06e3ecfe13bad3291f6f4beda349` | Tests, workflows, development docs, byte-identical runtime mirror |

A recursive Git tree comparison confirms all 16 files under `intg_symphonyvp/` have identical blob SHAs on all three branches. Preserve this invariant. Do not infer that branch histories should be merged merely because their runtime trees match.

## Test audit and authoritative test suite

The test suite belongs on `tests-and-docs`; do not copy tests to `feature-validation`.

Two test files differ between `feature-validation` and `tests-and-docs`:

- `tests/test_tune.py`: 13 methods on `feature-validation`, 14 on `tests-and-docs`. The docs branch includes Compare button command-routing coverage and stronger Display Peak lower/upper boundary rejection coverage. Keep the 14-method version.
- `tests/test_device.py`: 10 methods on `feature-validation`, 17 on `tests-and-docs`. The docs branch additionally covers disconnect during delayed initial connection, reconnect after completed disconnect, and Compare start/stop, saved Processing=BYPASS distinction, SSE expiry, stale/unknown state, and API failure. Keep the 17-method version.

The other seven test modules are byte-identical between the branches: `test_api_client.py`, `test_driver_removal.py`, `test_probe.py`, `test_sensor.py`, `test_setup_flow.py`, `test_web_control.py`, and `test_web_control_settings.py`.

The current `tests-and-docs` suite contains 83 test methods. Tests workflow #330 (run ID `49416233814`) passed compilation and the full unit-test step on exact commit `b9589097382d06e3ecfe13bad3291f6f4beda349`. This is the authoritative CI evidence for the current test/docs head. The older tests on `feature-validation` are not authoritative and must not be synchronized there.

## Current implementation and known validation boundaries

- 31 native sensors; schema-driven profile and processor controls.
- Display Peak follows the connected device schema: 20–4000 nits, step 1.
- Compare preserves the fixed-label Button entity and toggles the temporary bypass using fresh `compare_s` telemetry: 30 seconds to start, zero seconds to stop. Missing/stale telemetry fails safely.
- Disconnect teardown is serialized against initial connection discovery using the existing per-device connection lock.
- Live Dashboard remains read-only and shares the device's existing SSE state.

Keep evidence categories separate:
- Automated tests/compilation: passed as above.
- ARM64 release package: built and validated by release workflow #6.
- Physical Remote package lifecycle for v0.1.1: do not infer from the build; record only after explicit user confirmation.
- Live Symphony VP checks for the corrected Display Peak boundaries, Compare toggle, and delayed-connect race: separate validation gates; do not mark passed based on unit tests.
- Simulator validation: no new evidence recorded in this checkpoint.

## Next development priorities

1. Complete documentation and handoff cleanup on `tests-and-docs`; trigger CI on the resulting documentation commit and record the exact tested SHA.
2. Finish branch ancestry review without merging or rewriting history.
3. Start the next feature only after the repository baseline is accepted. Runtime work starts from the current `feature-validation` head; tests/docs changes remain on `tests-and-docs`, with runtime mirrors updated byte-for-byte.
4. Keep `main` release-only. No branch deletion, reset, force-push, merge, tag, or publication without prior discussion and explicit approval.

## Immediate next-chat instructions

Start by verifying the current heads and latest workflow runs again. Read this final handoff section and the latest checkpoint at the end of `TESTING.md`, `DECISIONS.md`, and `POST_RELEASE_FOLLOW_UPS.md`. Do not assume the heads above remain current after documentation commits. Do not begin feature implementation until the documentation/test synchronization task is closed and the next task is explicitly selected.


## Branch ancestry and cleanup audit — 14 December 2026

### `main` versus `feature-validation`

The branches share merge base `16a8fb4c362ee973ee3e270efb59263f34dcaac7`. Their histories are not in a fast-forward relationship:

- `feature-validation` has one unique commit, `196bfdf667ebfe2c3f01b2d0c586af298ac17ce2`, titled “Fix Display Peak tests to match Symphony schema bounds”. It changes only `tests/test_tune.py`; its current blob is identical to the corresponding file on `main`.
- `main` has three commits after the merge base: the driver version bump, package version bump, and Display Peak test correction.
- A full tree comparison finds exactly two current file differences: `driver.json` and `pyproject.toml`. Both declare 0.1.0 on `feature-validation` and 0.1.1 on `main`.
- All 16 runtime files are byte-identical.

**Conclusion:** the runtime source on `feature-validation` matches the v0.1.1 release, but the branch is not ancestry-aligned to the release and its package metadata is still 0.1.0. Do not describe it as a clean branch based on the current release source.

**Recommendation for approval before the next implementation:** merge `main` into `feature-validation` using a normal merge commit, not a reset or rebase. The current tree comparison indicates this would reconcile only the two version metadata files; the test file already matches. This preserves existing history and establishes v0.1.1 as the development parent. Do not perform the merge until explicitly approved.

### `tests-and-docs` relationship

The branch has a separate, intentionally long development history and remains the owner of tests, workflows, and development documentation. Its runtime mirror is byte-identical to the other two branches. Do not merge this branch wholesale into `main` or `feature-validation`.

### Other branch inventory

The repository also contains `archive/feature-validation-pre-main-sync`, `backup/feature-validation-pre-main-sync-2026-12-14`, `dev/framework-bootstrap`, `docs`, `exploration/webview-integration`, and `release/0.1.0`.

- `archive/feature-validation-pre-main-sync` and `exploration/webview-integration` currently point to the same commit `e131c4c4b1cfb40ca1dff628cf3439176c137c63`; they are duplicate-ref cleanup candidates.
- The `backup/` branch preserves the pre-main-sync feature head and should be retained until the new baseline is accepted.
- `dev/framework-bootstrap`, `docs`, and `release/0.1.0` are historical-purpose branches; review their unique commits before considering archival or deletion.

No branch was deleted, renamed, moved, merged, or rewritten during this audit. Branch cleanup requires separate approval.


---

# Authoritative current handoff — v0.1.1 baseline established (15 December 2026)

## Current branch heads

| Branch | Current head | Purpose |
|---|---|---|
| `main` | `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2` | Published v0.1.1 release; release-only |
| `feature-validation` | `ca1c3f330446a0c1696fa8409b825e8dfe0e2d8d` | Runtime implementation; now ancestry-aligned to v0.1.1 |
| `tests-and-docs` | `3b367c0e056295e4b636185ad75e1334c69bac75` | Tests, workflows, development docs, runtime mirror |

## Approved baseline merge completed

PR [#2](https://github.com/joemacjr92/uc-intg-symphonyvp/pull/2) merged `main` into `feature-validation` using a normal merge commit. Merge commit: `ca1c3f330446a0c1696fa8409b825e8dfe0e2d8d`.

- `main` was not changed.
- No force-push, reset, rebase, squash, or history rewrite was used.
- `driver.json` and `pyproject.toml` now both declare version 0.1.1 on `feature-validation`.
- `feature-validation` is now two commits ahead of `main`, zero behind, with no file-content differences from the release tree.
- All 16 runtime files remain byte-identical across `main`, `feature-validation`, and `tests-and-docs`.
- The merge did not change the authoritative test suite on `tests-and-docs`.

The PR comparison displayed `tests/test_tune.py` as a changed path because both branches independently carried the same correction after their common ancestor. Its current blob was identical on `main` and `feature-validation`; the merge result contains no file-content difference from `main`.

## CI status after merge

The feature-validation merge commit has no associated push workflow run. Do not claim a new CI run for `ca1c3f3`. The authoritative full suite remains Tests #343, run `49442702081`, which passed compilation and all 83 tests on exact `tests-and-docs` commit `3b367c0e056295e4b636185ad75e1334c69bac75`. The merge changed only release metadata relative to the release tree; no runtime file changed.

## Next steps

1. The v0.1.1 development baseline is established. Start future runtime work from `feature-validation` at `ca1c3f330446a0c1696fa8409b825e8dfe0e2d8d`, after rechecking the live head.
2. Put regression tests, workflows, and development documentation on `tests-and-docs`; mirror runtime changes there byte-for-byte.
3. Review remaining historical branches before deciding whether any should be archived or deleted. No branch cleanup has been authorized.
4. Select the next implementation task and acceptance criteria before coding.

Preserve `main` as release-only. No branch deletion, rewrite, tag, or publication without explicit approval.


## OSD Remote and telemetry logging cleanup — 15 December 2026

- The Remote handler already logged inbound entity commands, but the execution path did not log a distinct start/result pair. It now logs command start and success/failure, and startup explicitly records that physical HOME is mapped to the MENU toggle. These messages make it possible to distinguish a command that never reaches the integration from a command that reaches the handler but fails downstream.
- Framework DEBUG output from `ucapi.entities` and `ucapi.api` is now raised to INFO after root logging is configured. This suppresses repetitive per-sensor attribute updates and matching Core `entity_change` events while retaining INFO/WARNING/ERROR output. Telemetry publication and sensor updates are unchanged.
- Automated regression coverage was added for the Remote command receipt/result logs and the framework logger levels.
- Physical HOME mapping delivery still requires validation on the Core. If no `OSD Remote command: MENU` entry appears when Home is pressed, the Core is not dispatching the configured mapping to this handler; reconfigure/reload the Remote entity's button mapping and retest.
- CI and physical Remote validation are pending for this change. No change to `main`, no release, and no simulator work.


## Logging filter correction — 15 December 2026

The first telemetry cleanup was too broad: setting the entire `ucapi.entities` and `ucapi.api` loggers to INFO also hid useful DEBUG interaction diagnostics, including Remote commands and number/select controls. That approach has been replaced.

The current implementation leaves framework logger levels untouched and installs a targeted handler filter. It suppresses only DEBUG records matching:
- `ucapi.entities` messages containing `attributes updated`;
- `ucapi.api` Core event messages containing both `"msg": "entity_change"` and `"cat": "ENTITY"`.

Other framework DEBUG messages remain visible when `UC_LOG_LEVEL=DEBUG`, including command dispatch and control interaction diagnostics. INFO and higher telemetry records are not filtered. Sensor telemetry and entity updates are unchanged.


---

# Handoff update — Remote 3 MENU mapping and diagnostic Button removal (15 December 2026)

## Current state

The Remote 3's actual button layout was queried successfully from `http://10.0.0.86/api/cfg/device/button_layout`. Its keypad layout confirms the hamburger Menu button identifier is `MENU`, icon `uc:menu`, display name `Menu`. The pinned UCAPI 0.8.0 `Buttons` enum supports `Buttons.MENU`.

The Symphony OSD Remote default mapping is now:
- Remote 3 `MENU` → Symphony `MENU` toggle.
- `BACK` → `BACK`.
- D-pad directions → matching navigation commands.
- `DPAD_MIDDLE` → `OK`.
- `HOME` remains unmapped.

The user has confirmed physical Remote buttons work. The UC Simulator has since gained Remote entity support and the user has successfully tested the local Symphony instance.

## Cleanup performed

The temporary `.osd_menu` ButtonEntity has been removed. The factory registers only the first-class OSD Remote. Its existing guarded `MENU` command provides the same open/close toggle, so no separate Button entity is needed. The OSD state sensor remains out of scope.

## Branch and validation policy

- Runtime change: `feature-validation`.
- Byte-identical runtime mirror: `tests-and-docs`.
- Unit tests and documentation: `tests-and-docs` only.
- `main`, release tags, releases, and manual ARM64 workflows remain untouched.
- Verify the full authoritative test suite and runtime blob parity after this update.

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

## Handoff — approved two-page OSD Remote UI implemented (15 December 2026)

The user approved moving explicit OPEN/CLOSE controls to a secondary page. The two-page 4×6 layout is implemented.

- `feature-validation` runtime commit: `744bf15f65ae0cb4561b165e3398abc1caa7c89c`.
- `tests-and-docs` runtime mirror commit: `84b81ac6149c4fe1f9403a2a8b381cffbd21d153`.
- Runtime `intg_symphonyvp/remote.py` blob SHA on both branches: `588ab85350e3e347c17249277caf8d61dc794e9d` (byte-identical).
- Added focused layout regression test in `tests/test_remote.py`; test commit: `3f2f2b0ea92361bd769dbd6be67818233cf31bab`.

Page 1 is the BACK/MENU header plus the icon D-pad. Page 2 contains large OPEN/CLOSE text buttons. All nine commands remain represented. No command logic, physical mappings, Activity behavior, API behavior, entity count, or sensor scope changed. `main` was not modified.

Next: verify the authoritative Tests workflow on the updated `tests-and-docs` head, then distinguish CI/simulator command-path evidence from actual Remote 3 visual rendering and page-swipe validation. Do not dispatch the manual ARM64 workflow or promote to `main` without separate approval.


---

## Native Dashboard overlay commands — 16 December 2026

### Implementation

Added direct commands for Symphony VP's native Dashboard overlay, distinct from the integration's browser-based Dashboard Web View.

- DASHBOARD_OPEN calls POST /api/menu/open with JSON body {"page":"dashboard"}.
- DASHBOARD_CLOSE calls POST /api/menu/close without a request body.
- Both operations use the shared device/API layer and existing menu serialization lock.
- API failures follow the existing explicit-action error handling. Ambiguous HTTP 503 outcomes are not retried.
- Both commands are in the first-class OSD Remote's simple-command inventory and are accepted by direct command dispatch and Activity SEND_CMD / sequence dispatch.
- The original nine OSD commands, physical button mappings, and two-page 4×6 UI layout are unchanged.
- The two Dashboard commands are intentionally not displayed as UI items. They remain available to Activities/simple-command callers.
- No additional Remote entity, OSD state sensor, or Web View changes were made.

### Exact branch heads and commits

| Branch | HEAD | Status |
|---|---|---|
| main | ca7649dde979bbf155d84f3103afe02e88f8d3a4 | Unchanged; no release activity |
| feature-validation | dd6be423e18b1cdc9933602b06fb66a8f149d8d1 | Runtime implementation |
| tests-and-docs | 9e8d5007a30f48ae9ae86745c934c15976f09e9c | Tests and byte-identical runtime mirror |

Runtime implementation commits on feature-validation:
- 9fa345d16936b35e282686f49ea533729e39ac58 — shared device Dashboard API actions.
- dd6be423e18b1cdc9933602b06fb66a8f149d8d1 — Remote simple-command inventory and dispatch.

Changed runtime blob SHAs, identical on feature-validation and tests-and-docs:
- intg_symphonyvp/device.py: e7c854502aea616622f34c62a6b7f3c77c35a2b5
- intg_symphonyvp/remote.py: 8f0b0889e5f968653b7732ea0a66c736d3addf9a

A recursive tree comparison confirms all 17 runtime files are byte-identical between feature-validation and tests-and-docs. The other 15 unchanged runtime files also match main; only device.py and remote.py differ from main, which remains untouched.

### Tests and authoritative CI

Tests were added only on tests-and-docs:
- tests/test_device.py: verifies actual HTTP method, endpoint, exact open JSON body, empty close body, successful responses, and API failure handling without retries.
- tests/test_remote.py: verifies both device API calls and direct/Activity command dispatch; confirms the two commands do not alter the visible UI command bindings.

Authoritative Tests workflow:
- Tests #474 — https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49859052970
- Exact tested commit: 9e8d5007a30f48ae9ae86745c934c15976f09e9c
- Result: PASSED.
- Compilation: passed.
- Unit tests: 111 passed.

An initial run exposed a missing helper binding in the test-only fake device. That fixture was corrected on tests-and-docs; workflow #474 is the successful authoritative result on the corrected commit.

### Validation boundaries and guardrails

- Automated compilation and unit tests: passed as above.
- UC Simulator validation of the new Dashboard commands: pending.
- Physical Remote validation: pending.
- Live Symphony VP v0.9.4 Dashboard open/close validation: pending.
- ARM64 package build: not run.
- main, tags, releases, and the release/v0.2.0-runtime-promotion branch were not modified.
- No merge, rebase, reset, force-push, or manual ARM64 workflow dispatch occurred.

Next: validate the two new commands in the UC Simulator, then verify the Dashboard overlay against a live Symphony VP v0.9.4 instance. Keep those results separate from the passing unit-test evidence.


---

## Release workflow redesign handoff — 16 December 2026

The user approved separating development test builds from official production releases. The complete architecture, audited workflow inventory, requirements, failure behavior, and implementation sequence are in [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md).

**Next task:** perform the read-only implementation design, then implement the manual test-build path first. Manual builds default to `feature-validation`, reject `main`, and produce only a GitHub Actions artifact. They never create a Release, attach release assets, or publish a Docker image. The official release path is triggered only by `release.published`, builds from the exact tag on `main`, runs the authoritative tests, builds once, and automatically attaches the same-run archive/checksum to the Release.

Important correction from the workflow audit: the current Symphony VP release workflow does not publish a Docker image. Do not add Docker publishing until the intended image/registry contract is established. No workflows were changed or deleted in this documentation stage. Preserve v0.3.0 and all existing branch/release guardrails.


---

# Current handoff — release workflow implementation (16 December 2026)

The user approved the release-first workflow implementation. The official release path is the primary objective; the manual development build is secondary.

## Branch heads

- `main`: `3d5e305064c51bb85b8eee1045733daa54b3e393`
- `feature-validation`: `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad` (unchanged)
- `tests-and-docs`: `b433ce7dcf20fadbec1667e5b7c002ac827a3eb5`

## Current workflow layout

- Shared package implementation: `tests-and-docs/.github/workflows/package-arm64.yml`.
- Official release workflow: `main/.github/workflows/release-arm64.yml`, only `release.published`.
- Manual development dispatcher: `main/.github/workflows/test-build-arm64.yml`, defaults to `feature-validation`.

The manual dispatcher is on the default branch due to GitHub's `workflow_dispatch` requirement. It is only an entry point: package logic runs in the shared workflow against the selected non-main source. The shared workflow rejects commits already contained in `main`.

The official release flow verifies the exact published tag is contained in `main`, calls the shared package workflow once, and attaches the same-run archive/checksum. The publisher alone has `contents: write`; it does not rebuild or clobber assets. Identical existing assets are preserved, conflicting assets fail, and uploaded assets are downloaded and verified. The build manifest remains in the Actions artifact.

## Boundaries

- No Docker publishing.
- v0.3.0 and its assets remain untouched.
- No tags, releases, production dispatches, or manual ARM64 builds have been run.
- The old `feature-validation/.github/workflows/test-build-arm64.yml` and `tests-and-docs/.github/workflows/build-test-bundle.yml` remain pending replacement validation and explicit cleanup approval.
- Keep `tests-and-docs/.github/workflows/tests.yml`.

## Next actions

1. Validate workflow YAML and Actions semantics.
2. Run Tests CI on the current `tests-and-docs` head.
3. With separate approval, dispatch the manual development build using its default `feature-validation` source; inspect the artifact, build manifest, archive, and checksum.
4. Fix and rerun as needed.
5. Validate release behavior without publishing a production release. Any actual release/tag/publish test requires separate approval; do not use v0.3.0.
6. Request separate approval before removing legacy packaging workflows.


## Validation update — 16 December 2026

Tests-only CI [#49886098224](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49886098224) passed on exact `tests-and-docs` SHA `0042bb1a1417f09384c9780791153790941fab17`. GitHub recognizes the replacement release and manual dispatcher workflows as active. This does not yet validate execution of the reusable package workflow, ARM64 build, or release publisher. No manual or production workflow was dispatched. The next requested approval is for the manual development build only.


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

## Current handoff — release workflow validation and cleanup

**Recorded:** 16 December 2026

The release workflow redesign is implemented. The redesigned manual ARM64 development workflow has now completed its first successful end-to-end run. Continue from this checkpoint; do not restart the architecture redesign.

### Current architecture

- `main/.github/workflows/release-arm64.yml`: official publisher, triggered only by `release.published`.
- `main/.github/workflows/test-build-arm64.yml`: manual development dispatcher; GitHub Actions **Use workflow from** must be `main`; input `source_ref` defaults to `feature-validation`.
- `tests-and-docs/.github/workflows/package-arm64.yml`: shared reusable package/test workflow.
- `tests-and-docs/.github/workflows/tests.yml`: authoritative test-only CI; keep it.
- Legacy workflows remain: `feature-validation/.github/workflows/test-build-arm64.yml` and `tests-and-docs/.github/workflows/build-test-bundle.yml`. Both are manual-only redundant candidates; retain until replacement validation is sufficient and cleanup is separately approved.

See [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md) for the complete inventory, evidence, trigger analysis, and rationale.

### Successful manual build

Run [#49890471466](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49890471466) succeeded using dispatcher branch `main` and runtime source `feature-validation` (`4c1040bcf1d3ba6cad4ec38262dabcc3824963ad`). Reusable package workflow and authoritative tests were both checked out at `c00c3aa610b684216ea1ba9ebe6b62117c34dd94`. Compilation and all **111 tests** passed; the ARM64 executable, archive extraction, checksum, and manifest checks passed. Artifact: `symphonyvp-dev-49890471466-1-feature-validation-4c1040bc`. Archive SHA-256: `7e3074e5f38519d9e04190d20ea84f1f8bf5025f625807f81118bb784e9461bc`.

### Remaining work

1. During the next meaningful development ARM64 build, validate summary-formatting fix `79c2f3fc874f2ae6efb8d41fc60c773e6d17d175`. Do not run a build solely for this cosmetic correction.
2. Plan official release-publisher end-to-end validation without touching v0.3.0. Any test tag/release or publish action requires explicit approval.
3. Request separate approval before removing either legacy workflow.

### Guardrails

Remote is authoritative. No force pushes, resets, rebases, history rewriting, merges, tags, releases, official release dispatches, manual ARM64 dispatches, Docker publishing, or workflow cleanup without explicit approval. Do not modify v0.3.0 or its assets. No unrelated runtime changes. Preserve the branch policy: `main` production runtime, `feature-validation` active runtime development, `tests-and-docs` authoritative tests/CI/docs and byte-identical runtime mirror.


**Additional follow-up:** Before the first approved official release-publisher run, correct the six shell-interpreted backtick summary `echo` statements still present in `main/.github/workflows/release-arm64.yml` (three in validation summary, three in publisher summary). This is separate from the package workflow fix at `79c2f3f`; do not dispatch a release workflow solely to validate cosmetic summary formatting.


## Handoff update — release workflow summary fix — 16 December 2026

The six shell-interpreted backtick substitutions in `main/.github/workflows/release-arm64.yml` are fixed in commit [`b967f4633dff6ad55da13f219432814045204dc7`](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/b967f4633dff6ad55da13f219432814045204dc7). The exact remote diff was verified; only the six summary echo lines changed. No release workflow was dispatched and v0.3.0 remains untouched.

**Next:** review the publisher's failure/retry semantics and plan a safe, separately approved end-to-end publisher validation that does not modify v0.3.0. Do not dispatch a release solely to validate summary formatting. Keep both legacy package workflows until replacement validation is sufficient and cleanup is separately approved; preserve `tests.yml`. Existing branch and release guardrails remain in force.


## Release workflow retry hardening — 16 December 2026

Completed the publisher retry-hardening changes:
- The official release workflow now has a dedicated failure-summary job covering validation, package/tests, and publication outcomes, including skipped downstream jobs.
- The official release workflow and manual development dispatcher both pin the reusable package workflow and authoritative test suite to immutable commit `8432697e161be1c1eb64b5474695ebf492ac8295`.
- The package manifest records the pinned package workflow ref, pinned test-suite ref, and resolved test-suite SHA.
- Recovery procedure is documented in `docs/RELEASE_WORKFLOW_REDESIGN.md` and `docs/TESTING.md`.

Next: inspect the exact remote workflow diffs and run the test-only CI if appropriate. Do not dispatch a release, create a tag, modify `v0.3.0`, or remove legacy package workflows without separate explicit approval. Before changing the shared package workflow in future, commit it to `tests-and-docs` first and update both `main` callers to the new immutable SHA.

## v0.3.1 official publisher test — prepared, not yet published

The main branch version metadata has been bumped and verified:
- `driver.json` and `pyproject.toml` both report `0.3.1`.
- Exact intended tag target: `1e78b563f863ff776b3f23416117965edb4814c9`.
- `v0.3.1` tag and GitHub Release were absent at the time of verification.
- Publish as a GitHub **pre-release** to exercise the `release.published` trigger.

Expected assets are `intg-symphonyvp-0.3.1-arm64.tar.gz` and its `.sha256` sidecar. After publishing, monitor the workflow and inspect the build manifest and final release asset verification. The available GitHub connector supports repository reads and file/branch updates but does not expose tag or release creation; the tag/pre-release must be created in GitHub's release UI. Do not alter v0.3.0.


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


## Current feature handoff — Dashboard Toggle (16 December 2026)

The next runtime feature is DASHBOARD_TOGGLE on the existing Symphony VP OSD Remote. v0.3.1 remains published, working, and frozen; do not change its tag, release classification, assets, or notes.

### Verified API contract and behavior

Inspected the Symphony VP v0.9.4 API documentation, src/vpapi/vpapi.py, src/vpapi/vposd.py, and upstream tests/test_menu.py.

- GET /api/menu reports open, owner, and page. Dashboard is uniquely identified by open: true and page: "dashboard". Regular controller pages report their page name; the box's own first page can report page: null.
- If Dashboard is currently displayed, toggle calls the existing close endpoint.
- If closed or any other OSD page is displayed, toggle opens Dashboard with POST /api/menu/open and {"page":"dashboard"}.
- Opening Dashboard while another OSD page is open replaces that page. The previous page is not restored after closing Dashboard; vposd.Menu.open_dashboard() sets the page to Dashboard and clears its navigation stack.
- Validate open as a real boolean and require page to be present and either null or a non-empty string. A closed menu must report page: null. Unknown/malformed state and state-read failure must not trigger an action.
- Use the existing _menu_lock across read and action so Dashboard and regular MENU toggles cannot race. Do not retry ambiguous HTTP 503/timeouts.

### Implementation

- intg_symphonyvp/device.py: add toggle_dashboard() using the guarded state read and the existing explicit Dashboard action helper.
- intg_symphonyvp/remote.py: add DASHBOARD_TOGGLE to the existing Remote simple commands and dispatch. Add a DASHBOARD visible control at the top of the existing Menu Controls page; retain OPEN and CLOSE beneath it.
- No new Remote entity, no OSD state sensor, no changes to the primary Navigation page or physical button mapping.
- Keep DASHBOARD_OPEN and DASHBOARD_CLOSE behavior unchanged.

### Tests and validation

Authoritative tests are being extended on tests-and-docs for Dashboard closed/open, other OSD page replacement, box page with null page, malformed/missing state, failed state reads, ambiguous action failures without retry, serialized rapid toggles, UI layout and command dispatch. Existing explicit Dashboard commands and regular MENU behavior must remain regression-tested.

CI status is pending until the Tests workflow runs on the updated tests-and-docs head. Simulator and physical Remote validation are separate from unit/CI evidence. At completion, record exact CI run/commit and byte-identity of runtime files. No ARM64 build is needed merely to test this feature.

### Guardrails

- feature-validation: active runtime development.
- tests-and-docs: authoritative tests/CI/docs and byte-identical runtime mirror.
- main: untouched.
- No merge, tag, release, manual ARM64 dispatch, or v0.3.1 asset modification without separate explicit approval.

### Dashboard Toggle implementation validation — 16 December 2026

The Dashboard Toggle runtime and authoritative test suite are committed. Tests workflow [#49929294547](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49929294547) completed successfully on exact tests-and-docs commit fbe33772ea320b9d4b5c60d04e2badb7486d2e6d: source compilation passed and all 120 unit tests passed.

The 17 runtime files under intg_symphonyvp/ were compared by Git blob SHA between feature-validation and tests-and-docs; all 17 are byte-identical. Simulator and physical Remote/live Symphony VP validation remain separate and are awaiting user testing. No ARM64 build was dispatched. main and the published v0.3.1 release/tag/assets were not changed.


## Development build test-suite tracking correction — 16 December 2026

The manual ARM64 Development Build dispatcher on `main` now passes `tests_ref: tests-and-docs` instead of a fixed test-suite commit. Future additions to the authoritative test suite are therefore included automatically in the next development build; they no longer require manually advancing a pinned SHA. The reusable package workflow checks out the selected ref, resolves the actual commit with `git rev-parse HEAD`, writes that SHA to the job summary, and records both `test_suite_ref` and `test_suite_sha` in `build-manifest.json`. This preserves per-build traceability and reproducibility.

The dispatcher change is commit `f9cafae2ddba17de73cda3c9d0f5c7395ee48144` on `main`. It changes no runtime files, release workflow, tags, or published assets. No build was dispatched for this workflow-only change; validate it during the next approved/manual development build. The prior successful development build #5 (run ID `49931608488`) used the previous fixed test-suite SHA `7ef4e05edff05298c622235f571447e57c79c8c7` and remains valid evidence for that exact run only.

