# Next Session Handoff — Hardening and First Release

**Project:** Symphony VP Unfolded Circle integration  
**Repository:** https://github.com/joemacjr92/uc-intg-symphonyvp  
**Release target:** `0.1.0`  
**Checkpoint:** 14 December 2026

## Start here

Read these files on `tests-and-docs` first:

- `README.md`
- `docs/DECISIONS.md`
- `docs/TESTING.md`
- `docs/WEB_CONTROL.md`

Then inspect the actual current branch heads and source. Do not assume this handoff is more current than Git.

## Current branch layout

- `main` is the release target and currently points to `bca18c93835ae10347004800aa4bdb09a85c8777`.
- `feature-validation` is currently an exact match to `main`.
- `tests-and-docs` contains tests, workflows, docs, and the standalone Web Control prototype.
- `archive/feature-validation-pre-main-sync` preserves the old validation branch head at `e131c4c`.

Do not merge or force-update branches without an explicit plan. Keep tests and development docs on `tests-and-docs`. Do not change the external Symphony VP repository or open upstream PRs.

## Implemented runtime scope

- 31 native telemetry sensors.
- Active Profile selector.
- Curated profile tune selects/numbers based on Symphony schema.
- Curated processor choice controls based on processor schema.
- Compare action for the documented 30-second bypass.
- Configurable Symphony API port, default 80.
- One shared API client/session per device and upstream `/api/live` SSE telemetry.
- Embedded read-only dashboard served from `intg_symphonyvp/web_control/static/`.
- Native Web View entity, device-specific dashboard URLs, local dashboard SSE bridge.
- Dashboard server default port 9990, configurable bind and published URL.

The root `web-control/` directory is an earlier standalone prototype, not the runtime implementation.

## Validation evidence

- Initial Remote smoke test: user reported several sensors and the Web View working.
- GitHub Actions Tests run #38 passed on `dev/framework-bootstrap`, commit `e0cf48dc0416d11d4e454b73b21966d9a77fa312`, including Priority 1 sensor tests.
- That CI result is not a CI result for current `main` SHA `bca18c9`.
- Seven test modules exist. The sensor test on `tests-and-docs` must match the expanded 31-sensor/Priority 1 test version before treating the branch test suite as current.
- No claim is made that all profile/processor writes, Compare behavior, network variants, or packaging have been exhaustively tested.

## Mission for this session

Perform a focused release-hardening pass, not a feature-development sprint.

1. Confirm branch heads and inspect the exact diff for the candidate.
2. Review API client, device lifecycle, setup probe/flow, profile and processor writes, Compare, sensor extraction, Web View server lifecycle, and packaging.
3. Look for crashes from malformed/partial API data, task leaks, reconnect races, stale state, missing timeouts, session cleanup issues, and multi-device isolation problems.
4. Update/add focused tests for actual defects found.
5. Run clean Python 3.11 dependency installation, compileall, and the full unittest suite.
6. Build the ARM64 Unfolded Circle bundle and inspect the archive layout and packaged dashboard assets.
7. Perform final Remote installation/smoke checks and record exact results.
8. Only when the release gate in `docs/TESTING.md` is met, prepare/tag/publish `v0.1.0`.

Do not undertake broad refactoring or add new features unless a release-blocking defect requires it. Preserve the current working behavior and make small, reviewable changes.

## Required reporting discipline

For every check, report one of: **Not tested**, **Pass**, **Fail**, or **Blocked**. Distinguish unit-tested, simulator-tested, and physical-Remote smoke-tested behavior. Tie CI evidence to its exact commit SHA. Do not call the release complete until the ARM64 archive has been built and installed successfully.
