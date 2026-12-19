# Current checkpoint — v0.3.3 promotion preparation (18 December 2026)

This checkpoint supersedes the earlier recommended sequence below where it calls for live SSE/Compare validation before promotion.

## Agreed scope and current state

- Latest published release: **v0.3.2**.
- main: e4aa902715b456c0e6e8e9e2a422ac352887bc5f.
- feature-validation: c2aacb7936a22aa10af5a6b21fe2f9adc2c0d4fd; driver.json and pyproject.toml both identify **0.3.3**.
- tests-and-docs: documentation-only checkpoint updates follow the validated runtime/test baseline at 7b16d8c810b80272383a564bcb03c2d4e1a6d5c3.
- The three runtime fixes are the exact changes recorded in [af7f514](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/af7f514b7c3cf4248b6ed1d0f47c6215235f5edd): SSE retry backoff resets only after a stable 30-second stream; numeric tune schema ranges/steps are validated; Web View module-level port fallback uses the server configured port.
- The feature branch 0.3.3 metadata bump is [c2aacb7](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/c2aacb7936a22aa10af5a6b21fe2f9adc2c0d4fd).
- Tests workflow [#50420681078](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/50420681078) passed compilation and **127 tests** on the exact tests-and-docs head above. This is automated CI evidence only.

## Explicitly deferred validation

The user has decided not to perform live Symphony VP SSE cadence/heartbeat checks, Compare freshness behavior checks, or a physical Remote smoke test for these three fixes at this time. Record these as **deferred / not validated**, never as passed. This does not block preparing the narrowly scoped promotion candidate.

Native OSD page visual validation remains a separate item in NATIVE_OSD_MENU.md; it is not part of these three fixes.

## Promotion boundaries

Prepare the promotion candidate from the current main commit, not by merging divergent branches. Its only intended changes are:
- intg_symphonyvp/device.py
- intg_symphonyvp/tune.py
- intg_symphonyvp/web_control/__init__.py
- driver.json (0.3.3)
- pyproject.toml (0.3.3)

Do not include remote.py, README changes, tests, documentation, or workflow changes in the runtime promotion PR. The authoritative docs/tests remain on tests-and-docs; runtime files remain byte-identical between feature-validation and tests-and-docs.

Promotion review PR [#14](https://github.com/joemacjr92/uc-intg-symphonyvp/pull/14) is open as a draft from release/v0.3.3-runtime-promotion at head d69de1bf4185d9cf403cfff61005eb92a764e099. Its diff was verified to contain exactly the five files listed above. No PR workflow run or status checks were returned. No ARM64 build has been run for this candidate. Do not dispatch the development or official release workflow, merge, tag, or publish without separate explicit approval.

---

# Engineering Follow-up: Reliability and Web View Fixes

**Date:** 2026-12-18  
**Repository:** `joemacjr92/uc-intg-symphonyvp`

## Scope

This follow-up records the fixes completed after the integration code review. The work was deliberately limited to the development and documentation branches. No changes were made to `main`, and no release, tag, merge, force-push, or manual ARM64 workflow dispatch was performed.

## Completed changes

### 1. SSE reconnect backoff lifecycle

**File:** `intg_symphonyvp/device.py`

Previously, the reconnect delay was reset as soon as HTTP discovery succeeded. That meant an integration could repeatedly establish HTTP connectivity, fail almost immediately while opening or maintaining the SSE live stream, and retry at the shortest delay.

The reset now happens only after the SSE stream has remained active for at least 30 seconds. A short-lived stream failure therefore preserves the accumulated exponential backoff. This makes repeated SSE failures less aggressive while allowing a genuinely stable stream to restore the normal retry cadence.

### 2. Numeric schema-step validation

**File:** `intg_symphonyvp/tune.py`

Numeric tune schema values are now checked before a number entity is constructed:

- Minimum, maximum and step must be numeric, finite values.
- Boolean values are not accepted as numbers.
- Maximum must be greater than minimum.
- Step must be greater than zero.

Invalid number definitions are skipped by the entity factory, while direct construction rejects invalid schema data with `ValueError`. This prevents invalid step values (including zero) from reaching slider/step calculations.

### 3. Web View base-URL fallback

**File:** `intg_symphonyvp/web_control/__init__.py`

The module-level `webview_base_url()` fallback previously referenced `self.port`, even though no `self` exists in that function. The fallback now uses the configured web-control server port. The ordinary call path already supplied a port explicitly; this fixes the latent fallback failure.

### 4. Web View URL configuration clarification

The setup form already exposed only the Dashboard HTTP Port; it did not expose a Web View URL field. The README now makes that explicit and no longer presents `UC_SYMPHONY_WEBVIEW_URL` as a normal user configuration option. Automatic host selection is documented in `docs/WEB_CONTROL.md`, including the existing interface, route-derived and loopback branches. The environment-only override remains available as an exceptional troubleshooting escape hatch, not a normal setup requirement.

Regression tests now cover the automatic integration-interface and route-derived address paths. Existing tests continue to cover loopback and the environment-only override.


### 5. README alignment

**File:** `README.md`

The `feature-validation` README's Native OSD Remote section was brought into line with the implementation and the existing documentation on `main`. It documents the OSD Remote entity, menu navigation/toggle behavior, Dashboard open/close/toggle commands, and the intended separation from Activity-specific physical button assignments.

The existing behavior was documented; this work did not introduce a new OSD entity or change the OSD command implementation.

## Tests added

The authoritative test suite on `tests-and-docs` now includes regression coverage for:

- An SSE stream that fails immediately after HTTP discovery does not reset the reconnect backoff.
- Invalid numeric schema steps are skipped by the factory and rejected by direct number-entity construction.
- `webview_base_url()` uses the configured server port when no explicit port is passed.

The runtime files on `tests-and-docs` were mirrored byte-for-byte from `feature-validation`.

## Commits and CI

| Branch | Commit | Summary |
|---|---|---|
| `feature-validation` | [`af7f514b7c3cf4248b6ed1d0f47c6215235f5edd`](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/af7f514b7c3cf4248b6ed1d0f47c6215235f5edd) | Runtime fixes, README alignment |
| `tests-and-docs` | [`e4e8ca6a41014fad7041b74416c327710c0d88d6`](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/e4e8ca6a41014fad7041b74416c327710c0d88d6) | Mirrored runtime, regression tests, README alignment |

The GitHub Actions run [50418063869](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/50418063869) completed successfully, including source compilation and the test suite.

CI success confirms the automated checks for this change set. It does not replace validation against a physical Symphony VP processor and Unfolded Circle Remote.

## Deliberately deferred

These items were reviewed but not changed because the evidence needed to make a safe decision is not yet available.

### Compare freshness threshold

The `compare_active` freshness cutoff remains at 2 seconds. Before changing it, inspect the actual cadence and heartbeat behavior of Symphony VP's `/api/live` SSE stream on a running processor. The current behavior avoids issuing a toggle when Compare state is unknown; do not weaken that safeguard without evidence.

### Physical Web View reachability

The user reports that the current Web View opens successfully on the Remote. The setup form has no URL field, and the user-facing README now describes automatic URL selection rather than asking users to configure a URL. The host-selection algorithm itself was not changed. The exact advertised URL has not been independently captured in this work; if a future network issue appears, verify the selected address and physical reachability before changing the heuristic.

### Other review observations

- The release workflow's cosmetic step-summary quoting issue was not changed.
- The dashboard server's default `0.0.0.0` bind and lack of authentication remain unchanged. The dashboard is currently read-only; revisit exposure/security if write actions are added or the deployment threat model changes.

## Recommended next evaluation sequence

1. **Re-establish repository state.** Fetch current remote heads and verify the runtime mirror before any edits.
2. **Live SSE / Compare validation.** Observe Symphony VP `/api/live` event cadence and heartbeat semantics during idle and active processing. Establish whether the 2-second Compare freshness threshold is appropriate; do not change it until the upstream stream contract is understood.
3. **Release workflow summary quoting.** Review the backtick/command-substitution issue in `main`'s ARM64 release workflow. Prepare a narrowly scoped fix, but do not modify `main` without explicit approval.
4. **Dashboard exposure/security boundary.** Assess the default `0.0.0.0` bind and lack of authentication for the read-only dashboard. Decide whether documentation alone is sufficient or whether a configuration/security change is warranted; do not add write routes as part of this review.
5. **Record physical validation separately.** The user reports that the current Web View works. If further URL debugging is needed, capture the actual advertised URL and test restart/reachability on the physical Remote.
6. **Only after evidence is collected, prepare a narrowly scoped next change.** Keep runtime changes on `feature-validation`, mirror runtime/tests/docs on `tests-and-docs`, and preserve `main` as release-ready only.

## Branch and release guardrails

- Do not merge into or otherwise modify `main` without explicit approval.
- Do not create or move tags, publish releases, force-push, or manually dispatch ARM64 release workflows without explicit approval.
- Do not change Compare freshness or Web View host detection based only on assumptions; gather upstream-stream or physical-device evidence first.
- Keep the authoritative test suite and development documentation on `tests-and-docs`; keep its runtime mirror byte-identical to `feature-validation`.
