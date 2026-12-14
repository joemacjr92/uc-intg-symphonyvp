# Hardening, Validation, and First Release Plan

**Checkpoint:** 14 December 2026  
**Target:** First public release, `0.1.0`

This plan separates work already implemented or tested from the remaining release checks. A passing unit suite does not prove that every Remote control or live API write works.

## Current baseline

The runtime release candidate is on `main` at `bca18c93835ae10347004800aa4bdb09a85c8777`. `feature-validation` is synchronized to the same commit.

Implemented runtime areas:

- 31 curated native sensors.
- Active Profile selector and Compare (30-second bypass) button.
- Curated profile selects/numbers derived from the Symphony schema.
- Curated processor choice controls derived from the processor schema.
- Shared API client and `/api/live` SSE telemetry/reconnect path.
- Configurable Symphony API port, default 80.
- Embedded read-only Live Dashboard and Remote Web View entity.
- Optional dashboard server with configurable bind, port, and published URL.

## Existing automated coverage

Seven test modules are present:

| Test module | Main coverage |
|---|---|
| `test_api_client.py` | Base URL/port validation and API path validation |
| `test_device.py` | SSE connection, offline transition, and recovery |
| `test_probe.py` | Documented `/api/info` setup probe and invalid responses |
| `test_sensor.py` | 31-sensor inventory, unknown/unavailable state, Priority 1 telemetry values, optional metadata |
| `test_setup_flow.py` | Default/custom port, persistence, and invalid-port rejection |
| `test_tune.py` | Profile selection, schema choices/stops, numeric steps/range, and `when` dependencies |
| `test_web_control.py` | Dashboard/assets routing, device-specific URL, initial SSE state, URL override |

The test inventory on `tests-and-docs` is being aligned with the latest Priority 1 sensor tests. The branch's test workflow should run on pushes to `tests-and-docs` after this refresh.

## Recorded CI result

GitHub Actions Tests run **#38** (ID `49222666334`) passed on 14 December 2026 for `dev/framework-bootstrap` commit `e0cf48dc0416d11d4e454b73b21966d9a77fa312`. That run included the expanded Priority 1 sensor test coverage.

Important qualifications:

- The run is not attached to the current `main` commit `bca18c9`.
- The documentation branch must run its own workflow after its test/workflow refresh.
- Re-run compilation and the complete test suite against the exact candidate source before release.
- Build and inspect the ARM64 install archive; a unit-test pass does not validate the packaged executable.

## Tomorrow's hardening sequence

### 1. Establish exact candidate state

- [ ] Confirm `main` and `feature-validation` still point to the intended candidate.
- [ ] Confirm `tests-and-docs` contains the current test suite and documentation.
- [ ] Inspect the complete diff since the last successful CI run.
- [ ] Confirm `driver.json`, `pyproject.toml`, and runtime dependencies agree on version `0.1.0`.
- [ ] Confirm no development-only prototype files are accidentally included in the runtime package.

### 2. Static and automated checks

- [ ] Install from `requirements.txt` in a clean Python 3.11 environment.
- [ ] Run `python -m compileall -q intg_symphonyvp tests`.
- [ ] Run `python -m unittest discover -s tests -v`.
- [ ] Review warnings, unhandled task exceptions, resource/session cleanup, and test flakiness.
- [ ] Add focused regression tests for any defect found; avoid broad refactoring during the release hardening pass.

### 3. API and lifecycle hardening

- [ ] Review timeout behavior and exception handling for setup probe, initial status/schema/settings fetches, profile writes, processor writes, and Compare.
- [ ] Verify the shared `aiohttp` session is closed on disconnect and shutdown.
- [ ] Verify SSE disconnect, clean stream termination, reconnect, stale status clearing, and settings refresh behavior.
- [ ] Confirm only one long-lived Symphony `/api/live` stream exists per configured device.
- [ ] Verify multiple configured devices remain isolated by identifier and state.
- [ ] Confirm malformed or partial API responses do not crash startup or entity updates.

### 4. Native Remote behavior

- [ ] Confirm all 31 sensors register with unique IDs and sensible units/values.
- [ ] Confirm optional metadata remains unknown when not reported.
- [ ] Verify Profile selector options/current profile and duplicate-name handling.
- [ ] Verify each exposed profile control writes a schema-valid value and reflects returned state.
- [ ] Verify Display Peak uses discrete schema stops.
- [ ] Verify `when` dependencies make controls unavailable when inapplicable.
- [ ] Verify processor select options/current values and writes.
- [ ] Verify Compare triggers the documented 30-second bypass and reports failures correctly.
- [ ] Verify custom Symphony API port setup and reconnect behavior.

### 5. Web View and package validation

- [ ] Add an optional Embedded Web Control HTTP port field to the existing integration setup/configuration flow; default it to `9990`.
- [ ] Validate the configured dashboard port as a whole number from `1` through `65535`. Do not attempt a setup-time connection or bind test: the embedded server is not running during setup.
- [ ] Persist the selected dashboard port as integration-level configuration shared by all configured Symphony VP devices.
- [ ] At runtime, bind the embedded server to the configured port; this bind is the definitive availability check.
- [ ] If the port is occupied or the server otherwise fails to start, log the failure and continue native integration startup without advertising the Web View entity.
- [ ] Ensure the Remote-advertised Web View URL uses the actual configured dashboard port, including when a published URL override is used.
- [ ] Confirm the optional Web View server starts on the configured bind/port.
- [ ] Confirm dashboard startup failure does not block native integration startup.
- [ ] Confirm Remote Web View URL is reachable for local and external deployments.
- [ ] Verify `UC_SYMPHONY_WEBVIEW_URL` override and non-default dashboard port.
- [ ] Verify multiple configured processors route to the correct dashboard.
- [ ] Confirm dashboard uses shared in-memory state and does not open a second Symphony API connection.
- [ ] Run the ARM64 bundle workflow.
- [ ] Inspect archive contents and confirm the executable, `driver.json`, and packaged static HTML/JS/CSS are present.
- [ ] Install the archive on the Remote and verify startup, entities, Web View, restart, and removal/reinstall behavior.

### 6. Release gate

- [ ] No known critical startup, connection, control-write, or packaging defects.
- [ ] Full unit suite and compilation pass on the exact release candidate.
- [ ] ARM64 bundle builds and its contents are inspected.
- [ ] Initial Remote smoke test remains successful after the final candidate is installed.
- [ ] Release notes accurately describe implemented functionality and remaining limitations.
- [ ] Tag `v0.1.0` and publish the install archive only after the checks above are complete.

## Remote smoke-test result already reported

The user reported an initial smoke test on the physical Remote: several sensors and the Web View loaded and worked. This is a successful initial smoke test, not exhaustive validation of every profile/processor write, Compare, network topology, or failure mode.

## Commands

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python -m compileall -q intg_symphonyvp tests
python -m unittest discover -s tests -v
```

Record results against the exact commit tested. Use **Not tested**, **Pass**, **Fail**, or **Blocked** for individual checks, and retain logs/API responses for failures.
