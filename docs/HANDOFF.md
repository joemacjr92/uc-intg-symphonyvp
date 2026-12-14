# Development Handoff — 14 December 2026

Repository: [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

This is the starting point for the next development conversation. Read this file together with [DECISIONS.md](DECISIONS.md) and [TESTING.md](TESTING.md), then verify live GitHub branch heads and workflow runs before making changes.

## Verified branch checkpoint

| Branch | Head | Purpose |
|---|---|---|
| `main` | `bca18c93835ae10347004800aa4bdb09a85c8777` | Release target; unchanged |
| `feature-validation` | `2be696c7c80703fc81baaaf2d9b3bcedd84cab75` | Runtime through Priority 2.1 |
| `tests-and-docs` | `6e62202a6b300a07bb6bc93c43f4e44baf5c1306` | Tests, CI/build workflows, engineering docs, mirrored runtime |

The runtime file `intg_symphonyvp/device.py` is byte-identical on `feature-validation` and `tests-and-docs` (Git blob `c49d881fe9a005e18bbd8a430df1c53b45949ae4`). Recheck branch heads and blob SHAs at the start of the next session; never assume this checkpoint remains current.

The feature branch is eight commits ahead of main and not behind it. The runtime delta versus main is confined to `intg_symphonyvp/config.py`, `device.py`, and `tune.py`. Do not merge to main or create a release without explicit approval.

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

## Automated validation

Latest fully completed workflows before the documentation refresh were [Tests #104](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49315333649) and [ARM64 Test Bundle #68](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49315333650), both successful against `a07a159583158b5983b982ee3be3bccda7306726`. Follow-up docs-only CI exposed one unresolved test failure: [Tests #107](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49315849934) failed in `test_goes_offline_and_recovers`; after mock-server restart it expected a second SSE stream but observed only one. The other 32 tests passed. Tests #106 passed; #108/#109 and ARM64 runs #69–#73 were running or queued at the latest check. The docs-only commits did not change runtime or test code. Do not claim the latest branch is green until the new runs complete and the failure is understood. Priority 2.1-specific run #94 passed all 33 tests and ARM64 run #58 passed against `1b275bf46c0b34c7cca698269e92933020e7193a`. See `TESTING.md` for details.

## Validation still outstanding

Automated success is not physical validation. Keep these categories separate:

- Unfolded Circle simulator validation of offline recovery, repeated writes, connection races, and external profile synchronization: **outstanding**.
- Physical Remote validation of those scenarios: **outstanding**.
- Live Symphony VP verification of the new hardening and external settings synchronization: **outstanding**.
- An earlier physical Remote smoke test covered several sensors and Web View launch only; it does not validate these new failure/concurrency paths.

The physical Remote checklist is in `TESTING.md`.

## Next planned work

**Priority 2.2 — dashboard heartbeat and update-rate control.**

Planned scope:
- Send a lightweight dashboard SSE heartbeat every couple of seconds even when processor state is unchanged.
- Ensure the dashboard stale-data timer distinguishes an idle but live stream from a disconnected/stalled stream.
- Coalesce/rate-limit noisy native sensor updates to approximately one update per second while preserving full-rate in-memory/dashboard state.
- Do not throttle the shared state or dashboard stream to meet the native entity update limit.
- Add tests for idle heartbeat, stale/disconnected detection, and sensor update coalescing/rate limits.

Do not begin P2.2 until the user explicitly authorizes it. Physical validation of P1/P2.1 remains an outstanding release gate and may be chosen before P2.2.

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
