# Release workflow redesign — agreed architecture and implementation plan

**Recorded:** 16 December 2026  
**Status:** Implemented; redesigned manual ARM64 build validated on 16 December 2026. Official release publication validation and separately approved legacy cleanup remain outstanding.

## Objective

Separate the everyday development package from an official production release. The user should not have to manually download and re-upload binaries to publish a release. GitHub Actions should build and validate the package, then attach the exact package it built to the GitHub Release.

The two paths have different purposes and must not be conflated.

## Workflow A — Manual development/test build

Purpose: produce an installable ARM64 package for local testing of development code.

- Trigger: manual dispatch only.
- Default source: `feature-validation`.
- The user may select a specific non-`main` branch or commit when needed.
- Explicitly reject `main` as a manual build source. A production release must use the official release path.
- Run the authoritative test suite and compile checks, then build and validate the ARM64 install bundle.
- Upload the validated archive and checksum as a GitHub Actions artifact with a useful source-ref/short-SHA identifier.
- Do not create or modify a GitHub Release.
- Do not attach release assets.
- Do not publish a Docker image or any other production artifact.
- Artifact retention should be long enough for practical testing, but this is a temporary CI artifact rather than a release asset.

The user downloads the artifact only when they want to install it locally. There is no separate upload step.

## Workflow B — Official production release

Purpose: publish a tested package for a versioned production release.

- Trigger: GitHub `release.published` only. This event is suitable for both pre-releases and normal releases.
- Remove the `push.tags` trigger so pushing a tag alone does not start a production build.
- Resolve and check out the exact tag associated with the published Release.
- Verify that the tag resolves to the intended commit on `main`, and that `driver.json` and `pyproject.toml` versions agree with the tag.
- Check out the authoritative tests from `tests-and-docs`, record the exact test-suite commit, and run compile checks and the complete test suite.
- Build the ARM64 install package once.
- Validate the bundle contents, executable permissions, embedded driver metadata, and archive extraction.
- Generate and verify a SHA-256 checksum.
- Pass the exact validated archive and checksum from the package job to the publish job using a workflow artifact from the same run. The publish job must not rebuild.
- Attach the archive and checksum automatically to the already-published GitHub Release.
- Do not overwrite existing release assets silently. Remove `--clobber`; preflight asset names and fail safely if an asset already exists.
- Verify the final release assets and checksum after upload.
- Keep permissions least-privilege: read-only for build/test, `contents: write` only for the publish job.
- Keep concurrency non-cancelling; scope release concurrency by release tag rather than the workflow dispatch ref.

**Docker image scope:** the audited Symphony VP `release-arm64.yml` currently builds an ARM64 install archive and attaches it to a GitHub Release; it does not currently contain a Docker image build/publish job. Do not invent a registry, image name, credentials, or new Docker publishing behavior as part of this redesign. First establish whether this repository is actually expected to publish a Docker image and, if so, identify its existing image/registry contract before adding it. The development/test workflow must never publish one.

**Failure behavior:** because this workflow starts on `release.published`, a failed build can leave a published GitHub Release without package assets. Report this clearly in the workflow summary and failure notification. A draft-release/two-phase publishing model would be a different lifecycle and is not part of this agreed design.

## Shared implementation and workflow ownership

Avoid maintaining two copies of the same PyInstaller/package-validation script. Prefer a shared reusable workflow or composite action for the common test/build/package steps, with the caller deciding whether the output is an Actions artifact only or is eligible for release attachment. The exact factoring should be selected after inspecting the current YAML and repository constraints; do not rewrite everything merely for stylistic reasons.

The manual and official paths remain logically separate:
- Manual path: non-`main` source → tests → ARM64 build → Actions artifact only.
- Release path: published tag on `main` → authoritative tests → ARM64 build → same-run artifact → automatic GitHub Release attachment.

The package is built once per run. The release publisher consumes that exact output.

## Branch policy — unchanged

- `main`: production runtime and official release workflow. Do not put tests or the authoritative test suite here.
- `feature-validation`: active runtime development and manual test-build source.
- `tests-and-docs`: authoritative tests, test CI, engineering documentation, and byte-identical runtime mirror.
- Runtime implementation changes remain on `feature-validation` and are mirrored byte-for-byte to `tests-and-docs`.
- Tests and development documentation remain on `tests-and-docs`.
- Never merge `tests-and-docs` wholesale into `main`.

