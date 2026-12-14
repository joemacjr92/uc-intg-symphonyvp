# Symphony VP Integration 0.1.0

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
