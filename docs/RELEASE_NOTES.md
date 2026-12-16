# Symphony VP Integration v0.3.0

**Release date:** Pending publication  
**Status:** Release preparation; not tagged or published.  
**Release scope:** Native Symphony VP Dashboard overlay commands.

## Highlights

- Adds `DASHBOARD_OPEN` and `DASHBOARD_CLOSE` to the existing first-class OSD Remote's simple-command inventory.
- `DASHBOARD_OPEN` calls `POST /api/menu/open` with `{"page":"dashboard"}`; `DASHBOARD_CLOSE` calls `POST /api/menu/close`.
- Commands can be invoked directly or assigned to Activities. They are not extra visible OSD page controls.
- Reuses the existing OSD Remote and shared device/API layer; no new Remote entity, Button entity, or OSD state sensor.
- Preserves the existing nine OSD commands, two-page layout, physical button mappings, and Activity behavior.
- These commands control Symphony VP's native on-screen Dashboard overlay; they are distinct from the integration's embedded read-only Live Dashboard Web View.

## Validation status before release

- **Integration unit tests:** 111 tests passed in fresh Tests workflow #486 (run ID `49877544968`) for the updated `tests-and-docs` commit `4321d75d055eed41468fdaf140a80dcc3bb667ed`; compilation also passed.
- **UC Simulator:** 60 tests passed for the two-Remote regression; the user confirmed both registered test devices exposed working Dashboard commands.
- **Physical Remote/live Symphony VP:** `DASHBOARD_OPEN` and `DASHBOARD_CLOSE` have not yet been recorded as physically validated.
- **ARM64 package:** A package containing the v0.3.0 runtime has not yet been built or installed.
- **Release:** No v0.3.0 tag or GitHub Release has been created.

## Release gate

Do not publish until the exact `main` promotion commit, authoritative CI result, package build, and agreed physical-validation decision are recorded. Tagging and GitHub Release publication require the user's explicit approval.

---
# Symphony VP Integration v0.2.0

**Release date:** 15 December 2026  
**Status:** Published GitHub Release; ARM64 package and checksum assets attached.  
**Source commit:** `ca7649dde979bbf155d84f3103afe02e88f8d3a4`  
**Tag:** `v0.2.0`

## Highlights

### Native OSD Remote

Adds a first-class Symphony VP OSD Remote entity for controlling the processor's on-screen menu directly from the Unfolded Circle Remote.

- Nine commands: MENU_OPEN, MENU_CLOSE, MENU, UP, DOWN, LEFT, RIGHT, OK and BACK.
- MENU performs a guarded state read followed by an explicit open or close action.
- Remote 3 physical mapping uses the dedicated MENU button, BACK and the D-pad (including center/OK).
- Commands are available to direct Remote interaction and Activity command bindings.
- No OSD state sensor or separate temporary Menu Button entity is added.

### Two-page Remote interface

The OSD Remote uses two 4×6 pages:

**Page 1 — OSD**
- BACK and MENU icon controls at the top.
- Directional navigation pad and dedicated OK control.

**Page 2 — Menu Controls**
- Large OPEN and CLOSE controls for explicit menu actions.

All nine command bindings remain represented. The two-page layout and command bindings were validated on the physical Remote.

### Reliability and existing functionality

- Improved OSD Remote initialization and state synchronization.
- Retains 31 native sensors, schema-driven profile and processor controls, Compare (30 s), and the read-only Live Dashboard.
- Retains connection recovery and persisted schema cache.

## Validation

- **Automated tests:** 106 tests passed in the Tests workflow on `tests-and-docs` commit `7a9e6e5da2f59f66d2dc840a4f3ae69dc15caa13`.
- **Simulator:** Remote entity and command-path validation passed.
- **Physical Remote:** The user installed a build containing this code and confirmed the Remote entity, controls and command operation work on the actual Remote.
- **ARM64 package:** Release workflow #9 successfully built `intg-symphonyvp-0.2.0-arm64.tar.gz`.
- **Package validation:** Archive layout and extraction checks passed; SHA-256 generation and verification passed.

Package checksum:

`918862222aebdd42f13bba0f24512942d497972048f4d2ddb318b2c4656bdec4`

The ARM64 package build and validation succeeded. The archive and `.sha256` sidecar were subsequently attached to the published GitHub Release. GitHub reports the archive asset SHA-256 digest shown above.

## Installation

After publication, download `intg-symphonyvp-0.2.0-arm64.tar.gz` from the GitHub Release assets and install it through the Unfolded Circle Remote Web Configurator.

---
# Symphony VP Integration v0.1.1

**Published:** 14 December 2026  
**Release:** https://github.com/joemacjr92/uc-intg-symphonyvp/releases/tag/v0.1.1  
**Source commit:** `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`

Corrective release for the Symphony VP integration for Unfolded Circle Remote 2 and Remote 3. This release aligns Display Peak with the device schema and includes the Compare start/stop toggle and connection/disconnection lifecycle fixes.

## Features

