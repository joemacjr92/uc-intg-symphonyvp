# Development Handoff — 14 December 2026

Repository: [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

This is the current handoff for continuing development in a new ChatGPT conversation. Read this file together with [DECISIONS.md](DECISIONS.md) and [TESTING.md](TESTING.md), then inspect live GitHub state before making changes.

## Live branch checkpoint

Verified immediately before this handoff was written:

| Branch | Head | Purpose |
|---|---|---|
| `main` | `bca18c93835ae10347004800aa4bdb09a85c8777` | Release target; unchanged |
| `feature-validation` | `2be696c7c80703fc81baaaf2d9b3bcedd84cab75` | Runtime through Priority 2.1 |
| `tests-and-docs` | `1b275bf46c0b34c7cca698269e92933020e7193a` | Tests, CI/build workflows, engineering docs, mirrored runtime |

The runtime `intg_symphonyvp/device.py` is byte-identical between `feature-validation` and `tests-and-docs` at this checkpoint (blob `c49d881fe9a005e18bbd8a430df1c53b45949ae4`). Do not assume the SHAs remain current; re-fetch them at the beginning of the next session.

Documentation was then refreshed on `tests-and-docs` (docs-only commits): `9e3b198` (decisions), `396c992` (testing plan), `d2595ad` (README), `0fc9594` (this handoff), `6d3f62a` (remove duplicate log), and `4788bbf` (README checkpoint correction). These commits do not change the tested runtime. The latest branch head should always be re-read at the start of the next session.

## Work completed

Priority 1 hardening is implemented and automated-tested. Priority 2.1 external settings synchronization is implemented with regression tests; the latest Actions runs are still in progress at this checkpoint:

1. **Priority 1.1 — offline startup and schema recovery**
   - Persisted per-device schema cache allows schema-derived entities to register while Symphony VP is offline.
   - Device starts its recovery worker and retries initial discovery with bounded backoff.
   - Successful later discovery updates state/availability without another subscribe/connect request.
2. **Priority 1.2 — concurrent write safety**
   - Per-device write lock serializes absolute profile writes, active-profile selection, and numeric read/modify/write adjustments.
   - Increment/decrement reads the latest value only after acquiring the lock and holds it through calculation, schema step rounding, validation, and API write.
   - Five concurrent +0.25 brightness adjustments from 0.5 are tested to finish at 1.75; failure/retry verifies lock release.
3. **Priority 1.3 — connection idempotence**
   - Pinned framework `ucapi-framework==1.10.0` has a race: `PollingDevice.connect()` checks `_poll_task` before awaiting discovery, then creates the worker after the await.
   - Per-device `_connect_lock` spans `super().connect()`, preventing concurrent first-time calls from starting duplicate discovery/SSE workers.
   - Tests cover concurrent connect, failure/retry, and cancellation/retry.

Runtime commits for Priority 2.1 are on `feature-validation`: `cc7498d` adds the settings refresh worker and `2be696c` serializes refresh with processor writes. The matching runtime blob is mirrored on `tests-and-docs`; regression tests are in `64ec738`. The `tests-and-docs` branch contains the matching runtime source plus tests and docs. No merge to `main`, tag, release, force-update, or external Symphony VP repository change has occurred.

## Automated validation

Both workflows passed on exact source commit `01c4e6417ba5445a029ace9ac8c0b3d8e3fc56f3`:

- [Tests run #75](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49312196573) — compilation and all **32 unit tests** passed.
- [ARM64 Test Bundle run #39](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49312196300) — ARM64 PyInstaller build, Remote bundle preparation, archive creation, and artifact upload passed.

The later `tests-and-docs` commits `315cd75` and `dc5ce52` only updated documentation to record these results. The workflows above tested `01c4e64`, not the later docs-only branch head.

## Validation still outstanding

Do not overstate the test status:

- Unfolded Circle simulator validation of offline recovery, repeated writes, and connection races: **Not tested**.
- Physical Remote validation of those same scenarios: **Not tested**.
- Live Symphony VP verification of those new hardening paths: **Not tested**.
- The earlier Remote smoke test covered several sensors and Web View launch only.
- Priority 2.1 automated tests and ARM64 build are pending final CI results. Simulator/physical Remote validation of Priority 1 and Priority 2.1 remains outstanding.


## Current engineering checkpoint — Priority 2.1

Priority 2.1 implementation is on feature-validation and mirrored to tests-and-docs.

- GET /api/live remains the high-rate telemetry source.
- A separate worker refreshes GET /api/settings every five seconds while live, using the existing shared API client/session.
- The worker awaits each refresh before starting the next; refresh and control writes share _write_lock.
- Response shape is validated before replacing cached settings. Transient HTTP, transport, or validation errors are logged; the last-known-good settings remain active and the next interval retries.
- Updates are published only when settings change.
- The worker is cancelled and awaited on SSE loss and explicit disconnect before the API client is closed.
- Tests cover external profile switching, transient HTTP failure and recovery, no overlapping requests, worker cleanup on disconnect, and worker stop/restart across SSE loss/recovery.
- Runtime commits: cc7498d (worker) and 2be696c (serialize refresh with processor writes).
- Test commits: f604c1a and 64ec738.
- Matching runtime blob on both branches: c49d881fe9a005e18bbd8a430df1c53b45949ae4.
- CI is complete: Tests #94 (ID 49314760650) passed with all 33 tests, and ARM64 Test Bundle #58 (ID 49314760668) passed. Both workflows ran against `1b275bf46c0b34c7cca698269e92933020e7193a`.

Priority 2.1 is implemented and automated CI validation passed: 33 unit tests and the ARM64 Remote bundle build. The next planned engineering item is Priority 2.2 (dashboard heartbeat and update-rate control), but do not begin it until the user explicitly directs it. Simulator and physical Remote validation remain separate release gates.

## Operating rules

- Read `docs/DECISIONS.md` and `docs/TESTING.md` before changing code.
- Inspect live branch heads, recent commits, and relevant Actions runs before proceeding.
- Runtime changes go only on `feature-validation`.
- Tests, workflows, and development docs go on `tests-and-docs`.
- Mirror the runtime files changed on `feature-validation` to `tests-and-docs` so CI tests the exact same runtime implementation.
- Keep tests and development docs off `main`. Do not merge, tag, publish, force-push, or change branch policy without explicit approval.
- Do not modify the external Symphony VP firmware/API repository or open upstream PRs.
- Do not make speculative changes to the framework/API. Inspect the pinned framework source and documented Symphony API behavior when relevant.
- Make implementation progress, not gratuitous Git housekeeping. Preserve the user's branch boundaries.
- Report implementation, unit/CI testing, simulator testing, physical Remote smoke testing, and live-device verification as distinct evidence categories.

## Useful repository checks

```bash
python -m pip install -r requirements.txt
python -m compileall -q intg_symphonyvp tests
python -m unittest discover -s tests -v
```



## Priority 2.1 validation evidence

- [Tests run #94](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49314760650) — passed; all 33 unit tests passed on exact commit `1b275bf46c0b34c7cca698269e92933020e7193a`.
- [ARM64 Test Bundle run #58](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49314760668) — passed on the same exact commit; PyInstaller executable build, Remote bundle preparation, archive creation, and artifact upload all succeeded.
- The 33-test suite includes the new external settings refresh lifecycle regression coverage. This is automated evidence only; no new simulator, physical Remote, or live Symphony VP validation is claimed.
