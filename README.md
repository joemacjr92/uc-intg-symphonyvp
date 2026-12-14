# Symphony VP — Unfolded Circle Integration

A native integration for monitoring and controlling [Symphony VP](https://github.com/alexscotti/symphonyvp) from an Unfolded Circle Remote 2 or Remote 3.

> **Development checkpoint (14 December 2026):** `main` remains unchanged at `bca18c93835ae10347004800aa4bdb09a85c8777`. P3 dashboard resilience and P4 setup/API validation are implemented on `feature-validation` and mirrored on `tests-and-docs`. P4 normalizes and validates hostname/IP input, supports IPv6 URL formatting, and requires API version 1 during setup. Tests #251 passed compilation and all 75 unit tests on exact source/test commit `031ae6b30ba97ad483e5daf6f3c83efb51e6f6d4`. ARM64 bundle, simulator, physical Remote, and live Symphony VP validation were not performed for P4. No release is approved.

## Current capabilities

### Native telemetry — 31 sensors

All sensor values come from the latest Symphony VP status snapshot and are refreshed through the shared `/api/live` Server-Sent Events stream. Routine native entity refreshes are coalesced to approximately one per second; input/output signal and processing/engine state transitions publish immediately. The dashboard and in-memory status remain full-rate.

| Area | Sensors |
|---|---|
| Input signal | Input Present, Input Resolution, Input Frame Rate, Input EOTF, Dolby Vision Input, Low Latency Dolby Vision, Input Colour Format, Input Bit Depth, Input MaxCLL, Input MaxFALL, Mastering Display Peak, Mastering Display Black |
| Output signal | Output Mode, Output Signal, Output Colorimetry |
| Processing and engine | Processing, Engine Running, Frame Peak, Smoothed Peak, Average Brightness, Output Gamut, Source Peak, Look-ahead Delay, Missed Measurements, Scene Cuts |
| Picture geometry | Detected Aspect Ratio |
| Timing and audio | Picture Delay, Audio Delay, Audio State, Audio Format, Audio Channels |

The integration does not substitute assumed values when the processor omits optional metadata. Missing fields are reported as unknown; a lost connection makes sensors unavailable until the live stream recovers.

### Native controls

- **Active Profile** — selects the active Symphony profile.
- **Profile tuning** — curated schema-driven controls for Display Peak (Number entity, 0–10,000 nits, one-nit step), Curve, Brightness, Dark Scene Boost, Mode, Fixed Source Peak, and Output Mode/Target Colour Space, when supported by the connected schema.
- **Processor controls** — Processing, Look-ahead Unit, Look-ahead milliseconds, and Look-ahead frames, when supported by the processor schema.
- **Compare (30 s)** — starts Symphony's temporary processing bypass for 30 seconds. The current UC action does not stop it early; Symphony VP restores processing automatically when the timer expires.

The complete schema is retained internally, but the Remote exposes only the curated everyday controls. Choice values and `when` dependencies are taken from the device schema. Display Peak is intentionally independent of schema-suggested `stops`: its Number entity accepts the full 0–10,000-nit range in one-nit increments. It prefers the stepper display for precise entry; the same value can also be presented as a slider through the Number entity's display-mode override or an activity slider widget. Controls that are not applicable to the active configuration are unavailable rather than being presented as actionable.

### Embedded Live Dashboard

The integration includes an embedded, read-only Web View dashboard with:

- Compression Curve view.
- Source vs. Screen view.
- Live signal and processing metrics.
- Curve markers and status information.

The dashboard is served by the integration on HTTP port `9990` by default. It consumes the integration's in-memory device state and shared SSE feed; it does not open a second connection to Symphony VP. If the optional dashboard server cannot start, native sensors and controls continue to initialize.

## API and connection model

- Symphony VP base URL: `http://<host>:<port>/`; default API port is `80`, with a configurable custom port.
- Initial setup reads `/api/info`, `/api/status`, `/api/schema`, and `/api/settings`.
- Ongoing high-rate telemetry uses `GET /api/live` (SSE). A separate five-second `GET /api/settings` refresh synchronizes profile/settings changes made directly on Symphony VP, using the same shared API client/session.
- The embedded dashboard sends a two-second SSE heartbeat while idle and detects stale streams independently of telemetry changes. Native entity updates use event-aware coalescing; the SSE stream and dashboard are not rate-limited.
- Profile selection and profile writes use the documented active/profile endpoints.
- Processor writes use `PATCH /api/processor`.
- Compare currently sends `POST /api/compare` with `seconds: 30` to start the temporary bypass. Early stop via `seconds: 0` is supported by the upstream API but is not yet exposed by this integration.
- One shared API client/session is used per configured device.

The upstream API currently documents no authentication. Keep the processor API on a trusted LAN and do not expose it directly to the public internet.

## Requirements

- Unfolded Circle Remote 2 or Remote 3 with Core API **0.22.0 or newer**.
- Symphony VP with its HTTP API enabled.
- Network reachability from the integration runtime to the processor.
- Python 3.11+ for source/development execution.
- Runtime dependencies are pinned in `requirements.txt`: `ucapi==0.8.0`, `ucapi-framework==1.10.0`, and `aiohttp>=3.9.0,<4`.

## Configuration

Add **Symphony VP** in the Remote's integration settings and provide:

- Device Name.
- IP Address or Hostname. Enter a hostname, IPv4 address, or bare IPv6 literal. Surrounding whitespace, an optional `http://` prefix, and trailing slashes are normalized automatically. Do not include a path, credentials, query/fragment, or port in this field.
- HTTP Port (defaults to `80`). Setup verifies that the processor responds with Symphony VP API version `1`.
- Dashboard HTTP Port (defaults to `9990`); this setting is shared by all configured devices and requires an integration restart to take effect.

The dashboard port is saved once at integration scope in `web_control.json`, not in each device's connection record. The setup field is available when adding or updating a device, and the selected port applies to every configured device. Changes take effect after restarting the integration.

The embedded dashboard also supports these network environment variables:

| Environment variable | Default | Purpose |
|---|---:|---|
| `UC_SYMPHONY_WEBVIEW_PORT` | Saved setting, otherwise `9990` | Overrides the dashboard port configured in setup |
| `UC_SYMPHONY_WEBVIEW_BIND` | `0.0.0.0` | Dashboard bind address |
| `UC_SYMPHONY_WEBVIEW_URL` | Automatic | Explicit base URL override reachable by the Remote |

Port precedence is `UC_SYMPHONY_WEBVIEW_PORT` (when set), then the saved setup value, then `9990`. `UC_SYMPHONY_WEBVIEW_BIND` independently controls the listener address. `UC_SYMPHONY_WEBVIEW_URL` overrides only the URL advertised to the Remote; it does not change the listener port.

For an external integration host, ensure the Remote can reach the host and port. Set the URL override when Docker port mapping, reverse proxying, or network routing makes automatic address selection unsuitable.

## Validation status

| Area | Current status |
|---|---|
| Native sensor implementation | Implemented; 31-sensor inventory and priority telemetry tests are present |
| Profile/tune/processor entities | Implemented; Display Peak Number entity (0–10,000 nits, step 1) covered by 40-test CI suite |
| Compare action | Implemented as start-only 30-second bypass; early stop/toggle is not implemented |
| SSE connection lifecycle | Implemented; offline recovery test waits for the server-observed replacement SSE request; CI passing |
| External settings synchronization | Implemented; regression coverage and ARM64 bundle workflow passing |
| Embedded dashboard | Implemented; HTTP routing, initial SSE state, URL override, idle heartbeat, bind-failure cleanup, native-startup isolation, retry behavior, and multi-device SSE/route isolation have unit coverage |
| Setup/API validation | Implemented; host normalization, invalid-host rejection, IPv6 URL formatting, API version 1 probe requirement, and strict API port validation covered by focused tests; Tests #251 passed |
| Remote smoke test | Initial sensor/Web View smoke test passed; Display Peak Number write also passed physical Remote-to-Symphony VP verification |
| Exhaustive control validation | Outstanding |
| Release package | Must be built and inspected on the ARM64 workflow before release |

See [docs/TESTING.md](docs/TESTING.md) for the hardening checklist, [docs/DECISIONS.md](docs/DECISIONS.md) for branch and engineering decisions, and [docs/HANDOFF.md](docs/HANDOFF.md) for the current development checkpoint and next-chat instructions.

## Development checks

From the repository root:

```bash
python -m pip install -r requirements.txt
python -m compileall -q intg_symphonyvp tests
python -m unittest discover -s tests -v
```

The GitHub Actions test workflow runs compilation and unittest discovery on Python 3.11 for commits to `tests-and-docs`. The ARM64 Test Bundle workflow is **manual-only** (`workflow_dispatch`): it does not run on every commit. Dispatch it when an installable ARM64 bundle is actually needed; it runs compilation and unit tests before building and uploading the Unfolded Circle install archive.

## Repository layout and branch policy

- `main` is the release target and contains runtime integration code.
- `feature-validation` is the active runtime validation branch and contains runtime hardening through P3 multi-device dashboard isolation, including configured-device cleanup and SSE removal-race protection.
- `tests-and-docs` holds tests, CI/build workflows, and development documentation. Runtime files are mirrored byte-for-byte here for CI.
- `archive/feature-validation-pre-main-sync` preserves the former validation/exploration work at its pre-sync commit.
- Keep tests and development documentation off `main`; synchronize only the release-facing documentation required for a public release when explicitly planned.
- Do not modify the external Symphony VP firmware/API repository or open upstream PRs without an explicit plan.

The standalone root-level Web Control prototype has been removed. The packaged dashboard used at runtime is `intg_symphonyvp/web_control/`.

## Support

- [GitHub Issues](https://github.com/joemacjr92/uc-intg-symphonyvp/issues)
- [Repository and releases](https://github.com/joemacjr92/uc-intg-symphonyvp)
- [Unfolded Circle Community](https://unfolded.community/)


## Earlier development validation history

- [Tests #111](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49316098046) — passed all 33 tests on `2d6882aaad5459be77249b8de7dfcd867d836684`.
- [Tests #112](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49318032205) — passed all 33 tests on corrected commit `063c6a70872a5994ec46356ce84b7a1038e0dff9`.
- [ARM64 Test Bundle #76](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49318032426) — passed on the same commit, including ARM64 build and install archive upload.
- [Tests #124](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49322124519) — passed all 35 tests and compilation on `54fbada6b4d15485cc11ae7857da421970615936`.
- [ARM64 Test Bundle #88](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49322124501) — passed on that same commit, including ARM64 build, Remote bundle preparation, archive creation, and artifact upload.
- The offline-recovery test discrepancy was a synchronization race and is resolved. Priorities 1–2 are implemented and CI-tested. Physical Remote checks passed for P1.1 and P2.1; P1.2 is deferred to production, P1.3 was skipped, P2.2 is deferred to production, and simulator validation was not performed. Display Peak's focused physical write-path check passed.
- Historical note: at the earlier P3.2 checkpoint, dashboard port configuration, bind-failure isolation, and multi-device HTTP/SSE isolation were still outstanding. All P3 dashboard items are now implemented and automated-CI tested; see the latest P3 sections below. Do not merge to `main` or tag a release without explicit approval.


## Display Peak Number entity — latest validation

- Display Peak is a Number entity with minimum `0`, maximum `10000`, step `1`, and unit `nits`.
- The schema's suggested `stops` do not constrain the writable values; any in-range one-nit value is accepted.
- Preferred Remote display is `stepper`. Slider presentation is also supported by changing the Number entity's display mode or binding an activity slider to its `value` feature.
- Increment/decrement operations default to one nit, share the per-device write lock, and clamp at 0 and 10,000.
- Tests #142 and ARM64 Test Bundle #104 passed on exact code commit `a108ce9f7265e9427ec524a78725085ca2f4fd24`; all 40 unit tests passed and the ARM64 install archive was built and uploaded.
- The documentation commits after that code commit do not change runtime code. Physical Remote validation passed on 14 December 2026: the user confirmed that Display Peak changes were sent successfully and appeared in the Symphony VP web UI. This is a focused write-path validation, not exhaustive boundary or simulator testing.


## Priority 3.2 — dashboard device-removal cleanup

- The integration unregisters dashboard state only when a configured Symphony VP device is actually removed, including a full configuration clear.
- Ordinary disconnect/reconnect and standby/wake preserve dashboard registration.
- Active dashboard SSE subscribers are closed on removal, including when their telemetry queues are full.
- Tests #167 and ARM64 Test Bundle #131 passed on exact source commit `3514011bbdcc46c997e369959ca0afc2c610a2ca`.


## Web Control — idle curve reset

When content stops, the dashboard now clears the cached LUT and its rendered curve/fill/markers, returning to the blank graph state shown at startup. Axes and layout remain in place, and the graph repopulates when a new active LUT arrives. Regression coverage was added. Tests #177 and ARM64 Test Bundle #141 passed on exact source/test commit 061912aff6d417058eefa4a7e685307e3db6b117, including the ARM64 install archive build and upload.


## Web Control idle-curve reset — manual visual validation closure

**PASS — user-confirmed on 14 December 2026.** After installing the updated ARM64 bundle, the user confirmed all expected states: the curve clears when content stops, remains blank when switching graph tabs while idle, and repopulates when processing resumes. This closes the manual visual check for the client-side rendering fix. It does not require a physical Remote control-path test.

The automated evidence remains Tests #177 and ARM64 Test Bundle #141, both passing on exact source/test commit `061912aff6d417058eefa4a7e685307e3db6b117`. The runtime source branch is `feature-validation` at `f9beb4b19cb2651186c01fb77a7f938bd4526ace`; the test/docs branch head before this documentation update was `e8c7c56ebfcd21c3c64281a8452fac7b2a927792`.


## P3 — dashboard bind-failure isolation

- The optional dashboard listener now uses the resolved integration-level port (self.port), keeping the saved setup value, environment override, and listener consistent.
- Runner setup and TCP site startup are one cleanup-protected operation. On failure, the runner is cleaned up, runner/site references are reset, and the original startup exception is re-raised for the integration-level logger.
- Native UC initialization continues when dashboard startup fails; the Web View factory advertises no dashboard entity while the server is unavailable.
- Regression tests cover configured listener port, runner setup failure cleanup, bind failure cleanup and retry, native initialization after dashboard failure, and Web View suppression.
- Tests #213 (run ID 49346498187) passed compilation and all 63 unit tests on exact commit 78e5777558205a9a95bb0291c5571b88c1122951.
- No ARM64 bundle, simulator, physical Remote, or live Symphony VP validation was performed for this change. The ARM64 workflow remains manual-only.
- P3 multi-device dashboard HTTP/SSE isolation and lifecycle tests are now complete; see the current P3 validation section below.


## Priority 3 — multi-device dashboard isolation (14 December 2026)

- Each configured device has its own dashboard URL and initial SSE status/connection event.
- Telemetry publishing is isolated in both directions; an update from one device is not delivered to the other device's subscriber.
- Removing one device closes only its subscriber and removes only its route; the other device remains available and continues receiving updates.
- Ordinary disconnect/reconnect preserves the existing dashboard registration and subscriber.
- A race during delayed SSE response preparation was reproduced. The runtime now rechecks device registration after the await and refuses to create a subscriber if that exact device instance was removed.
- Runtime source: `feature-validation` commit `bd820d241380c494f3d6d33ebf21c2a8c959a621`.
- Tests #228 (run ID `49350780551`) passed compilation and all 68 unit tests on `tests-and-docs` commit `b26f1cbdb3b740fec0ba508ede6bc67e32ebaa7e`.
- No ARM64 bundle, simulator, physical Remote, or live Symphony VP validation was performed for this task. ARM64 workflow remains manual-only.

## License

This project is distributed under the Mozilla Public License 2.0 (MPL-2.0). See [LICENSE](LICENSE) for the full license text. Source files are covered by MPL-2.0; third-party dependencies and separately identified components remain subject to their respective licenses.