- 31 native sensors for input/output signals, processing state, engine telemetry, picture geometry, and audio/timing information.
- Active Profile selection with synchronization of changes made directly through Symphony VP.
- Schema-driven profile tuning and processor controls. Display Peak uses the device-provided **20–4000 nits** range with **one-nit** steps.
- Compare (30 s) as a fixed-label button that toggles Symphony VP's temporary processing bypass: press to start, press again to stop early; automatic expiry remains controlled by the processor.
- Read-only Live Dashboard with compression-curve and source-versus-screen views.
- Offline startup using the persisted schema cache, automatic connection recovery, and serialized disconnect against an in-progress initial connection.
- Configurable Symphony VP HTTP API port (default 80) and embedded dashboard HTTP port.

## Requirements

- Unfolded Circle Remote 2 or Remote 3.
- Core API 0.22.0 or newer.
- Symphony VP with HTTP API version 1 enabled.
- Network connectivity between the Remote/integration host and Symphony VP.

## Installation

1. Download `intg-symphonyvp-0.1.1-arm64.tar.gz` from the [v0.1.1 GitHub Release](https://github.com/joemacjr92/uc-intg-symphonyvp/releases/tag/v0.1.1).
2. Optionally download `intg-symphonyvp-0.1.1-arm64.tar.gz.sha256` to verify the package.
3. Open the Remote Web Configurator.
4. Navigate to **Settings → Integrations → Add Integration** and install the downloaded package.
5. Configure the Symphony VP hostname/IP address and HTTP API port.

## Known limitations and validation boundaries

- The Live Dashboard is read-only; profile and processor changes use native Remote controls.
- Dashboard telemetry is held in memory and is not persisted across integration restarts. On offline startup, the dashboard can initially be empty until telemetry is received.
- The integration expects Symphony VP HTTP API version 1.
- Unit tests and package validation do not substitute for live-device or physical Remote validation. Verify device-specific behavior in the target environment.

## Release validation

- Release ARM64 Package workflow #6 (run ID `49425687673`) passed on exact release source commit `e10d5b1fd1e0946b40a4d0ca2293b7c1a45d56f2`.
- Compilation and unit tests passed in the release workflow.
- ARM64 executable build and Unfolded Circle Remote bundle validation passed.
- Archive layout validation and SHA-256 generation passed.
- Both the ARM64 archive and its `.sha256` checksum are attached to the published GitHub Release.
- The current development test/docs head separately passed Tests workflow #330 (83 tests) on `b9589097382d06e3ecfe13bad3291f6f4beda349`; this is not the release source SHA.

## License

Mozilla Public License 2.0 (MPL-2.0). See the repository `LICENSE` file.

---

## Historical release notes — v0.1.0

The following text is retained as the original v0.1.0 release record. Its Display Peak and Compare descriptions were superseded by v0.1.1.

First public release of the Symphony VP integration for Unfolded Circle Remote 2 and Remote 3.

## Features

- 31 native sensors for input/output signals, processing state, engine telemetry, picture geometry, and audio/timing information.
- Active Profile selection with synchronization of changes made directly through Symphony VP.
- Profile tuning controls, including Display Peak as a Number entity with a 0–10,000 nit range and one-nit increments.
- Processor controls for processing mode and look-ahead settings.
- Compare (30 s), which starts Symphony VP's temporary 30-second processing bypass.
- Read-only Live Dashboard with compression-curve and source-versus-screen views.
- Offline startup using the persisted schema cache, with automatic connection recovery.
- Configurable Symphony VP HTTP API port (default 80).
- Configurable embedded dashboard HTTP port.

## Requirements

- Unfolded Circle Remote 2 or Remote 3.
- Core API 0.22.0 or newer.
- Symphony VP with HTTP API version 1 enabled.
- Network connectivity between the Remote/integration host and Symphony VP.

## Installation

1. Download the ARM64 integration package from the GitHub Release assets.
2. Open the Remote Web Configurator.
3. Navigate to **Settings → Integrations → Add Integration** and install the downloaded package.
4. Configure the Symphony VP hostname/IP address and HTTP API port.

## Known limitations

- Compare currently starts a 30-second processing bypass. Early termination/toggle behavior is not exposed by this release.
- The Live Dashboard is read-only.
- Dashboard telemetry is held in memory and is not persisted across integration restarts. On offline startup, the dashboard can initially be empty until telemetry is received.
- The integration expects Symphony VP HTTP API version 1.
- The integration's HTTP API connection follows Symphony VP's API security model. Keep the processor API and Remote on a trusted network.

## Validation notes

The 0.1.0 release candidate passed all 75 automated tests and compilation on the exact `main` release-candidate commit. The manual ARM64 package build, Remote bundle/archive validation, checksum generation, and physical Remote package lifecycle validation also passed.

The manual ARM64 workflow artifact is not a published GitHub Release asset. A tag-triggered build and published Release are separate release events.

## License

Mozilla Public License 2.0 (MPL-2.0). See the repository `LICENSE` file.
