# Development Handoff — 14 December 2026

Repository: [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

This is the current handoff for continuing development in a new ChatGPT conversation. Read this file together with [DECISIONS.md](DECISIONS.md) and [TESTING.md](TESTING.md), then inspect live GitHub state before making changes.

## Live branch checkpoint

Verified immediately before this handoff was written:

| Branch | Head | Purpose |
|---|---|---|
| `main` | `bca18c93835ae10347004800aa4bdb09a85c8777` | Release target; unchanged |
| `feature-validation` | `b101fe2ae4e190e2a609afc883debee7540f06f4` | Active runtime implementation |
| `tests-and-docs` | `dc5ce52eecd29169247b8343c5840530d0861b26` | Tests, CI/build workflows, engineering docs, mirrored runtime |

The runtime `intg_symphonyvp/device.py` is byte-identical between `feature-validation` and `tests-and-docs` at this checkpoint. Do not assume the SHAs remain current; re-fetch them at the beginning of the next session.

Documentation was then refreshed on `tests-and-docs` (docs-only commits): `9e3b198` (decisions), `396c992` (testing plan), `d2595ad` (README), `0fc9594` (this handoff), `6d3f62a` (remove duplicate log), and `4788bbf` (README checkpoint correction). These commits do not change the tested runtime. The latest branch head should always be re-read at the start of the next session.

## Work completed

Priority 1 hardening is implemented and automated-tested:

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

Runtime commits are on `feature-validation`; the latest is `b101fe2ae4e190e2a609afc883debee7540f06f4`. The `tests-and-docs` branch contains matching runtime source plus the tests and docs. No merge to `main`, tag, release, force-update, or external Symphony VP repository change has occurred.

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
- External profile/settings changes made directly on Symphony VP are not yet synchronized back to the Remote.

## Next planned engineering work

The next priority in `TESTING.md` is **Priority 2.1 — external settings synchronization**:

- Keep `GET /api/live` SSE as the high-rate telemetry source.
- Add a separate, low-rate `/api/settings` refresh (approximately every five seconds) so profile/settings changes made outside the integration appear on the Remote.
- Ensure no overlapping refresh requests.
- Handle transient errors without discarding last-known-good settings.
- Cancel and clean up the refresh task on disconnect/shutdown.
- Add tests for external profile changes, refresh failures, recovery, and task cleanup.
- Update the decision record narrowly: this is not replacing SSE or introducing a second long-lived connection.

**Important:** This is the next planned priority, not work already authorized or started. Wait for the user's direction before implementing it. Physical Remote validation can also be chosen as the next task.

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