## Existing workflow inventory from the 16 December 2026 audit

| Branch | Workflow | Current role | Planned treatment |
|---|---|---|---|
| `main` | `.github/workflows/release-arm64.yml` | Combined tag-push, release-published, and manual build/package workflow; attaches release assets | Split/reshape into the official release path and manual test-build path, using shared packaging logic |
| `feature-validation` | `.github/workflows/test-build-arm64.yml` | Manual ARM64 test package | Retire only after the replacement manual path has passed validation |
| `tests-and-docs` | `.github/workflows/build-test-bundle.yml` | Manual test + ARM64 package duplicate | Retire only after replacement path and documentation are verified |
| `tests-and-docs` | `.github/workflows/tests.yml` | Authoritative test-only CI | Keep |

Do not delete or disable any existing workflow until the replacement is implemented, tested, and the user explicitly approves cleanup.

## Repeatability and safety requirements

1. Pin or otherwise deliberately control the authoritative test-suite revision used by production releases; record the exact SHA in the run summary/manifest. Do not silently test against a moving branch head without recording it.
2. Record source ref, source SHA, release tag/version, test-suite SHA, builder image tag, archive filename, and archive checksum in the workflow summary and a small build manifest.
3. Keep the Unfolded Circle builder image tag explicit and distinguish it from the integration version. Consider digest pinning as a later hardening step; do not change the builder image as incidental cleanup.
4. Manual build summaries and artifact names must make the source branch and commit obvious.
5. The manual workflow must have an explicit guard that prevents source `main` from being built through the development path.
6. A manual build must not have `contents: write`, release upload commands, or registry publishing credentials.
7. A release publish job must consume the package artifact from its own workflow run, verify the checksum, check for existing assets, upload without clobbering, then verify the attached assets.
8. Keep `cancel-in-progress: false`; a newer dispatch must not cancel an active production build.
9. Pin GitHub Actions to full commit SHAs as a separate security-hardening item, not mixed into the first functional change unless separately reviewed.

## Implementation sequence

1. **Documentation baseline (this change):** record this architecture, branch policy, workflow inventory, constraints, and next steps in HANDOFF, DECISIONS, TESTING, and POST_RELEASE_FOLLOW_UPS.
2. **Read-only implementation design:** inspect exact current workflow files on all three branches, identify common steps, confirm artifact and Docker scope, and choose reusable-workflow/composite-action boundaries.
3. **Implement the manual test-build path:** default to `feature-validation`, reject `main`, run tests/build/validation, upload Actions artifact only. No release or Docker permissions.
4. **Implement the official release path:** release-published only, exact tag/main verification, authoritative test suite, one ARM64 build, same-run artifact handoff, safe release asset publishing and post-upload verification.
5. **Validate both paths independently:** test manual dispatch from `feature-validation` and a non-main commit; prove it cannot publish. Validate release logic without publishing a new production release where possible; any actual release/tag/publish action requires separate user approval.
6. **Remove duplicate workflows:** only after both replacement paths are proven and with explicit approval. Keep test-only CI.
7. **Update handoff/testing/release documentation** with exact commit SHAs, workflow run URLs, artifact behavior, and validation boundaries.

## Guardrails and current state

- This document records the approved direction; it does not authorize a release, tag, manual workflow dispatch, Docker publication, branch merge, force push, reset, rebase, or workflow deletion.
- Initial workflow implementation is recorded in the implementation checkpoint below; end-to-end validation and legacy cleanup remain pending.
- The existing v0.3.0 pre-release and its assets are not to be modified.
- At the time of this documentation pass, `tests-and-docs` was at `20272f836fcdc250b271c8060cc4eeb9e6639dbe` before this documentation commit. Re-read live branch heads before implementation; never assume this SHA remains current.
- Current main release workflow includes both `push.tags` and `release.published`, and its manual dispatch defaults to `main`; this is precisely the behavior to correct.


---

## Release workflow implementation checkpoint — 16 December 2026

The approved release-first architecture has now been implemented in workflow files. This checkpoint supersedes the earlier statements in this document that implementation had not started or that the manual build was the first implementation priority.

### Live branch heads after implementation

