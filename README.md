# Symphony VP Integration for Unfolded Circle Remote 2/3

[![GitHub Release](https://img.shields.io/github/v/release/joemacjr92/uc-intg-symphonyvp?style=flat-square)](https://github.com/joemacjr92/uc-intg-symphonyvp/releases)
[![GitHub Issues](https://img.shields.io/github/issues/joemacjr92/uc-intg-symphonyvp?style=flat-square)](https://github.com/joemacjr92/uc-intg-symphonyvp/issues)

Monitor and control your [Symphony VP](https://github.com/alexscotti/symphonyvp) video processor directly from an Unfolded Circle Remote 2 or Remote 3.

The integration brings live input, output, processing, engine and audio information into the Remote. It also exposes profile and processor settings as native controls and includes a live Web View dashboard for monitoring Symphony's tone-mapping behavior.

## Features

### Live sensors

The integration exposes thirty-one sensors from Symphony VP's live status data.

| Sensor | Description |
|---|---|
| Input Present | Whether an input signal is present |
| Input Resolution | Incoming video resolution |
| Input Frame Rate | Incoming frame rate |
| Input EOTF | Input transfer function / HDR format information |
| Dolby Vision Input | Dolby Vision input state |
| Low Latency Dolby Vision | Low Latency Dolby Vision input state |
| Input Colour Format | Incoming video colour format |
| Input Bit Depth | Incoming signal bit depth |
| Input MaxCLL | Content maximum light level metadata, in nits |
| Input MaxFALL | Content maximum frame-average light level metadata, in nits |
| Mastering Display Peak | Mastering display maximum luminance metadata, in nits |
| Mastering Display Black | Mastering display minimum luminance metadata, in nits |
| Output Mode | Current output mode |
| Output Signal | Output signal format |
| Output Colorimetry | Output colourimetry information |
| Processing | Whether video processing is enabled |
| Engine Running | Tone-mapping engine state |
| Frame Peak | Peak brightness measured for the current frame, in nits |
| Smoothed Peak | Smoothed peak brightness, in nits |
| Average Brightness | Average frame brightness, in nits |
| Output Gamut | Active output gamut |
| Source Peak | Source peak brightness used by the engine, in nits |
| Look-ahead Delay | Engine look-ahead delay, in milliseconds |
| Missed Measurements | Number of missed engine measurements |
| Scene Cuts | Scene cuts detected by the engine |
| Detected Aspect Ratio | Detected picture aspect ratio |
| Picture Delay | Reported picture delay, in milliseconds |
| Audio Delay | Reported audio delay, in milliseconds |
| Audio State | Audio processing state |
| Audio Format | Audio kind or format |
| Audio Channels | Audio channel information |

Sensor values follow the current Symphony status. Values that are not present in the device response remain unknown rather than being replaced with assumed defaults. If the live connection is lost, the entities become unavailable and recover when the stream reconnects.

### Profile and processor controls

The integration creates native Remote controls from Symphony VP's settings schema.

**Profile controls**

- **Active Profile** — select the active Symphony profile.
- **Display Peak** — numeric control from 20 to 4,000 nits in one-nit increments, with slider and stepper interaction.
- **Curve, Mode and Output Mode** — select supported choices supplied by the schema.
- **Brightness, Dark Scene Boost and Fixed Source Peak** — expose the supported numeric or choice control defined by the device schema.

**Processor controls**

- Processing and supported look-ahead settings are exposed when present in the Symphony processor schema.

The integration intentionally exposes a curated set of everyday controls rather than every setting in the complete Symphony schema. Available controls, options, ranges and steps are derived from the connected processor. Settings with schema-defined dependencies are only available when their conditions are met.

Changes made through the Remote are sent to Symphony VP and the returned settings are used to update the entities.

### Compare

The native **Compare (30 s)** button toggles Symphony VP's temporary processing bypass. Press once to start the 30-second bypass; press again while it is active to stop it immediately. The bypass also expires automatically after 30 seconds and does not change the saved profile. The button keeps a fixed label; its action follows the processor's live Compare timer.

### Native OSD Remote

The integration provides one first-class **OSD Remote** entity for controlling Symphony VP's on-screen menu. It can be used directly from the Remote and its commands can be assigned to Activities.

The Remote has two 4×6 pages:

- **OSD:** BACK and MENU controls at the top, with a directional pad and dedicated OK control below.
- **Menu Controls:** a prominent **DASHBOARD** toggle above the explicit OPEN and CLOSE controls.

The OSD commands are **MENU_OPEN**, **MENU_CLOSE**, **UP**, **DOWN**, **LEFT**, **RIGHT**, **OK**, **BACK** and **MENU**. MENU performs a guarded toggle by reading the current menu state before issuing an explicit open or close. The Menu Controls page also provides **DASHBOARD_OPEN**, **DASHBOARD_CLOSE** and **DASHBOARD_TOGGLE**; the Dashboard toggle reads the current OSD page and closes the Dashboard if it is already open, otherwise opening the Dashboard overlay. Navigation commands are sent directly and do not automatically open the menu.

The default Remote 3 physical mapping uses the dedicated **MENU** button for the menu toggle, **BACK** for BACK, the D-pad for navigation and D-pad center for OK. HOME is not remapped. Activity-specific physical assignments remain configurable, so existing Movie Activity/Kodi button assignments are not taken over.

The integration registers exactly one OSD Remote entity. It does not add an OSD state sensor or a separate temporary Menu Button.

### Live Web View dashboard

The integration includes an embedded, read-only dashboard that opens as a Web View entity on the Remote.

The dashboard provides:

- A live **Compression Curve** view.
- A **Source vs. Screen** view.
- Current processing and signal metrics.
- Curve markers and live status information.

The dashboard receives updates from the integration's shared device state. It does not create a second connection to Symphony VP. The embedded Web View server is optional: if it cannot start, the native sensors and controls can still initialize.

The dashboard is read-only; picture adjustments are made using the native Remote controls.

## Symphony VP communication

The integration communicates with Symphony VP through its HTTP API. It retrieves device status, available profiles and supported settings, and sends control changes back to the processor.

Live telemetry is received through Symphony VP's Server-Sent Events (SSE) stream. The integration shares this live data between its native Remote sensors and the Web View dashboard, avoiding separate connections or repeated polling for each entity.

## Requirements and network access

- An Unfolded Circle Remote 2 or Remote 3 running Core API **0.22.0 or newer**.
- A Symphony VP processor with its HTTP API enabled.
- The Remote or integration host must be able to reach Symphony VP over the network.
- The processor's IP address or hostname.
- The Symphony VP HTTP API port (default **80**).

The Remote and processor do not need to be on the same subnet if network routing and firewall rules allow the connection. A DHCP reservation or static address for Symphony VP is recommended.

For an installation where the integration runs outside the Remote, the integration host must also be reachable by the Remote for the Web View dashboard. The embedded dashboard uses HTTP port **9990** by default; see [Web View network configuration](#web-view-network-configuration).

## Installation

### Install on the Remote

1. Open the [Symphony VP integration Releases page](https://github.com/joemacjr92/uc-intg-symphonyvp/releases).
2. Download the ARM64 integration package for the release you want to install.
3. Open the Remote's web interface at `http://<remote-ip>`.
4. Navigate to **Settings → Integrations → Add Integration**.
5. Upload the downloaded `.tar.gz` package.
6. After installation, add and configure **Symphony VP**.

Release packages will be attached to the GitHub Releases page when published.

### Run from source

The integration requires Python 3.11 or newer. Install the dependencies and start the integration using the Unfolded Circle integration runtime/development workflow:

```bash
python -m pip install -r requirements.txt
python -m intg_symphonyvp
```

The integration's configuration and connection lifecycle are managed by the Unfolded Circle integration framework. This source-run option is intended for development and testing, not as a substitute for installing a packaged Remote release.

## Configuration

### Add Symphony VP

1. Make sure the processor is powered on and connected to your network.
2. Find its IP address or hostname.
3. Confirm its HTTP API port. The default is **80**.
4. Install and start the integration.
5. In the Remote web configurator, open **Settings → Integrations** and add **Symphony VP**.
6. Enter the connection details:

   - **Device Name** — a friendly name used in the Remote's entity names.
   - **IP Address or Hostname** — the network address of the Symphony VP processor.
   - **HTTP Port** — the Symphony VP API port; defaults to **80**.

The integration tests the connection before saving the device configuration. If the connection test fails, check the address, port, network routing and firewall rules.

After setup, the integration loads the processor's status, schema and profiles, then creates the available sensors, profile controls, processor controls and Web View entity.

### Dashboard HTTP Port setup

The Symphony VP setup form includes **Dashboard HTTP Port** alongside the processor connection details. This configures the HTTP listening port for the integration's embedded dashboard; it is separate from the Symphony VP processor's own **HTTP Port**.

- Default: **9990**.
- Valid values: whole-number TCP ports from **1 to 65535**.
- The setting is shared by the integration, not configured separately for each Symphony VP device.
- The selected value is saved in the integration configuration and takes effect after the integration is restarted.
- The environment variable `UC_SYMPHONY_WEBVIEW_PORT`, when set, overrides the saved setup value. Otherwise, the saved value is used, falling back to 9990 when no valid saved setting is available.

The integration constructs the Web View URL automatically from its runtime network environment and the selected dashboard port. There is no Web View URL field in the setup form; users only configure the dashboard port when the default 9990 is unsuitable.

### Web View network configuration

The embedded dashboard server uses these environment variables:

| Variable | Default | Description |
|---|---:|---|
| `UC_SYMPHONY_WEBVIEW_PORT` | `9990` | HTTP port used by the embedded dashboard |
| `UC_SYMPHONY_WEBVIEW_BIND` | `0.0.0.0` | Address on which the dashboard server listens |

The integration selects the advertised Web View host automatically from its runtime network environment. Depending on that environment, it uses the integration interface, a route-derived address, or loopback. The URL is generated by the integration and is not a setup field. The Remote must be able to reach the selected host and dashboard port. If the embedded HTTP server fails to start, native integration entities remain available, but the Web View entity is not advertised.

**Security:** The dashboard is an unauthenticated, read-only HTTP service. Its device-specific URL is not authentication; anyone who can reach the listener and obtain or discover the URL can read the dashboard and its live telemetry. The stream contains the complete Symphony status snapshot held by the integration, including fields that may not be displayed in the page. The default bind address listens on all IPv4 interfaces, so keep it on a trusted network and do not port-forward it or expose it directly to the internet. Use the existing `UC_SYMPHONY_WEBVIEW_BIND` setting to restrict the listener to a specific interface when appropriate. Binding to `127.0.0.1` prevents a separate Remote from connecting unless a local proxy is provided. TLS alone does not add authentication.

## Using the integration

### Monitoring the processor

Use the sensors to monitor the incoming signal, output format, processing state, tone-mapping engine telemetry and audio information. The live status stream updates the entities as Symphony reports changes.

Frame Peak, Smoothed Peak and Average Brightness provide complementary views of the engine's current luminance measurements. Picture Delay and Audio Delay expose the timing values reported by the processor.

### Selecting profiles and adjusting settings

Use **Active Profile** to change the current profile. The profile tuning controls then reflect the selected profile's values and the options supported by the connected device.

Numeric controls use the range and step supplied by the Symphony schema. Display Peak uses a 20–4,000 nit range with one-nit steps and supports the Remote's slider and stepper. Select controls use the choices supplied by the processor. A control may become unavailable when its schema dependency is not satisfied or when the device is disconnected.

### Using Compare

Press **Compare (30 s)** to start Symphony's temporary processing bypass. Press it again while the bypass is active to stop it early. If the 30-second timer expires first, Symphony VP restores processing automatically. This is not a profile change; the button label remains fixed while its action follows the live Compare state.

### Opening the dashboard

Open the **Live Dashboard** Web View entity on the Remote. Use the dashboard's two views to inspect the compression curve or compare source and screen behavior alongside the current metrics.

The dashboard is read-only. Use the native Remote controls to change profiles and settings.

## Troubleshooting

### The integration cannot connect during setup

- Confirm Symphony VP is powered on and connected to the network.
- Check the IP address or hostname.
- Confirm the HTTP API port (default **80**).
- Verify that the Remote or integration host can reach the processor.
- Check routing and firewall rules between the Remote, integration host and processor.

### Sensors show unknown or unavailable

- **Unavailable** generally means the integration is disconnected from Symphony VP.
- **Unknown** means the connection is active but the relevant field is missing or not currently reported by the processor.
- Check the integration logs and the processor's API response.
- If the live stream has stopped, the integration attempts to reconnect and refresh settings.

### A profile or tune control is unavailable

Some controls depend on the active profile or other schema settings. The integration only exposes supported controls and respects the dependencies supplied by Symphony VP. Select a profile that provides the setting and check the current processor schema if the control remains unavailable.

### A setting change does not take effect

- Confirm the processor is connected.
- Check that the setting is available for the active profile.
- Confirm the value is within the range and step supplied by the schema.
- Check the integration logs for an API error.

### The Web View does not open

- Confirm the embedded Web View server started successfully in the integration log.
- Confirm the Remote can reach the dashboard host and port (default **9990**).
- If the integration runs on another host, check that the automatically selected integration-host address and dashboard port are reachable from the Remote.
- Check the integration host's network interface, routing and firewall/port-mapping rules. The Web View URL is generated automatically; there is no URL field in the setup form.

A Web View server startup problem does not prevent native sensors and controls from initializing.

## Support and community

- **GitHub Issues:** [Report a problem or request a feature](https://github.com/joemacjr92/uc-intg-symphonyvp/issues)
- **Source code and releases:** [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)
- **Unfolded Circle Community:** [Community forum](https://unfolded.community/)

When reporting an issue, include the integration version, Remote model/Core API version, installation method, Symphony VP API port, a description of what you were doing and relevant integration logs. Do not post passwords or private network credentials.

## Credits

- **Unfolded Circle** — Remote platform and integration API.
- **Symphony VP** — video processor and HTTP API.
- **Community testers** — validation and feedback.

## License

This project is distributed under the Mozilla Public License 2.0 (MPL-2.0). See [LICENSE](LICENSE) for the full license text. Source files are covered by MPL-2.0; third-party dependencies and separately identified components remain subject to their respective licenses.
