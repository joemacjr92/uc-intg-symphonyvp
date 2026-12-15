# Native OSD Menu and Navigation Support

**Status:** Proposed investigation and design — not implemented or approved for runtime changes  
**Recorded:** 14 December 2026  
**Target repository:** [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

## Objective

Investigate and plan support for operating Symphony VP's native on-screen display (OSD) menu from the Unfolded Circle Remote through this integration. The intended capability is to open and close the native menu, navigate menu entries, select options, and observe menu state/events.

This document records the API contract supplied for the proposed work. It is a starting point for investigation, not a substitute for checking the current Symphony VP API documentation and behavior against the target device before implementation.

## Supplied HTTP API contract

Base URL: `http://<symphony-vp-ip>:<port>`. The supplied examples use port 80. The integration already has a configurable HTTP port with default 80; reuse the existing configuration and API-client conventions rather than introducing a second port setting.

| Operation | Method | Endpoint |
|---|---|---|
| Read menu state | GET | `/api/menu` |
| Open menu | POST | `/api/menu/open` |
| Close menu | POST | `/api/menu/close` |
| Send navigation key | POST | `/api/menu/key` |
| Monitor events | GET | `/api/events` |

### Open menu

`POST /api/menu/open`

The ordinary open request uses an empty JSON object:

```json
{}
```

This opens the box's first menu page.

The endpoint also accepts a controller-owned page request:

```json
{
  "owner": "homeassistant",
  "page": "salon"
}
```

The owner/page example is supplied as an API capability only. Do not assume the integration should register or open a controller-owned page; investigate whether that is relevant to this Remote-control feature.

### Close menu

`POST /api/menu/close`

Closes the currently displayed menu.

### Navigation

`POST /api/menu/key`

Supported key values:

- `up`
- `down`
- `left`
- `right`
- `ok`
- `back`
- `menu`

Example request:

```json
{
  "key": "down"
}
```

The API returns `{"used": true}` when the menu handles the key.

Error semantics supplied:

- **HTTP 409:** the menu is closed.
- **HTTP 503:** the menu service is unavailable or did not respond in time.
- **Critical 503 rule:** do not forward or replay the same key to another device. First check the outcome/state, because the request may have been acted on even though the response timed out.

The implementation must preserve these semantics. In particular, a 503 must not trigger blind retries, duplicate key delivery, or fallback routing to another device. The exact handling of `used: false`, other status codes, and response bodies must be confirmed from the authoritative API documentation/device before defining user-facing behavior.

### Menu state

`GET /api/menu` returns menu information. The supplied description explicitly identifies:

- `open`: whether the menu is displayed.
- `owner`: controller owning the displayed page, if applicable.
- `page`: currently displayed controller page.
- `owners`: registered controller pages.
- `seq`: latest event sequence.
- `boot_id`: identifies the current box boot.
- `delay` and `output` were also mentioned, but the supplied message was truncated at this point. Their meaning, types, and any remaining fields are not recorded here pending the complete source/API schema.

Do not infer types, nullability, state transitions, or semantics for fields that have not been verified.

### Event monitoring

The supplied API lists `GET /api/events` for monitoring events. The transport details, event schema, event names, replay/cursor behavior, heartbeat behavior, and relationship between `seq`/`boot_id` and event delivery have not yet been supplied or verified. Inspect the authoritative API documentation and a live response before choosing an implementation strategy.

Do not assume this endpoint uses Server-Sent Events merely because the integration uses an SSE stream for its separate `/api/live` telemetry path.

## Investigation questions

1. Confirm the complete `GET /api/menu` schema, including the truncated `delay`/`output` description, field types, optional fields, and representative closed/open responses.
2. Confirm `POST /api/menu/open`, `close`, and `key` request/response schemas, success status codes, and behavior for `used: false`.
3. Confirm whether `/api/events` is SSE, another streaming format, or a conventional response; document event names/payloads, sequence handling, reconnect behavior, and boot changes.
4. Determine whether menu state can be reliably reconstructed from `GET /api/menu` after startup, reconnect, event gaps, or a changed `boot_id`.
5. Determine how the Unfolded Circle integration framework exposes suitable controls: dedicated Remote actions, command entities, buttons, or another supported interaction. Prefer a native Remote-friendly directional/OK/back/menu control surface if the framework supports it cleanly.
6. Determine how to present menu-open state and any useful page/owner information without creating noisy or redundant entities.
7. Define behavior when the device is offline, menu is closed (409), menu service is unavailable/ambiguous (503), the key is unhandled, or the device reboots during event monitoring.
8. Assess key-repeat/long-press behavior, command serialization, rapid sequential presses, and duplicate suppression. Do not add retries for non-idempotent key commands without a documented safe contract.
9. Confirm that all requests use the existing configurable host/port and shared API-client/session/error-handling patterns.

## Proposed implementation plan (not yet authorized)

### Phase 1 — API contract verification and design

- Read the current Symphony VP API documentation and inspect the relevant implementation if available.
- Capture representative `/api/menu` responses for closed and open states.
- Exercise open, close, and each navigation key against a test device where practical.
- Capture normal, 409, 503, and unhandled-key outcomes without sending fallback commands to another device.
- Inspect `/api/events` transport and event payloads, including reconnect and sequence/boot behavior.
- Write down the proposed Remote interaction model and entity/action mapping before coding.

### Phase 2 — API client and state model

Subject to approval after Phase 1:

- Add typed API-client methods for menu state, open, close, and key operations, following existing API-client patterns.
- Model known response fields only after schema verification.
- Implement event consumption only after transport and lifecycle semantics are confirmed.
- Handle 409 as a known closed-menu condition.
- Treat 503 as an ambiguous outcome requiring state/outcome verification; never blindly retry or route the key elsewhere.
- Keep menu controls independent from existing profile/tuning controls and avoid disrupting the current `/api/live` telemetry connection.

### Phase 3 — Unfolded Circle Remote exposure

Subject to framework capability review:

- Expose an intuitive Remote-friendly menu navigation interface.
- Map directional, select/OK, back, and menu operations to the documented API keys.
- Provide open/close behavior where appropriate.
- Expose only useful state feedback, avoiding redundant controls or excessive entity proliferation.
- Preserve device availability and error reporting conventions.

### Phase 4 — Automated and physical validation

- Unit-test request construction, response parsing, all supported keys, and error handling.
- Test 409 and 503 behavior, specifically asserting no duplicate key submission or fallback to another device.
- Test state/event synchronization, reconnects, sequence gaps, and device reboot once the event contract is known.
- Test rapid key presses and any supported repeat behavior.
- Run the authoritative test suite on `tests-and-docs`.
- Separately validate packaging, installation, and actual Remote interaction with a physical Unfolded Circle Remote and live Symphony VP device. Do not equate unit-test success with physical validation.

## Acceptance criteria to finalize before implementation

- The complete API contract is verified and documented.
- The chosen Remote interaction model is supported by the installed Unfolded Circle framework and is agreed before coding.
- Open, close, navigation, and state feedback work reliably against the live device.
- Menu state/event monitoring recovers correctly from disconnects and device reboot, if supported by the verified API contract.
- HTTP 409 and 503 are handled safely; a 503 never causes blind replay or fallback key delivery.
- Automated tests cover success and failure behavior, and physical Remote/live-device validation is recorded separately.
- Existing integration functionality and the configurable API port remain intact.

## Scope boundaries and cautions

- This is an investigation/design task first. No runtime implementation, new entities, or Remote UI controls are implied by recording this proposal.
- Do not modify `main` during feature development.
- Runtime changes belong on `feature-validation`; tests and engineering documentation belong on `tests-and-docs`. Mirror runtime files byte-for-byte between those two branches.
- Never merge `tests-and-docs` wholesale into a runtime branch.
- Do not create a release, tag, or publish assets without explicit approval.

## Source completeness note

The initial user-provided API description ended mid-sentence in the menu-state field list, immediately after mentioning `delay` and `output`. The remainder must be supplied or independently verified before the schema/event portions of this plan are treated as complete.