| Branch | HEAD | Change |
|---|---|---|
| `main` | `3d5e305064c51bb85b8eee1045733daa54b3e393` | Production release workflow replaced; manual dispatcher added |
| `feature-validation` | `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad` | Runtime source unchanged |
| `tests-and-docs` | `0722a4256db49c3ff01e3894c3950bc27f809ae6` | Shared reusable ARM64 packaging workflow added |

### Implemented workflow structure

- `tests-and-docs/.github/workflows/package-arm64.yml`: shared `workflow_call` implementation. It checks out the selected runtime source, checks out and records the authoritative `tests-and-docs` revision, validates version metadata, compiles and runs the authoritative tests, builds the ARM64 executable, validates the install bundle and extracted archive, creates/verifies SHA-256, writes `build-manifest.json`, and uploads the package artifact.
- `main/.github/workflows/release-arm64.yml`: official release workflow. Its only trigger is `release.published`, covering both pre-releases and normal releases. It verifies the exact release tag commit is contained in `main`, invokes the shared package workflow once, and passes that same-run artifact to the publisher. Only the publisher job has `contents: write`.
- `main/.github/workflows/test-build-arm64.yml`: thin manual dispatcher, defaulting to `feature-validation`. It calls the same package workflow with main-ancestry rejection enabled and read-only permissions. It has no release upload or registry publishing behavior.

**GitHub dispatch constraint:** GitHub requires a `workflow_dispatch` workflow file to exist on the repository's default branch. Therefore the manual entry point is a thin dispatcher on `main`; it does not build the `main` runtime. Its default and intended source remains `feature-validation`, and the shared workflow rejects any selected commit already contained in `main`.

### Release publishing safety

- Release assets are the ARM64 archive and its `.sha256` sidecar. The build manifest remains in the Actions artifact, not the public Release.
- The publisher verifies the local checksum before upload.
- If an asset already exists, it downloads and compares it byte-for-byte. Identical assets are preserved; differing assets cause a safe failure.
- Missing assets are uploaded without `--clobber`.
- Both assets are downloaded again after publication and compared with the same-run package; the checksum is re-verified.
- The publisher never rebuilds the package.
- No Docker publishing was added; no image/registry contract was established.

### Not yet validated / not changed

- No workflow dispatch or ARM64 package build has been run as part of this implementation.
- No production release workflow has been dispatched or triggered; no tag or release was created or modified.
- v0.3.0 and its assets were left untouched.
- The legacy `feature-validation/.github/workflows/test-build-arm64.yml` and `tests-and-docs/.github/workflows/build-test-bundle.yml` remain in place pending replacement validation and separate cleanup approval. `tests-and-docs/.github/workflows/tests.yml` remains authoritative and unchanged.
- Workflow behavior, runner compatibility, cross-branch reusable-workflow invocation, and publisher idempotency still require validation. Do not describe these as passed until run evidence exists.

### Next steps

1. Review the three new/replaced workflow files and validate their YAML/Actions semantics.
2. Run the ordinary test-only CI on the updated `tests-and-docs` head; keep that evidence distinct from ARM64 packaging.
3. After explicit approval, run the manual ARM64 development workflow against its default `feature-validation` source and inspect the artifact/manifest/checksum. This is the first end-to-end package validation and does not publish a Release.
4. Fix any issues found and rerun the manual build as needed.
5. Validate the production release path without publishing a real release where possible. A true end-to-end publish validation requires a separately approved test release/tag; do not use or modify v0.3.0 for testing.
6. Only after replacement paths are proven, request approval to remove the two legacy duplicate packaging workflows.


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

## Authoritative release-workflow reconciliation — 16 December 2026

This section supersedes earlier workflow descriptions and pending-validation checklists in this document. The current implementation and run evidence below are authoritative.

### Workflow inventory and disposition

