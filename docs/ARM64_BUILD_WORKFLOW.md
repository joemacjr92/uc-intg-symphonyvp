# ARM64 build workflow provenance

The manual development build and official release build share the reusable
`.github/workflows/package-arm64.yml` workflow. They deliberately select three
independent inputs:

- **Runtime source** (`source_ref`): the branch, tag, or commit being packaged.
- **Authoritative tests** (`tests_ref`): always the moving `tests-and-docs`
  branch. The package workflow resolves this branch at run time and records its
  exact commit SHA as `test_suite_sha` in `build-manifest.json`.
- **Reusable workflow implementation** (`package_workflow_ref`): an immutable
  commit SHA pin identifying the version of the packaging workflow being run.

These references are not interchangeable. In particular, never set
`tests_ref` to `package_workflow_ref`. Doing so checks out an old workflow
commit as the test source and can cause tests for newer runtime features to be
missing.

## Required caller configuration

Both callers must pass:

```yaml
tests_ref: tests-and-docs
package_workflow_ref: <immutable commit SHA containing package-arm64.yml>
```

The reusable workflow enforces that `tests_ref` is exactly
`tests-and-docs` and fails before running tests or building if the input is
misconfigured. The resolved test commit SHA is written to the Actions summary
and build manifest for provenance.

When updating `package-arm64.yml` on `tests-and-docs`:

1. Validate the workflow change through the tests-and-docs CI workflow.
2. After that change is merged, update the immutable
   `package_workflow_ref` pin in both `release-arm64.yml` and
   `test-build-arm64.yml` on `main` to the same merged commit SHA.
3. Keep `tests_ref: tests-and-docs` in both callers.
4. Verify the run summary and build manifest show the resolved test-suite SHA
   from the intended branch before accepting any package.

The runtime source SHA, test-suite SHA, and packaging workflow SHA must remain
separately identifiable in every build.
