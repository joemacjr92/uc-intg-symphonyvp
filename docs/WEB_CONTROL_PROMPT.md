# Prompt: Start Symphony VP Web Control Work

We are continuing the existing Unfolded Circle integration project:

Repository: https://github.com/joemacjr92/uc-intg-symphonyvp
Active branch: `dev/framework-bootstrap`
Local checkout (if available): `C:\Users\josep\Projects\uc-intg-symphonyvp`

Read these project documents first:
- `README.md`
- `docs/DECISIONS.md`
- `docs/TESTING.md`
- `docs/WEB_CONTROL.md`

## Project context

This is a native Unfolded Circle integration for Symphony VP. The native layer already includes:
- 20 curated sensors, including signal/input state, Dolby Vision/LLDV, output format, processing/engine state, peak/brightness/gamut, picture delay, and audio telemetry.
- Active Profile selector and Compare (30 s) button.
- Curated profile controls: Display Peak (discrete schema stops), Curve, Brightness, Dark Scene Boost, Mode, Fixed Source Peak, and Output Mode/Target Colour Space where supplied by the schema.
- Curated processor selects for Processing, Look-ahead Unit, Look-ahead milliseconds, and Look-ahead frames where supplied by the schema.
- Configurable HTTP port (default 80).
- A shared API client and `/api/live` SSE status stream.

Important: automated tests have passed at a prior checkpoint, but processor writes, Compare, conditional presentation, and the final Remote UI still require simulator/live-device verification. Do not state they are live verified. Ask for or use the latest user test results before changing behavior that depends on them.

## First task: establish the supported Web View contract

Do not begin by writing UI code.

1. Inspect the current branch head and working tree. Preserve existing user changes.
2. Inspect the current integration architecture, manifest, dependency versions, setup/configuration flow, API client, device lifecycle, entity factories, and tests.
3. Consult current official Unfolded Circle documentation and maintained example integrations for the exact Web View/Web Control feature supported by the project's target Remote/core version and `ucapi` / `ucapi-framework` versions.
4. Determine precisely how the Web View is declared, served, loaded, authenticated/authorized, updated, and connected to integration commands/events. Do not infer or invent APIs.
5. Determine whether the supported architecture is Remote-hosted, integration-served, or another model. Explain the choice and its limitations.
6. Map the existing Symphony state/settings methods to a proposed Web View state and command contract.
7. Produce a concise architecture proposal, file-change plan, risks, and test plan. Stop for review if a material platform/API decision is uncertain.

## Implementation guardrails

- Work only in `joemacjr92/uc-intg-symphonyvp` on `dev/framework-bootstrap`.
- Do not change `main`, create/merge upstream PRs, or modify the Symphony VP firmware/API repository without explicit approval.
- Reuse the existing configured host and HTTP port, device abstraction, schema/settings cache, and shared API client wherever possible.
- Use the existing `/api/live` SSE stream for telemetry. Do not add frequent status polling or a second independent long-lived API session.
- Use only documented Symphony VP API endpoints and schema-valid values.
- Respect all schema `when` dependencies.
- Keep the Web View curated; do not expose every advanced schema field.
- Keep native entities fully functional if the Web View fails or is unsupported.
- Separate UI presentation from API/device logic.
- Model loading, pending, success, failure, disconnected, and stale states explicitly.
- Reflect server-returned state after a write; do not assume success from an optimistic UI update.
- Add focused tests and run compileall plus the complete unittest suite after implementation.
- Clearly label each result as implemented, unit/CI tested, simulator tested, or live-device verified.

## UX goal

Create a responsive, information-dense but readable control surface for:
- Current input/output signal and Dolby Vision state.
- Tone-mapping profile and everyday tune controls.
- Processor state and applicable Look-ahead controls.
- Useful telemetry such as frame/smoothed peak, gamut, picture delay, and audio status.
- A clearly labeled temporary Compare (30 s) action.

Treat this as a starting UX direction, not a fixed layout. Use the actual supported Web View viewport, components, and bridge contract to shape the design.

Begin with platform/API research and an architecture proposal. Do not code against guessed Web View interfaces.
