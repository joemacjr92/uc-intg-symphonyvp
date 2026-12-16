# Post-release follow-ups

## Historical checkpoint — v0.2.0 published; next OSD capability investigation

**Recorded:** 15 December 2026  
**Release:** [Symphony VP Integration v0.2.0](https://github.com/joemacjr92/uc-intg-symphonyvp/releases/tag/v0.2.0)

The v0.2.0 release is published and the release-page description has been cleaned up. The previous v0.2.0 release-preparation checklist is closed.

- Tag `v0.2.0` points to `ca7649dde979bbf155d84f3103afe02e88f8d3a4`.
- ARM64 Release workflow #11 succeeded: [run #11](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49657443399).
- The ARM64 archive is attached to the release. A `.sha256` sidecar asset remains attached, but its embedded checksum was not independently verified; the checksum value was removed from the release description.
- Tests workflow #462 passed compilation and all **106 tests** on exact `tests-and-docs` HEAD `799dc84dd8257a52b8f3f6c6ba54733c0eb10180`: [run #462](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49657093604).
- Simulator command-path validation and physical Unfolded Circle Remote validation passed.
- The first-class OSD Remote is released with two 4×6 pages and nine commands. No OSD state sensor or separate Menu Button exists.

### Branch synchronization

The current GitHub trees were compared directly:

- All 17 files under `intg_symphonyvp/` match byte-for-byte across `main`, `feature-validation`, and `tests-and-docs`.
- `README.md`, `driver.json`, and `pyproject.toml` also match across all three branches.
- No runtime sync from `main` to `feature-validation` is required.
- The workflow difference is intentional: production `release-arm64.yml` stays on `main`; development `test-build-arm64.yml` stays on `feature-validation`; Tests CI and documentation stay on `tests-and-docs`.
- Do not merge or reset branches merely to align their commit histories.

### Next task

Perform a **read-only investigation** of additional Symphony VP OSD/menu actions that could be exposed directly through the Remote. The user's motivating example is opening an information/status screen directly without first opening the menu.

Inspect the Symphony VP source/API to identify externally callable actions, distinguish stable API commands from internal UI behavior, and document evidence in `docs/NATIVE_OSD_MENU.md` (and `docs/DECISIONS.md` if a decision is needed). Do not implement new commands until findings and proposed scope have been reviewed and approved.

Keep the current nine-command OSD Remote, physical mappings, Activities, and no-sensor decision unchanged during the investigation. Do not add generic OSD page/content handling or speculative commands.

See [HANDOFF.md](HANDOFF.md) for the full current branch state, validation details, safety boundaries, and next-step procedure.


---

**Corrective status:** CLOSED for v0.1.1. All four tracked corrective items are included in the published release. The planning records below are historical; their old branch heads, open checkboxes, and branch-policy statements are superseded by the current repository policy at the end of this file.

**Published release:** https://github.com/joemacjr92/uc-intg-symphonyvp/releases/tag/v0.1.1  
**Release source:** `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`.

**Historical tracking status at discovery:** Open — identified after publication of v0.1.0  
**Corrective target:** v0.1.1 (published; corrective tracker closed)  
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
**Status:** Runtime implementation, deterministic disconnect-race test, explicit reconnect-after-disconnect test, Compare saved-bypass regression, and CI complete (Tests #328, 83 tests). Live-device validation remains a separate check.

### Finding

A device disconnected during a slow first connection attempt was observed to become live approximately 10 seconds later. This indicates that the in-progress connection/recovery path can complete after disconnect has been requested.

In a scratch copy, making `disconnect()` acquire the per-device `_connect_lock` fixed the observed race.

### Planned work

- [x] Inspect the current `connect()`, `disconnect()`, recovery-worker, and cancellation lifecycle plus the pinned `ucapi-framework==1.10.0` implementation.
- [x] Confirm `connect()` holds `_connect_lock` across framework discovery and poll-task creation; the framework does not serialize disconnect itself.
- [x] Confirm lock ordering: `_connect_lock` is outermost; worker cleanup, framework poll cancellation, and API-client close do not acquire it recursively.
- [x] Serialize the entire `disconnect()` teardown under the existing `_connect_lock`, so a delayed connection cannot create workers after teardown.
- [x] Add a deterministic event/barrier regression test that holds initial discovery open, requests disconnect, releases discovery, and verifies no late live state or orphaned settings/poll worker.
- [x] Retain coverage for normal connect, concurrent connect, failed-connect retry, cancellation/retry, and reconnect after a completed disconnect.
- [x] Confirm Tests workflow #328 passed compilation and all 83 tests on exact source/test commit `7e01de98915880d8f7f60370589ad1df9a0199fa`, including explicit reconnect after completed disconnect and saved Processing=BYPASS versus temporary Compare state.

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
**Status:** Runtime implementation, focused regression tests, and CI complete (Tests #323, 80 tests). Live-server and physical Remote validation remain outstanding.

### Finding

The current Compare control is presented as a button, but the intended Remote interaction is a toggle: the user should be able to start and stop Symphony VP's temporary 30-second processing bypass. A persistent state toggle must not imply that Compare remains active indefinitely or that the Remote can independently guarantee the device's temporary bypass state.

### Planned work

- [x] Inspect the authoritative Symphony VP API documentation and current Remote command implementation.
- [x] Confirm compare_s is included in /api/status and in the existing /api/live SSE snapshots (four updates per second); confirm seconds: 0 stops Compare immediately.
- [x] Keep the existing fixed-label button.compare entity and entity ID. A second press starts/stops based on fresh compare_s; no dynamic label or entity-type migration is required.
- [x] Reject the command when Compare telemetry is missing or older than two seconds; command failures preserve the last known state.
- [x] Use the API command response for immediate state reconciliation, then the existing SSE stream for countdown and automatic expiry.
- [x] Add regression tests for start, early stop, automatic expiry through SSE, unknown/stale state, API failure, and button command routing.
- [x] Update the README, decision notes, handoff, and testing documentation.
- [x] Tests workflow #323 passed compilation and all 80 tests on exact source/test commit `52086d015e32652a979be1fd66939de95cf38165`.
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


## Corrective implementation order — items 4 then 2

The user reprioritized the remaining corrective work on 14 December 2026:

1. **Item 4 — Compare toggle.** Runtime and test changes are complete; Tests #323 passed compilation and all 80 tests on exact commit `52086d015e32652a979be1fd66939de95cf38165`. Live-server and physical Remote validation remain separate gates.
2. **Item 2 — disconnect race.** Runtime implementation and deterministic barrier regression test are committed. Confirm CI on the exact mirrored source/test commit, then preserve the live/physical evidence boundaries and proceed to the next release-preparation steps.

Keep the existing branch and release boundaries below. Do not start unrelated work.

For both items, runtime changes belong on `feature-validation`; tests and development documentation belong on `tests-and-docs`, with runtime files mirrored byte-for-byte. Keep `main` and v0.1.0 immutable. No merge, tag, release, force-push, or manual ARM64 dispatch without separate approval.

Item 1's corrected physical Remote range/write check remains outstanding and must not be represented as passed. Item 3's README correction is complete.

---

## Final corrective closure — v0.1.1 published (14 December 2026)

| Item | Delivered result | Closure evidence |
|---|---|---|
| Display Peak schema limits | Uses schema-provided 20–4000 nits, step 1; no hard-coded 0–10,000 override | Runtime included in v0.1.1; schema boundary regression tests retained |
| Disconnect during initial connection | `disconnect()` serializes teardown against `connect()`; deterministic race and reconnect coverage | Included in v0.1.1; test/docs suite includes both lifecycle cases |
| Public README | 31 sensors, current setup fields, Display Peak range, Compare toggle | Public README on `main` is the reference; development README synchronized to it |
| Compare toggle | Fixed-label Button starts at 30 seconds and stops at zero seconds using fresh `compare_s` state | Included in v0.1.1; start/stop, expiry, stale-state, API-failure, and routing tests retained |

**Release/package evidence:** Release ARM64 Package #6 (run ID `49425687673`) succeeded on `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`; both the ARM64 archive and SHA-256 file are attached to the published Release.

**Current test/CI evidence:** Tests #330 (run ID `49416233814`) passed compilation and the full 83-test suite on exact `tests-and-docs` commit `b9589097382d06e3ecfe13bad3291f6f4beda349`. All 16 runtime files are byte-identical across `main`, `feature-validation`, and `tests-and-docs`.

**Remaining validation distinctions:** Do not infer live Symphony VP checks of all corrected boundaries/lifecycle cases or physical Remote package lifecycle validation from unit tests or the successful ARM64 build. Record these only after they are actually performed. Simulator validation is also separate.

The next phase is repository hygiene and branch ancestry review, not new feature implementation. Keep the established branch policy and do not merge, delete, rewrite, force-push, tag, or publish without explicit approval.


---

## Current repository policy — 14 December 2026

The test-suite ownership transition is complete. The corrective work tracked in this document remains closed for v0.1.1; this section records the current repository workflow rather than reopening those items.

- `main`: release runtime and ARM64 release workflow only. No `tests/` directory or Tests workflow.
- `feature-validation`: runtime implementation and validation only. No `tests/` directory or test workflow.
- `tests-and-docs`: sole authoritative test suite, Tests CI, manual ARM64 Test Bundle, development documentation, and byte-identical runtime mirror.
- Runtime changes are made on `feature-validation` and mirrored byte-for-byte to `tests-and-docs`; tests and engineering documentation are maintained only on `tests-and-docs`.
- The ARM64 release workflow on `main` checks out `tests-and-docs`, records the exact test-suite revision, and runs that suite before packaging.
- The nine test modules contain 83 test methods. Tests workflow [#347](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49443462170) passed all 83 tests and compilation on exact `tests-and-docs` SHA `17e5c2b4041a64a98bdcc638d6017af554063cdb`.
- All 18 runtime files were verified byte-identical across the three branches at the recorded baseline.

Current branch heads at the start of this documentation cleanup were:
- `main`: `8f3d04d8ef84aa58d8f9b9bc3d657d3fba8f1263`.
- `feature-validation`: `66971e336206100bc6d0338221fe1b4fb61ec88f`.
- `tests-and-docs`: `17e5c2b4041a64a98bdcc638d6017af554063cdb`.

Recheck live heads after the documentation commit. Do not treat historical branch tables above as current. The updated cross-branch test checkout in the release workflow still needs validation by an authorized tag-triggered or Release-publication run; the published v0.1.1 assets and release tag are not changed by this documentation work.


---

## Release pipeline redesign — 16 December 2026

The user approved a two-path release architecture. See [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md) for the full plan and existing workflow inventory.

- Manual development build: default source `feature-validation`; reject `main`; validate and build ARM64; upload a GitHub Actions artifact only. No Release creation/update, release asset upload, or Docker publishing.
- Official release: `release.published` only; exact tag on `main`; authoritative tests from `tests-and-docs`; build once; pass the same-run artifact to a publish job; automatically attach archive and checksum without clobbering existing assets.
- Keep the test-only CI workflow. Retire duplicate ARM64 packaging workflows only after replacement validation and explicit approval.
- Audit finding: the current Symphony VP release workflow has no Docker image publishing step. Confirm whether an image is actually required and its registry contract before adding any such behavior.
- No workflow changes/deletions, tags, releases, or manual production dispatches were performed in this documentation pass. The existing v0.3.0 pre-release remains untouched.


---

## Release workflow redesign — implementation checkpoint (16 December 2026)

The approved release-first workflow architecture is now implemented; end-to-end validation remains pending.

- Shared reusable package workflow added on `tests-and-docs`: `.github/workflows/package-arm64.yml`.
- Production release workflow on `main` now triggers only on `release.published`, verifies the tag commit is contained in `main`, runs authoritative tests, builds once, and publishes the same-run artifact.
- Publisher permissions are limited to `contents: write`; package/build is read-only. Existing identical assets are preserved; conflicting assets fail; no `--clobber`; final assets are downloaded and verified.
- Manual dispatcher on `main` defaults to `feature-validation`, rejects commits contained in `main`, and only creates an Actions artifact. It is on the default branch because GitHub requires that for `workflow_dispatch`.
- The artifact contains archive, checksum, and build manifest; only archive and checksum are attached to a Release.
- No Docker publishing was introduced.
- Legacy duplicate package workflows remain pending validation and separate cleanup approval.
- No manual build, production release dispatch, tag, or release modification occurred. v0.3.0 and its assets remain untouched.

Current implementation heads: `main` `3d5e305064c51bb85b8eee1045733daa54b3e393`; `feature-validation` `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad`; `tests-and-docs` `b433ce7dcf20fadbec1667e5b7c002ac827a3eb5`.

Next: validate workflow syntax/semantics, run test-only CI, then request approval for a manual ARM64 build. Do not remove legacy workflows until the replacement is proven and cleanup is approved.


## Validation evidence update — 16 December 2026

Tests-only CI [#49886098224](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49886098224) passed on exact `tests-and-docs` commit `0042bb1a1417f09384c9780791153790941fab17`. The GitHub Actions API reports the new production release and manual dispatcher workflows as active. This is not evidence of a reusable ARM64 workflow run, package build, or release publication; those remain pending. No manual or production dispatch was performed.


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

## Current release-workflow checkpoint — 16 December 2026

The complete workflow inventory, architecture, manual-dispatch instructions, trigger analysis, and cleanup recommendations are in [RELEASE_WORKFLOW_REDESIGN.md](RELEASE_WORKFLOW_REDESIGN.md). This checkpoint supersedes earlier pending-validation statements in this document.

- The three-workflow architecture is implemented: official release publisher and manual dispatcher on `main`, reusable package workflow on `tests-and-docs`.
- `tests-and-docs/.github/workflows/tests.yml` remains the authoritative test-only CI workflow and must be kept.
- The redesigned manual workflow passed run [#49890471466](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49890471466): dispatcher `main`, source `feature-validation` at `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad`, 111 tests passed, ARM64 package and manifest validated, archive checksum `7e3074e5f38519d9e04190d20ea84f1f8bf5025f625807f81118bb784e9461bc`.
- The six summary echo statements were corrected in commit `79c2f3fc874f2ae6efb8d41fc60c773e6d17d175`; validate that correction during the next meaningful development build.
- The official release publisher has only static source review, not end-to-end publication validation. Do not use or modify v0.3.0 for testing; any test release/tag requires explicit approval.
- Legacy `feature-validation/test-build-arm64.yml` and `tests-and-docs/build-test-bundle.yml` remain temporarily. Removal requires replacement validation and separate approval.
- No workflow cleanup, tag, release, merge, Docker publish, or runtime change was performed in this documentation reconciliation.


**Additional workflow follow-up:** `release-arm64.yml` still contains six shell-interpreted backtick summary `echo` statements (three in release validation and three in publisher success summary). Correct them before the first approved release-publisher run; this is separate from the package summary fix at `79c2f3f`. Do not dispatch solely for this cosmetic check.


## Release publisher summary quoting correction — 16 December 2026

Completed: corrected all six shell-interpreted backtick substitutions in `main/.github/workflows/release-arm64.yml` (three release-validation summary lines and three publisher-success summary lines). Commit: [`b967f4633dff6ad55da13f219432814045204dc7`](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/b967f4633dff6ad55da13f219432814045204dc7). The remote diff was verified and limited to those six lines. No release workflow dispatch, tag, release, or asset modification occurred.

Remaining: review publisher failure/retry behavior; design separately approved end-to-end publisher validation without touching v0.3.0; and obtain separate approval before removing the two legacy package workflows. Do not dispatch solely to validate the cosmetic summary correction. Keep `tests.yml`.


## Release workflow retry hardening — 16 December 2026

- [x] Add a dedicated official-release failure summary covering validation, package/tests, and publisher failures, including cases where the publisher is skipped.
- [x] Pin the reusable ARM64 package workflow and authoritative test suite to immutable `tests-and-docs` commit `8432697e161be1c1eb64b5474695ebf492ac8295` in both callers on `main`.
- [x] Record package workflow and test-suite refs in the generated build manifest.
- [x] Document retry handling: publisher-only failure uses **Re-run failed jobs**; validation/package failure uses **Re-run all jobs**; asset-content conflicts require manual investigation.

Still outstanding:
- End-to-end official release publisher validation, which requires a separately approved release/tag and must not use or modify `v0.3.0`.
- Separate approval before removing either legacy ARM64 packaging workflow.
- Confirm whether Docker image publishing is actually required and, if so, define its registry and tagging contract before adding it.

No workflow dispatch, tag, release, or asset modification was performed for this hardening change.

## v0.3.1 official publisher test preparation

- [x] Bump `driver.json` and `pyproject.toml` to `0.3.1` on `main`.
- [x] Verify exact intended source commit: `1e78b563f863ff776b3f23416117965edb4814c9`.
- [x] Confirm `v0.3.1` tag and GitHub Release do not already exist.
- [ ] Create tag `v0.3.1` at the exact source commit above.
- [ ] Publish a GitHub pre-release to trigger the official release workflow.
- [ ] Verify validation, tests, ARM64 package, manifest, asset upload, downloaded asset comparison, and checksum.

This is a public pre-release test of the release pipeline. Keep `v0.3.0` unchanged.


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
