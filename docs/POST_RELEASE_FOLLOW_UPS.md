# Post-release follow-ups

**Tracking status:** Open — identified after publication of v0.1.0  
**Target:** Proposed v0.1.1 corrective release  
**Repository:** [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

This document tracks four findings identified after the v0.1.0 release. These are follow-up work items, not changes already implemented or validated. Keep the published v0.1.0 tag and Release immutable; address the items in a subsequent development cycle.

## 1. Display Peak must use the device schema limits

**Priority:** High — control correctness  
**Status:** Implementation, regression tests, documentation, and CI complete; live-server and physical Remote validation pending.

### Finding

The Remote Number entity currently exposes a 0–10,000 nit range, but Symphony VP's schema has specified **20–4000 nits** since the firmware's first release. Against the live server, a value of 137 saved successfully, while 0, 10, 5000, and 10,000 were rejected. The earlier physical validation did not probe the limits, so it did not catch the mismatch.

A scratch-copy change that removed the Display Peak special case in `create_tune_entities()` in `tune.py` caused the control to use the device-provided limits and display 20–4000.

### Planned work

- [x] Inspect the current implementation and schema handling in `tune.py`.
- [x] Remove the Display Peak-specific range override from `create_tune_entities()`; use the same schema-derived min/max/step handling as other numeric controls.
- [x] Update the Display Peak tests to use the schema-provided range.
- [x] Add/adjust regression coverage to assert the schema-provided 20–4000 limits are exposed and invalid out-of-range values are not accepted by the integration.
- [x] Update the public README and `docs/DECISIONS.md` to remove the incorrect 0–10,000 claim and document that Display Peak follows the device schema.
- [x] Run the full automated suite: Tests workflow #313 passed all 75 tests on exact source/test commit `a632cf781dd70bccf890f86fa7acf61917c89813`.
- [ ] Verify a valid in-range value can be written to the live Symphony VP server; verify values outside the supported range are rejected or constrained consistently with the API contract and the physical Remote exposes the schema bounds.

**Acceptance criteria:** The Remote entity exposes 20–4000 nits from the current device schema, no Display Peak-specific hard-coded range remains, and tests/documentation agree with the device contract.

## 2. Serialize disconnect with the initial connection attempt

**Priority:** High — connection lifecycle correctness  
**Status:** Next implementation focus; not implemented in the repository. A candidate lock-based fix was observed in a scratch copy only. Inspect framework lifecycle/cancellation semantics before coding.

### Finding

A device disconnected during a slow first connection attempt was observed to become live approximately 10 seconds later. This indicates that the in-progress connection/recovery path can complete after disconnect has been requested.

In a scratch copy, making `disconnect()` acquire the per-device `_connect_lock` fixed the observed race.

### Planned work

- [ ] Inspect the current `connect()`, `disconnect()`, recovery-worker, and cancellation lifecycle before changing code.
- [ ] Confirm the lock ordering and cancellation behavior; avoid deadlocks or waiting indefinitely for a stalled connection.
- [ ] Serialize `disconnect()` against the in-progress initial connection using `_connect_lock`, or implement an equivalent lifecycle-safe solution if inspection shows a better approach.
- [ ] Add a deterministic regression test: hold the first connection/discovery attempt open, request disconnect, then release the delayed attempt; assert the device remains disconnected and no late recovery/SSE worker leaves it live.
- [ ] Retain coverage for normal connect, concurrent connect, failed-connect retry, cancellation, and reconnect after a completed disconnect.

**Acceptance criteria:** A disconnect requested during a slow initial connection cannot be undone by that stale connection attempt; normal reconnect remains possible and all lifecycle tests pass.

## 3. Correct and complete the public README

**Priority:** Medium — documentation accuracy  
**Status:** README updated on `feature-validation`; content verified against the current sensor definitions and setup flow.

### Findings

- Both `main` and the former `feature-validation` implementation define **31 sensor entities** in `intg_symphonyvp/sensor.py`; `create_sensors()` constructs one entity for each definition.
- The `main` README correctly says **31 sensors**, but its visible table documents only **20**.
- The former `feature-validation` README says **20 sensors** and lists those same 20, so its count is stale relative to the implementation.
- The 11 sensor definitions missing from the README table are:
  - Input Colour Format
  - Input Bit Depth
  - Input MaxCLL
  - Input MaxFALL
  - Mastering Display Peak
  - Mastering Display Black
  - Source Peak
  - Look-ahead Delay
  - Missed Measurements
  - Scene Cuts
  - Detected Aspect Ratio
- The README does not document the **Dashboard HTTP Port** setup field.

### Planned work

- [x] Expand the README sensor table to document all 31 registered sensor entities, retaining the existing 20 and adding the 11 listed above.
- [x] Document the Dashboard HTTP Port setup field, including its purpose, shared integration-wide scope, default 9990, valid range 1–65535, saved-setting/environment-override precedence, and restart requirement.
- [x] Check the README against the current setup flow and settings implementation; distinguish the dashboard listener port from the Symphony VP API port, listener bind address, and advertised dashboard URL.

**Acceptance criteria:** The README documents all 31 registered sensor entities and accurately documents Dashboard HTTP Port setup.

## 4. Make Compare a momentary toggle control

**Priority:** Medium — Remote interaction correctness  
**Status:** Second implementation focus (after item 2); not implemented. Revalidate authoritative API/status behavior before choosing the control model.

### Finding

The current Compare control is presented as a button, but the intended Remote interaction is a toggle: the user should be able to start and stop Symphony VP's temporary 30-second processing bypass. A persistent state toggle must not imply that Compare remains active indefinitely or that the Remote can independently guarantee the device's temporary bypass state.

### Planned work

- [ ] Inspect Symphony VP's Compare API behavior and the current Remote command implementation.
- [ ] Confirm how the device reports the active/inactive Compare state, including the automatic end of the 30-second bypass.
- [ ] Implement an appropriate toggle interaction that starts and stops Compare, without presenting an unsupported or stale state.
- [ ] Ensure the Remote control returns to inactive when the device's temporary bypass expires, is stopped, or becomes unavailable.
- [ ] Add regression tests for start, stop, automatic expiry, repeated commands, and device disconnect.
- [ ] Update README, decision notes, and testing documentation where the user-facing behavior is described.
- [ ] Validate the behavior against a live Symphony VP server and physical Remote.

**Acceptance criteria:** The Remote presents Compare as a usable start/stop toggle, accurately reflects the temporary bypass lifecycle, and does not remain active after the device has ended Compare.

## Branch baseline

On 2026-12-14, `feature-validation` was deliberately reset to the exact `main` commit `4d230b055ac7a7a16f969411efa30e1baa1ad4cd`. The former `feature-validation` head (`4ae7d4e0f1b32c37c813f495ec9100d0b071855f`) was preserved as `backup/feature-validation-pre-main-sync-2026-12-14`. The branches were verified identical immediately after the reset. This is a baseline synchronization only; no corrective runtime work was applied.

## Implementation and release boundaries

- Runtime changes belong on `feature-validation` only.
- Tests, workflows, and development documentation belong on `tests-and-docs`; mirror changed runtime files byte-for-byte to `tests-and-docs` for CI.
- Keep `main` and the published `v0.1.0` tag/Release unchanged.
- Do not merge, tag, publish, force-push, dispatch a manual ARM64 workflow, or modify the external Symphony VP project without explicit approval.
- Before implementation, inspect live branch heads, current files, existing tests, and relevant CI workflows. Read `docs/DECISIONS.md`, `docs/TESTING.md`, and `docs/HANDOFF.md`.
- Keep unit/CI, live Symphony VP, physical Remote, and ARM64 package evidence distinct.
- Do not assume scratch-copy fixes are production fixes. Reproduce and validate each change in the repository.

The proposed v0.1.1 scope is these four items. Do not add unrelated enhancements to this corrective pass without discussing them first.


## Next-session execution order — items 2 and 4

The next development session is explicitly scoped to these two items, in order:

1. **Item 2 — disconnect race.** Inspect `device.py`, recovery-worker lifecycle, and pinned `ucapi-framework==1.10.0` cancellation semantics. Add a deterministic event/barrier regression test before applying a narrow lock/lifecycle fix. Verify disconnect cannot be undone by a delayed initial connection and that normal reconnect remains possible.
2. **Item 4 — Compare toggle.** Revalidate the authoritative Symphony VP API and live/status/SSE representation of Compare active state, early stop, and automatic expiry. Do not rely solely on the unverified earlier note about `seconds: 0`. Reuse existing SSE telemetry; do not add polling or another API session. Confirm UC interaction capabilities and define stale/unknown/error behavior before coding.

For both items, runtime changes belong on `feature-validation`; tests and development documentation belong on `tests-and-docs`, with runtime files mirrored byte-for-byte. Keep `main` and v0.1.0 immutable. No merge, tag, release, force-push, or manual ARM64 dispatch without separate approval.

Item 1's corrected physical Remote range/write check remains outstanding and must not be represented as passed. Item 3's README correction is complete.
