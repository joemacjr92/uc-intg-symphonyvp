# Symphony VP Integration — Project Reference

**Repository:** [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)  
**Documentation home:** `tests-and-docs` branch, `docs/`  
**Current release:** [v0.2.0](https://github.com/joemacjr92/uc-intg-symphonyvp/releases/tag/v0.2.0)  
**Reference last updated:** 15 December 2026

This is the concise, current project overview for future ChatGPT development sessions. It is a navigation document, not a replacement for the detailed handoff, decision record, API investigation, or test plan. Recheck live GitHub state before acting; branch SHAs and workflow results can change.

## 1. Project purpose

The integration connects Symphony VP to Unfolded Circle Remote 2/3. It provides:

- Live native sensors for input, output, processing, engine and audio information.
- Native profile selection and curated schema-driven tuning/processor controls.
- A Compare action.
- A live Web View dashboard for monitoring Symphony VP tone-mapping behavior.
- A first-class native OSD Remote for menu navigation.

The public README is the user-facing feature and installation guide. Keep engineering details and development history in `docs/`.

## 2. Branch ownership — strict

| Branch | Role | Content policy |
|---|---|---|
| `main` | Release-ready runtime | Production runtime only; do not add tests or engineering project documents. |
| `feature-validation` | Active runtime development and validation | Runtime implementation changes only. |
| `tests-and-docs` | Authoritative engineering branch | Tests, CI, engineering documentation, and a byte-identical mirror of runtime files. |

Rules:

1. All project reference documents, handoffs, decision records, test plans and engineering documentation belong on **`tests-and-docs` only**.
2. Runtime implementation changes are made on `feature-validation` and mirrored byte-for-byte to `tests-and-docs`.
3. Tests and test workflows live only on `tests-and-docs`.
4. Do not merge `tests-and-docs` wholesale into a runtime branch. Branch histories are intentionally divergent.
5. Keep `main` release-ready. Promote runtime changes through the established review/release process.
6. GitHub is authoritative ("remote is king"). Do not assume the local Windows checkout is current or clean.
7. Do not merge to `main`, create or move tags, publish releases, force-push, reset/rebase branches, delete branches, or manually dispatch the ARM64 release workflow without the user's explicit approval.

## 3. Current release and validation baseline

### v0.2.0

- Published GitHub Release: [v0.2.0](https://github.com/joemacjr92/uc-intg-symphonyvp/releases/tag/v0.2.0).
- Tag `v0.2.0` points to `ca7649dde979bbf155d84f3103afe02e88f8d3a4` (the release commit on `main`).
- ARM64 release workflow #11 succeeded and the release archive is attached.
- The user confirmed that the build was installed and tested successfully on the physical Remote.
- The release also has a `.sha256` sidecar asset; its embedded checksum was not independently retrieved/verified in the release audit. Do not quote a checksum unless verified.

### Evidence categories — keep separate

- Automated unit tests and compilation.
- Simulator command/UI validation.
- Physical Unfolded Circle Remote validation.
- Live Symphony VP API/device validation.
- ARM64 package build and installation.
- Published release state.

The current handoff records Tests workflow #462 passing 106 tests on commit `799dc84dd8257a52b8f3f6c6ba54733c0eb10180`; that run predates subsequent documentation-only commits. Check the latest Tests workflow and exact tested SHA before implementation work.

## 4. Runtime feature overview

### Sensors and controls

- The README documents 31 native sensors.
- Profile selection and curated tuning/processor controls are schema-driven where appropriate.
- Compare is a momentary Button action with a 30-second comparison behavior; it is not a persistent switch.
- Display Peak is a numeric control constrained by the Symphony schema to 20–4000 nits. Do not reintroduce the obsolete 0–10,000 range.
- The embedded Web View server defaults to port 9990; its port is configurable. Web View failure should not prevent native integration startup.

Consult the live README, source and `docs/DECISIONS.md` for exact entity names, IDs, schemas and current behavior rather than duplicating those details here.

### API and lifecycle architecture

- The integration uses Symphony VP's HTTP API and shared per-device API client/session.
- `/api/live` is the live telemetry SSE source.
- Settings synchronization is separate from high-rate telemetry; the integration refreshes settings periodically so external profile/settings changes are reflected.
- Per-device synchronization protects control writes and refresh operations.
- Device recovery, connection lifecycle, dashboard routing and cleanup have regression coverage.

Do not add another long-lived connection, poller, worker or state sensor without a demonstrated need and an approved design.

## 5. Native OSD Remote — released behavior

There is exactly one first-class **OSD Remote** entity. Its nine simple commands are:

- `MENU_OPEN`, `MENU_CLOSE`
- `UP`, `DOWN`, `LEFT`, `RIGHT`
- `OK`, `BACK`
- `MENU` — guarded integration-level toggle: read fresh `GET /api/menu` state, validate it, then call explicit open or close. It is not a blind toggle/retry.

The Remote has two 4×6 UI pages:

1. **OSD:** BACK and MENU at the top, with an icon-based directional cross and larger OK center.
2. **Menu Controls:** explicit OPEN and CLOSE controls.

Remote 3 default physical mapping:

- `MENU` → OSD `MENU` toggle.
- `BACK` → `BACK`.
- D-pad directions → corresponding navigation commands.
- D-pad center → `OK`.
- `HOME` is intentionally unmapped.

The user's existing Movie Activity/Kodi physical-button assignments are not taken over. The user confirmed the physical Remote buttons and the simulator Remote behavior. There is no OSD state sensor, no temporary Menu Button entity, and no duplicate OSD entity. Treat the layout and command inventory as accepted/released; do not reopen them without new evidence and user agreement.

## 6. Current next task

The current handoff identifies the next task as **read-only investigation/documentation of additional Symphony VP OSD capabilities**, not implementation.

The source/API investigation is recorded in `docs/NATIVE_OSD_MENU.md`. It inspected Symphony VP source snapshot `611eb8ab48955f11423283851b28914b88e4e5f1` and found:

- The built-in menu key API exposes exactly `up`, `down`, `left`, `right`, `ok`, `back`, and `menu`; the current integration already covers the supported navigation behavior.
- There is no API identified for arbitrary built-in menu page selection, selecting/focusing a built-in row by ID, or directly setting a built-in menu option/value.
- The API supports controller-owned menu pages, but that is a separate feature involving page publication, ownership leases, event long-polling, acknowledgements and recovery. It is not a simple additional Remote command.
- `GET /api/events` is JSON long-polling, not SSE. It is distinct from the existing `/api/live` stream.
- A separate OSD text-overlay subsystem exists. It is for displaying messages in configured areas, not navigating built-in menu pages.
- The processor schema exposes `osd_timeout` as a setting, not a Remote navigation command.

A direct Info/status screen was a key investigation question. Do not infer a direct Info command from the existence of an on-screen page or internal UI behavior. The documented API inventory does not establish a supported direct Info-screen endpoint. Any new capability requires exact source/API evidence and, where needed, live-device verification.

Before implementation:

1. Read the current `docs/HANDOFF.md`, `docs/NATIVE_OSD_MENU.md`, `docs/DECISIONS.md` and `docs/TESTING.md`.
2. Recheck live branch heads and the latest CI result.
3. Separate documented API support, source-code observations and live-device observations.
4. Record candidate command behavior, schema, state requirements, failure/retry semantics, version constraints and usefulness.
5. Present findings and a proposed scope to the user for approval.

Keep the existing nine commands and released behavior unchanged during investigation. Do not add speculative commands, OSD page scraping, an OSD state sensor, or an events worker by default. Do not modify the external Symphony VP project unless explicitly authorized.

## 7. Essential project documents

All engineering documents are maintained on `tests-and-docs`:

- [Current handoff](HANDOFF.md) — authoritative status, live branch checkpoint, release state, validation evidence and next task. Read this first.
- [Native OSD menu investigation](NATIVE_OSD_MENU.md) — API capability inventory, source evidence and candidate assessment.
- [Decision record](DECISIONS.md) — accepted design decisions and superseded historical decisions.
- [Testing and validation plan](TESTING.md) — test ownership, evidence categories, validation and historical engineering record.
- [README](../README.md) — public-facing installation, configuration and feature documentation.

Historical notes in the handoff and decision record are retained for chronology. Prefer their explicitly marked current/authoritative sections when older entries conflict.

## 8. Standard startup prompt for a new development chat

> We are continuing development of my Unfolded Circle Symphony VP integration: https://github.com/joemacjr92/uc-intg-symphonyvp.
>
> First read `docs/PROJECT_REFERENCE.md`, `docs/HANDOFF.md`, `docs/NATIVE_OSD_MENU.md`, `docs/DECISIONS.md` and `docs/TESTING.md` from the **tests-and-docs** branch. Recheck live GitHub branch heads and the latest relevant CI run before making changes. GitHub is authoritative; do not assume my local checkout is current.
>
> Preserve the branch policy: runtime changes on `feature-validation`, byte-identical runtime mirror plus tests and all engineering documentation on `tests-and-docs`, and release-ready runtime only on `main`. Keep all project reference/handoff/decision/test documentation on `tests-and-docs` only.
>
> Do not merge to main, create/move tags, publish releases, force-push, reset/rebase branches, delete branches, or manually dispatch the ARM64 release workflow without my explicit approval. Keep implementation, automated tests, simulator, physical Remote, live Symphony VP and ARM64 package validation evidence distinct.
>
> The current released OSD Remote has one entity, nine commands, two 4×6 pages, and the accepted Remote 3 mapping documented in the project reference. Do not change this behavior without discussing the evidence and proposed scope first.
>
> Start by confirming the current repository state and the next task in the authoritative handoff. Do not begin implementation until the task and any required design are agreed.

---
*This document is a project navigation/reference snapshot. When it conflicts with current source, live GitHub state or a newer authoritative handoff, verify the discrepancy and update this document on `tests-and-docs`; do not silently treat this snapshot as live state.*
