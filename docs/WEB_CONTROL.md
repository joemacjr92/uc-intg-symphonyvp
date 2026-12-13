# Web Control / Web View — Implementation Brief

## Objective

Add a useful Web Control experience for Symphony VP to the Unfolded Circle integration after the native entities have been validated. The Web View should complement—not replace—the native sensors, selects, numbers, and button entities.

## Decisions and constraints

- Native entity stability and live-device validation come first.
- Implement only against Web View capabilities supported by the target Unfolded Circle core/runtime and the integration framework version actually used by this project.
- Before coding, inspect the current `ucapi==0.8.0` / `ucapi-framework==1.10.0` APIs, current official documentation, and working integration examples. Confirm the exact registration, serving, lifecycle, authentication/session, and communication model. Do not assume a browser-hosted page can call the Symphony VP device directly.
- Reuse the integration's existing configured host/port, shared API client, schema, settings cache, and SSE status source where the supported architecture permits.
- Do not create a second high-frequency polling loop. Prefer the existing `/api/live` SSE stream for live telemetry.
- All writes must use documented Symphony VP API endpoints and schema validation. Do not invent API endpoints or payloads.
- Preserve schema `when` dependencies and the curated everyday-control policy.
- Do not expose every advanced schema field just because the Web View has more screen space.
- Keep credentials/secrets out of browser code, logs, and persisted front-end state. The current Symphony API documents no authentication; keep it on a trusted LAN and do not add public exposure.
- Keep all changes in `joemacjr92/uc-intg-symphonyvp` on `dev/framework-bootstrap`. Do not alter `main`, the documentation branch, or the upstream Symphony VP repository without explicit approval.

## Initial discovery phase — required before implementation

1. Inspect this repository's current branch, uncommitted/committed state, dependency versions, driver manifest, setup flow, entity registration, API client, and tests.
2. Read the current Unfolded Circle documentation for Web View / Web Control and inspect maintained example integrations using the same runtime/framework generation.
3. Determine whether the intended feature is a Remote-hosted Web View, an integration-served local web application, or another officially supported model. Explain the trade-offs and select only a supported approach.
4. Document the required manifest metadata, routes/assets, lifecycle hooks, message bridge, update mechanism, and security constraints before implementing.
5. Confirm what UI actions can be performed from the Web View and how those actions map to native integration methods/API calls.
6. Present a short architecture proposal and phased file plan. Do not start speculative UI implementation until the supported runtime contract is established.

## UX direction

Aim for a compact, responsive control surface that makes Symphony VP's state and common adjustments easy to understand at a glance.

Potential sections, subject to the actual supported Web View API and product UX:
- **Now Playing / Signal:** input resolution and frame rate, EOTF, Dolby Vision/LLDV state, output mode/signal/colorimetry, processing state.
- **Tone Mapping:** active profile, Display Peak, Curve, Brightness, Dark Scene Boost, Mode, Fixed Source Peak when applicable, and Target Colour Space/Output Mode.
- **Processor:** Processing On/Bypass and supported Look-ahead controls, honoring schema dependencies.
- **Diagnostics:** frame/smoothed peak, output gamut, picture/audio delay, and useful engine/audio status. Keep lower-priority diagnostics visually secondary.
- **Actions:** Compare (30 s), with clear feedback and no misleading claim that a temporary bypass is persistent.

Treat these as UX candidates, not permission to expose controls that the API schema or Remote runtime cannot support.

## Engineering requirements

- Keep presentation logic separate from API/device logic.
- Reuse the existing device abstraction rather than creating independent HTTP clients per widget/control.
- Define a clear state contract for initial load, live updates, command pending, command success/failure, unavailable device, and stale/disconnected stream.
- Debounce or serialize user writes where appropriate; do not allow stale UI state to overwrite newer settings.
- Validate values against the current schema before sending writes.
- Reflect server-returned settings after writes rather than optimistically assuming a write succeeded.
- Ensure reconnect and device removal clean up tasks, subscriptions, and resources.
- Add tests for rendering/state mapping, schema-driven visibility, command payloads, error handling, and lifecycle cleanup.
- Keep the Web View optional and ensure native entities continue to function if the Web View is unavailable.

## Acceptance criteria

- Uses a documented and supported Unfolded Circle Web View mechanism for the target core/runtime.
- Shows current Symphony VP status and updates from the existing live telemetry path.
- Exposes only approved everyday controls and applicable processor settings.
- All controls write through the integration's validated device methods and documented API endpoints.
- Conditional controls follow schema dependencies.
- Pending, success, error, disconnected, and stale states are understandable.
- Responsive layout works at the Remote's supported viewport sizes.
- No new rapid polling loop or duplicate API session is introduced.
- Unit tests and CI pass; simulator testing is completed before live-device claims.
- Native sensors and controls remain unaffected.

## Deferred / out of scope unless separately approved

- Replacing or hiding native Remote entities.
- Exposing the complete advanced Symphony schema.
- Adding undocumented API capabilities.
- Remote access through the public internet or a new proxy/tunnel.
- Changes to Symphony VP firmware/upstream repository.
- A full desktop/mobile companion application outside the supported Unfolded Circle Web View model.