| Branch | Workflow | Actual responsibility | Disposition |
|---|---|---|---|
| `main` | `.github/workflows/release-arm64.yml` — Official ARM64 Release | Published-release validation, reusable package call, same-run artifact publication | **KEEP** |
| `main` | `.github/workflows/test-build-arm64.yml` — Manual ARM64 Development Build | Manual development-build entry point; defaults `source_ref` to `feature-validation`; artifact only | **KEEP** |
| `tests-and-docs` | `.github/workflows/package-arm64.yml` — Package Symphony VP ARM64 | Shared tests, ARM64 packaging, archive/checksum/manifest validation and artifact upload | **KEEP** |
| `tests-and-docs` | `.github/workflows/tests.yml` — Tests | Authoritative test-only CI on pushes, pull requests and manual dispatch | **KEEP** |
| `feature-validation` | `.github/workflows/test-build-arm64.yml` — Build ARM64 Test Package | Legacy standalone manual ARM64 package workflow | **RETAIN TEMPORARILY; REDUNDANT CANDIDATE** |
| `tests-and-docs` | `.github/workflows/build-test-bundle.yml` — Build ARM64 Test Bundle | Legacy standalone manual test-and-package workflow | **RETAIN TEMPORARILY; REDUNDANT CANDIDATE** |

No workflow was deleted, disabled, or modified as part of this review. The four current workflows form the intended architecture. Keep `tests.yml`; it is not replaced by the ARM64 package workflow.

The two legacy workflows are manual-only and do not publish GitHub Releases or Docker images. They overlap with the new development package path and can create confusingly different artifacts, but they do not share the official release trigger. Retain them until the replacement paths have adequate real-world validation and cleanup is separately approved.

### Manual development build — correct GitHub UI selections

1. Open **Actions → Manual ARM64 Development Build**.
2. In **Use workflow from**, select **`main`**. This chooses the branch containing the dispatcher workflow definition.
3. Leave the `source_ref` input at its default, **`feature-validation`**, unless a different development branch or commit is intentionally required.
4. Run the workflow only after explicit approval for the ARM64 build.

These are two different selectors. The workflow branch selector must be `main` because GitHub exposes `workflow_dispatch` using the workflow on the default branch. The `source_ref` input selects the runtime code to build and defaults to `feature-validation`. Selecting `feature-validation` in **Use workflow from** instead invokes the legacy workflow on that branch; it does not select the runtime source for the new dispatcher.

The dispatcher invokes `package-arm64.yml` from `tests-and-docs`. The reusable workflow checks out the selected runtime source, rejects a source commit already contained in `main`, checks out the authoritative tests from `tests-and-docs`, compiles and runs them, builds the ARM64 executable, validates the install bundle and extracted archive, creates the SHA-256 sidecar and build manifest, and uploads one source-qualified Actions artifact. It does not publish a Release, attach release assets, or publish Docker images.

### Official release publishing

The official workflow is on `main` and is triggered only by `release.published` (including prereleases). It checks that the published tag resolves to the checked-out commit and that the commit is contained in `main`. It calls the reusable package workflow once with the exact tag, which also validates tag/version consistency.

The publisher downloads the exact artifact produced by that same workflow run; it does not rebuild. It verifies the local checksum, preserves existing byte-identical release assets, fails rather than overwriting conflicting assets, uploads only missing archive/checksum assets without clobbering, then downloads both release assets again and compares them with the same-run files and rechecks the checksum. The manifest remains in the Actions artifact and is not attached to the public Release. Only the publisher has `contents: write`; build/package jobs are read-only.

A failed publication can leave an already-published Release without its package assets. Do not use or modify v0.3.0 to test publication. Any real release/tag/publish test requires separate explicit approval.

### First successful execution of the redesigned manual path

Manual ARM64 Development Build run [#49890471466](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49890471466) succeeded. This was dispatched from `main`, with `source_ref=feature-validation`, and exercised the new dispatcher and shared reusable workflow.

- Runtime source SHA: `4c1040bcf1d3ba6cad4ec38262dabcc3824963ad`.
- Reusable workflow: `tests-and-docs/.github/workflows/package-arm64.yml` at `c00c3aa610b684216ea1ba9ebe6b62117c34dd94`.
- Authoritative test-suite checkout: `tests-and-docs` at `c00c3aa610b684216ea1ba9ebe6b62117c34dd94`.
- Compilation succeeded and all **111 unit tests passed**.
- The produced executable was verified as ELF 64-bit LSB, ARM aarch64.
- The install bundle and extracted archive checks passed; the SHA-256 sidecar verified.
- Actions artifact: [`symphonyvp-dev-49890471466-1-feature-validation-4c1040bc`](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49890471466).
- Archive: `intg-symphonyvp-0.3.0-arm64.tar.gz`.
- Archive SHA-256: `7e3074e5f38519d9e04190d20ea84f1f8bf5025f625807f81118bb784e9461bc`.
- Artifact contents: archive, `.sha256` sidecar, and `build-manifest.json`.

This run validates the new manual dispatcher, cross-branch reusable workflow invocation, authoritative test checkout, ARM64 package creation, manifest upload, and source-qualified artifact naming. It is not release-publisher validation.

### Job-summary correction

The first successful run exposed shell command substitution caused by literal backticks in six summary `echo` statements. The correction is committed on `tests-and-docs` as `79c2f3fc874f2ae6efb8d41fc60c773e6d17d175` (`fix(ci): prevent shell substitution in build summary`). It removes the shell-interpreted backticks. This cosmetic correction has **not** yet been validated in a subsequent run; validate it during the next meaningful development build rather than dispatching a build solely for this change.

### Remaining validation and cleanup gates

- [x] Static review of the new release, manual dispatcher and reusable package workflow.
- [x] Successful execution of the redesigned manual workflow from `main`, with `feature-validation` as source.
- [x] 111 unit tests, ARM64 executable, archive, checksum and manifest validated in run #49890471466.
- [ ] Validate the six-line job-summary correction in commit `79c2f3f` during the next meaningful development build.
- [ ] Validate official release publication end-to-end using a separately approved test release/tag; do not touch v0.3.0.
- [ ] Obtain separate approval before deleting either legacy packaging workflow.
- [ ] Preserve `tests.yml` and the shared package workflow.

No workflow cleanup, branch merge, tag, release modification, official release dispatch, or additional manual build was performed during this documentation reconciliation. No Docker publishing was introduced.


## Additional static finding — release workflow job summaries

The source review also found six literal-backtick shell substitutions in `main/.github/workflows/release-arm64.yml`: three summary `echo` statements in the release-validation job and three in the publisher's success summary. They have the same cosmetic failure mode as the six statements corrected in the reusable package workflow: Bash attempts command substitution, emits command-not-found diagnostics, and can produce malformed job-summary text even though the enclosing block may still return success.

This is not a package/publish integrity defect, and no workflow file was changed during this audit. Before the first approved official release-publisher run, remove the shell-interpreted backticks from those six summary statements (or use a safely quoted formatting method), then verify the resulting summaries during the first meaningful approved release run. Do not dispatch a release workflow solely to test this cosmetic correction.


## Legacy workflow behavior — audit detail

The two retained legacy workflows have different source-selection and artifact behavior, which is why dispatching them can be mistaken for validating the replacement:

- `feature-validation/.github/workflows/test-build-arm64.yml` is named **Build ARM64 Test Package**. It is `workflow_dispatch` only, has no source-ref input, checks out the commit selected by the workflow run's branch/ref (`github.sha`), checks out tests from `tests-and-docs`, and builds the ARM64 bundle. It uploads the archive and SHA-256 sidecar as `symphonyvp-test-${{ github.run_number }}`; it does not upload `build-manifest.json` or use the new source-qualified artifact name. Run #49887767648 exercised this legacy workflow, not the redesigned dispatcher.
- `tests-and-docs/.github/workflows/build-test-bundle.yml` is named **Build ARM64 Test Bundle**. It is also `workflow_dispatch` only and has no source-ref input. It tests and builds the runtime checked out from the selected workflow ref (normally `tests-and-docs`), then uploads a static-name `symphonyvp-test` archive only. It does not create the new manifest/checksum artifact set or publish a Release.

Neither legacy workflow has an automatic push or release trigger. The old feature-validation workflow's use of `github.sha` means selecting `feature-validation` in GitHub's **Use workflow from** selector executes that legacy implementation. The new manual dispatcher must instead be selected from `main`, with the desired runtime branch/commit entered separately in `source_ref`.

### Trigger overlap assessment

- `release-arm64.yml`: `release.published` only; no tag-push or manual trigger.
- `test-build-arm64.yml` on `main`: `workflow_dispatch` only.
- `package-arm64.yml`: `workflow_call` only; not independently dispatchable.
- `tests.yml`: push to `dev/**`, `feature/**`, `exploration/**`, or `tests-and-docs`; all pull requests; and manual dispatch.
- Both legacy package workflows: `workflow_dispatch` only.

There is no automatic release/build trigger collision. The main operational hazard is manual selection of the wrong branch/workflow, plus multiple legacy artifact formats that can obscure which implementation ran. The old workflows should remain until replacement confidence is sufficient, then be removed only with separate approval.


## Release workflow summary quoting fix — 16 December 2026

The six shell-interpreted backtick substitutions identified above have now been corrected in `main/.github/workflows/release-arm64.yml`.

- Commit: [`b967f4633dff6ad55da13f219432814045204dc7`](https://github.com/joemacjr92/uc-intg-symphonyvp/commit/b967f4633dff6ad55da13f219432814045204dc7).
- Exactly three validation-summary statements and three publisher-success-summary statements now escape literal backticks, so Bash prints Markdown code formatting rather than attempting command substitution.
- The change is limited to those six summary lines; release triggers, tag/main validation, package invocation, artifact handling, permissions, and publishing behavior are unchanged.
- The corrected workflow was fetched again from `main` and its commit diff verified. No workflow was dispatched and no release/tag/assets were touched.
- The formatting fix remains runtime-unvalidated until the next approved, meaningful release-publisher execution. Do not trigger a release solely to test summary presentation.

**Current remaining gates:** review publisher retry/failure behavior; design a separately approved publisher validation that does not touch v0.3.0; retain both legacy package workflows until replacement confidence is sufficient and cleanup is separately approved. Keep `tests.yml`.


## Publisher failure reporting and reproducible retries — 16 December 2026

The official release path now has a dedicated `failure-summary` job. It uses `always()` and reports the result of tag validation, package/tests, and publication. It therefore runs when validation or packaging fails and the publisher is skipped, as well as when publication itself fails. The summary points to the first failed job and gives stage-specific retry guidance.

The reusable ARM64 package workflow and authoritative test suite are now pinned to immutable `tests-and-docs` commit `8432697e161be1c1eb64b5474695ebf492ac8295` in both the official release workflow and the manual development dispatcher. The package manifest records both `package_workflow_ref` and `test_suite_ref`, plus the resolved test-suite SHA. This prevents a later branch update from silently changing the package workflow or tests used by a retry.

**When updating the shared package workflow:** first commit the updated workflow and authoritative tests to `tests-and-docs`; then update both callers on `main` to reference that new immutable commit SHA, passing the same SHA as `tests_ref` and `package_workflow_ref`. Do not update only one caller or leave either caller on the moving branch name.

**Retry policy:**
- Publisher-only failure: use GitHub Actions **Re-run failed jobs**. This reruns the failed publisher job while retaining the successful same-run package artifact.
- Validation or package/tests failure: correct the cause, then use **Re-run all jobs**. The pinned reusable workflow and test revision make the packaging inputs reproducible.
- Existing release asset with different bytes: stop and investigate. The publisher deliberately refuses to overwrite it.
- Partial upload or final verification failure: inspect the publisher logs and retry the failed publisher job when the package job succeeded. Existing byte-identical assets are preserved; missing assets can be uploaded without clobbering.

No release workflow was dispatched as part of this change. The existing `v0.3.0` pre-release and its assets remain untouched.

## v0.3.1 publisher test release preparation — 16 December 2026

Prepared the repository for an end-to-end official publisher test using a separate **v0.3.1 pre-release**. The release source is the current `main` commit:

`1e78b563f863ff776b3f23416117965edb4814c9`

Both release version sources on that commit agree:
- `driver.json`: `0.3.1`
- `pyproject.toml`: `0.3.1`

The tag and GitHub Release `v0.3.1` were confirmed absent when preparation was completed. Create the tag against the exact source commit above, create a GitHub pre-release named **Symphony VP Integration v0.3.1**, and publish it to trigger the existing `release.published` workflow. The workflow intentionally handles pre-releases.

Expected publisher assets:
- `intg-symphonyvp-0.3.1-arm64.tar.gz`
- `intg-symphonyvp-0.3.1-arm64.tar.gz.sha256`

After publishing, verify tag validation, pinned package workflow and test suite, ARM64 executable and archive validation, asset upload, and final downloaded-asset byte comparison/checksum. Inspect the generated build manifest for source SHA, package workflow ref, test-suite ref/SHA, builder image, archive name, and SHA-256.

The GitHub integration available during preparation is read-only for tag and release creation, so the tag/pre-release still needs to be created and published in GitHub. Do not point the tag at a later `main` commit; the version bump commit above is the prepared release source. No v0.3.0 asset or tag was modified.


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
