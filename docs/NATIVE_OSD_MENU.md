# Current validation boundary — Native OSD (18 December 2026)

The Native OSD Remote implementation and Dashboard overlay commands are existing integration functionality. They are **not part of the three runtime fixes being prepared for v0.3.3 promotion** (SSE reconnect backoff, tune numeric schema validation, and Web View fallback port).

The user's decision to defer live SSE/Compare and physical Remote checks for the v0.3.3 fixes does not change the historical Native OSD validation record. Keep Native OSD UI rendering/page-swiping validation tracked separately; do not report it as newly validated by the 127-test CI run or by the v0.3.3 promotion work.

---

# Native OSD Menu and Navigation Support

## Investigation scope — additional menu/OSD capabilities

**Status:** Investigation complete; findings recorded below. No additional command has been approved or implemented.

The current Remote exposes nine simple commands:

| Existing command | Current purpose |
|---|---|
| `MENU_OPEN` | Explicitly open the native menu |
| `MENU_CLOSE` | Explicitly close the native menu |
| `UP`, `DOWN`, `LEFT`, `RIGHT` | Navigate menu focus |
| `OK` | Activate/select |
| `BACK` | Back out of the current menu level |
| `MENU` | Guarded integration-level toggle using a fresh menu-state read |

The supplied API contract currently recorded in this document lists `GET /api/menu`, `POST /api/menu/open`, `POST /api/menu/close`, `POST /api/menu/key`, and `GET /api/events`; the supplied key values are `up`, `down`, `left`, `right`, `ok`, `back`, and `menu`. This is only the known baseline, not proof that it is the complete API.

### Investigation questions

Read the authoritative Symphony VP API/schema and implementation to determine whether additional menu/OSD operations or key values actually exist. Investigate these categories without assuming any of them are supported:

- Additional navigation or activation keys (for example, page-level or alternate selection actions).
- Explicit menu page selection or controller-owned page operations, including the documented `owner`/`page` parameters.
- Menu item, option, value, or setting selection beyond the generic OK action.
- OSD visibility, mode, layout, or overlay operations distinct from the native menu.
- Event/state capabilities, including the actual `/api/events` transport and event schema.
- Any additional menu-related endpoints, request fields, accepted values, response fields, or version-gated behavior.

### Required evidence for each candidate

Record:
1. Exact endpoint, HTTP method, request schema and accepted enum/string values.
2. Exact response schema and status/error semantics, including whether a command may have succeeded when the response is ambiguous.
3. Source location or authoritative API reference proving the behavior; identify version constraints.
4. Whether the operation is idempotent, stateful, destructive, or safe to retry.
5. Whether it is distinct from an existing command and useful on a Remote screen or in an Activity.
6. Recommended exposure: Remote simple command, Activity-only action, internal implementation detail, defer pending live verification, or do not add.

Separate documented capabilities from code-path observations and live-device observations. Do not promote undocumented assumptions into supported commands. If documentation and implementation disagree, record the discrepancy rather than choosing one silently.

### Guardrails and expected output

- This phase is investigation/documentation only. Do not change runtime code, command IDs, Remote layout, physical button mapping, sensors or event workers.
- Do not add an OSD state sensor or `/api/events` consumer by default. Require a concrete user-visible need and evidence that the existing command model cannot satisfy it.
- Preserve the current nine commands and the physically accepted two-page 4×6 UI unless a proposed addition demonstrates a clear benefit.
- Deliver an API capability inventory and a current-versus-candidate command matrix, with source citations, unknowns, version compatibility and a prioritized recommendation.
- Review the recommendation with the user before implementation.


## Verified Symphony VP API capability inventory — 15 December 2026

**Status:** Source and API documentation inspected. Investigation findings are documented; no additional integration command or runtime behavior is approved.

### Authoritative source inspected

The Symphony VP source repository is `alexscotti/symphonyvp`, branch `main`, source snapshot `611eb8ab48955f11423283851b28914b88e4e5f1` (the commit exposed by the source search results during this investigation).

- [API reference — docs/api.md](https://github.com/alexscotti/symphonyvp/blob/611eb8ab48955f11423283851b28914b88e4e5f1/docs/api.md)
- [HTTP API and menu implementation — src/vpapi/vpapi.py](https://github.com/alexscotti/symphonyvp/blob/611eb8ab48955f11423283851b28914b88e4e5f1/src/vpapi/vpapi.py)
- [OSD/menu renderer and key handling — src/vpapi/vposd.py](https://github.com/alexscotti/symphonyvp/blob/611eb8ab48955f11423283851b28914b88e4e5f1/src/vpapi/vposd.py)
- [Menu API tests — tests/test_menu.py](https://github.com/alexscotti/symphonyvp/blob/611eb8ab48955f11423283851b28914b88e4e5f1/tests/test_menu.py)

The source defines `API_VERSION = 1`. `GET /api/info` reports `api_version`, firmware `version`, and model. The inspected API reference does not specify a minimum firmware version for individual menu endpoints or a feature-version matrix. Therefore, API v1 is the documented contract, but the first firmware release containing each feature remains **unknown**. Check the actual device's `GET /api/info` before relying on these capabilities. This source inspection is not live-device verification.

### A. Native menu API

| Method and endpoint | Request | Response / behavior | Errors and retry characteristics |
|---|---|---|---|
| `GET /api/menu` | No body | `boot_id`, `seq`, `open`, `owner`, `page`, `owners`, `langs`, `delay`, `output`, `aspect`. The last three event-derived fields may be null before first report. | Read-only; safe to repeat. |
| `POST /api/menu/open` | `{}` opens the box's first page. `{"owner":"name","page":"page"}` opens a registered controller page. | The resulting menu state, equivalent to `GET /api/menu`. | 404 for an unregistered owner/page; 400 for malformed body; 503 if the OSD service does not answer. Stateful; do not blindly retry after an ambiguous transport failure. |
| `POST /api/menu/close` | Empty JSON object (or empty body, parsed as an empty object). | Resulting menu state, equivalent to `GET /api/menu`. | 503 if OSD does not answer. Explicit close is convergent, but a timeout still warrants reading state before another action. |
| `POST /api/menu/key` | `{"key":"up"}`; accepted values are exactly `up`, `down`, `left`, `right`, `ok`, `back`, `menu`. | `{"used":true}` when the open menu handled the key. | 400 for an unsupported key; 409 when closed (key not taken); 503 when the OSD does not answer. Navigation is stateful and non-idempotent: never blindly replay a key. |
| `PUT /api/menu/pages/<owner>/<page>` | Controller-owned page definition (schema below). | Current menu state, equivalent to `GET /api/menu`. Renews owner lease. | 400 when invalid; no change is made. This replaces a page and participates in acknowledgement/pending-value semantics; not a Remote button action. |
| `DELETE /api/menu/pages/<owner>/<page>` | No body. | Current menu state. Removes one page and renews the owner's lease. | 404 if page does not exist. Removing the currently displayed page closes the menu. |
| `DELETE /api/menu/pages/<owner>` | No body. | Current menu state. Removes all pages and the owner. | 404 if owner does not exist. |
| `POST /api/menu/lease/<owner>` | `{"lease_s":n}`, 5–600 seconds; default 60. | `{"owner","lease_s","pages"}`. | 400 for invalid lease. Renews/creates owner lease; repeated calls extend ownership, so this is lifecycle maintenance rather than a user command. |
| `GET /api/events` | Query parameters described in section C. | Long-poll event envelope. | 400 for invalid cursor/timeout. Not an SSE stream. |
| `POST /api/menu/report` | Internal OSD-process event report; several event-specific body shapes. | `{"seq":n}`. | 403 from non-localhost clients. Internal to the box; never expose as an integration command. |

General API errors use JSON `{"error":"<why>"}`: 400 invalid request/value, 404 missing page/endpoint, 409 closed-menu key or other documented conflict, 503 OSD service unavailable/timeout, and 500 unexpected server failure. The API source sets a 2.5-second Unix-socket timeout when the HTTP handler asks the OSD process to act.

**Key-set conclusion:** `MENU_KEYS` in `src/vpapi/vpapi.py` is exactly the seven values already represented by the integration. There is no supported page-up/page-down, home/end, direct-select, numeric-key, or separate select-item key in this API. `playpause` is accepted only by the internal event-report path for a physical Cube-remote key observed while the menu is closed; it is not accepted by `POST /api/menu/key`.

### B. Controller-owned pages and direct selection

This is a real, additional API capability—not an undocumented guess. Symphony VP lets an external controller publish its own pages inside the native on-screen menu.

**Ownership and limits observed in source:**
- Owner and page identifiers: 1–64 characters from `A-Z a-z 0-9 _ . -`.
- Up to 8 owners, 64 pages per owner, 100 rows per page and 1,000 options per choice row.
- Pages are held in memory and do not survive a box restart.
- Default owner lease is 60 seconds; accepted lease is 5–600 seconds. Expiry removes the owner's pages and closes the menu if one of those pages is displayed.
- `PUT` page and `DELETE` one page renew the lease; a controller can explicitly renew it with `POST /api/menu/lease/<owner>`.

**Page fields:** `title`, `lang`, `root`, `rows`, `pending_s` (1–60 seconds, default 5), `ack` (last handled change-event sequence), and `message` (one line, up to 200 characters).

**Row types and behavior:**

| Type | Fields / behavior |
|---|---|
| `choice` | `value`, `value_label`, and `options` containing `{value,label}`. Left/Right step through options and wrap; OK also steps. A user change emits a `change` event. |
| `number` | `value`, `min`, `max`, optional `step` (default 1), and `unit`. Left/Right change the value within bounds and emit `change`. |
| `info` | Read-only `value` and optional `value_label`. |
| `door` | `page` names another page owned by the same controller. Selecting it opens that page; an unpublished target produces a `door` event and is shown unavailable if it does not arrive in time. |
| `action` | Selecting it emits `action`; optional `confirm` text makes the first OK ask for confirmation and the second OK activate it. |
| All rows | `id` (unique within page), `label`, `enabled`, and optional `note`. Disabled rows are skipped by the cursor. |

**Value-selection workflow:** the box changes the displayed choice/number immediately, marks it pending, and emits a `change` event with a sequence number. The owner applies the requested setting, then PUTs the updated page with `ack` equal to that event's sequence and the actual current value. If the owner does not answer before `pending_s`, the old owner value is restored and the row displays “Not applied”. Newer user changes supersede older pending values. This is a controller-to-box UI protocol, not a direct endpoint for selecting arbitrary rows in the box's own built-in menu.

**Direct page selection:** `POST /api/menu/open` accepts `owner` and `page`, but only for a page already registered by that owner. It does not expose a command to jump to an arbitrary built-in menu page or focus a particular row. The built-in menu still uses the seven generic navigation keys.

**Assessment:** Potentially valuable if the integration should own a custom Symphony page (for example, a dedicated page of integration-backed settings). It would be a distinct feature requiring page publication, leases, event processing, applying changes, acknowledgements, and reconnect/reboot recovery. It is not a small addition to the current nine-command Remote. Defer pending a separate user-approved design.

### C. Event API — transport and schema

`GET /api/events` is a **JSON long-poll endpoint, not Server-Sent Events**. It is separate from `GET /api/live`, which is the existing status SSE stream.

Query:
- `since=<seq>`: return events newer than this integer sequence (default 0).
- `boot_id=<id>`: identify the boot whose sequence is being followed.
- `timeout=<seconds>`: wait for an event, from 0 to 60 seconds (default 0, immediate response).

Response: `{"boot_id":"...","seq":N,"events":[...]}`. Each event has `type`, `seq`, and `time` (box clock, seconds), plus type-specific fields. The server retains the newest 256 events. A client that falls further behind can detect a gap in `seq`; it must reconcile state. If `boot_id` is stale, the server immediately returns the current boot ID/sequence and an empty event list; controller pages and the old event history were lost on reboot, so the controller must republish its pages and restart its cursor.

Documented event types:
- `menu_opened`: `owner`, `page` (null for box-owned pages).
- `menu_closed`: `reason` = `key`, `timeout`, `api`, `lease`, or `restart`.
- `change`: `owner`, `page`, `row`, `value`.
- `action`: `owner`, `page`, `row`.
- `door`: `owner`, `page`, `row`, `target`.
- `key`: `key` = `up`, `down`, `left`, `right`, `ok`, `back`, `menu`, or `playpause`; `source` = `ir` or `bluetooth`. These report physical Cube-remote keys while the menu is closed.
- `delay`: picture/lookahead delay, frame rate, audio setting and audio offset after values settle for 2 seconds.
- `output`: HDMI output mode/format/depth/signal/colorimetry/frame-packing, output mode setting and relevant input metadata after 2 seconds stable.
- `aspect`: detected aspect state and ratio after 2 seconds stable.

The source's `events_since` method uses a condition variable and waits up to the requested timeout. It is not a persistent streaming response. `POST /api/menu/report` is used by the local OSD process to populate these events and explicitly rejects non-local callers with 403.

**Assessment:** Events are necessary for a controller-owned page implementation to react to user changes/actions and to maintain its own page state. They are not necessary for the current Remote: MENU already reads fresh state, and the existing navigation commands are request/response. Do not add an event poller or consumer now.

### D. Separate OSD text overlays

The API also exposes a separate on-screen message/overlay subsystem. These messages are drawn **under** the native menu; they are not menu pages or menu navigation.

| Method and endpoint | Request / behavior |
|---|---|
| `GET /api/osd` | Returns `areas` (definitions), `showing` (currently displayed messages and remaining seconds), and `anchors`. |
| `PUT /api/osd/areas/<name>` | Define or update a persistent area. Names are 1–32 lowercase letters, digits, underscore or hyphen. Up to 16 areas. |
| `POST /api/osd/show` | `{"area":"name","text":"...","seconds":n}`. Area must already exist. Text up to 400 characters; empty text clears that area. Duration 0–3600 seconds; 0 means until cleared; omitted duration uses the area's default. Replaces the current message in that area. |
| `DELETE /api/osd/show` | Clear every area. |
| `DELETE /api/osd/areas/<name>` | Remove an area and its displayed message; 404 if absent. |

Area fields include `anchor` (nine screen positions), `within` (`picture` or `screen`), `x`, `y`, `width`, `lines`, `align`, `font_size`, `text_color`, `background`, `opacity`, `padding`, `radius`, and default `seconds`. Areas are saved across restarts and updates; a new box/factory reset has none, so a controller must define its areas. A message appears beneath the native menu.

**Assessment:** This could support a separate Activity/notification action (for example, show a temporary status message), but requires area provisioning and lifecycle handling. It is not a Remote navigation command. `DELETE /api/osd/show` clears all areas, so it is broader than clearing a single message. Defer until there is a concrete notification use case.

### E. Menu timeout setting

The processor schema includes `osd_timeout` in the `PROCESSING` group, with accepted choices 5, 10, 20 or 30 seconds (default 10). It controls how long the native menu stays open without a key. It is writable through the existing `PATCH /api/processor` endpoint, for example `{"osd_timeout":20}`.

This is a processor setting, not a menu command. If desired, it belongs with the integration's curated processor controls or an Activity setting—not as a Remote simple command. It is not currently part of the curated processor controls recorded in DECISIONS.md.

### F. Other menu/OSD visibility, mode and layout controls

The inspected source exposes:
- Explicit menu open/close.
- The box's own first menu page or a registered controller-owned page.
- The seven-key navigation interface.
- Controller page registration/removal/lease management.
- The independent text-overlay subsystem.
- The configurable menu inactivity timeout.

No separate endpoint was found for arbitrary built-in menu-page selection, setting a built-in menu layout/theme, changing menu visibility mode, selecting/focusing a row by ID, or directly setting a built-in menu option/value. Do not infer these from the controller-owned page protocol.

### G. Current-versus-candidate command matrix

| Capability | Current integration | API evidence | Recommended classification |
|---|---|---|---|
| Open native menu | `MENU_OPEN` | `POST /api/menu/open` | Keep as Remote simple command |
| Close native menu | `MENU_CLOSE` | `POST /api/menu/close` | Keep as Remote simple command |
| Up/Down/Left/Right/OK/Back | Existing six commands | Seven-key API set also includes raw `menu` | Keep existing six; raw menu key remains intentionally separate from guarded MENU |
| Guarded menu toggle | `MENU` | `GET /api/menu` then explicit open/close | Keep; do not replace with raw key |
| Additional navigation key | None found | `MENU_KEYS` exactly matches existing seven key values | Do not add |
| Direct built-in page/row selection | Not exposed | No such endpoint in inspected API | Do not add |
| Open a registered controller page | Not implemented | `POST /api/menu/open` with owner/page | Defer; requires controller-page feature |
| Publish custom menu pages/choice/number/action rows | Not implemented | `PUT /api/menu/pages/<owner>/<page>` | Separate feature proposal; not a simple command |
| React to custom page selections/actions | No event consumer | `GET /api/events` long poll | Internal requirement only if custom pages are approved |
| OSD text notification | Not implemented | `POST /api/osd/show` after area definition | Activity-only candidate, defer pending use case |
| Clear all OSD messages | Not implemented | `DELETE /api/osd/show` | Activity-only candidate; broad clear semantics |
| Adjust menu inactivity timeout | Not in curated processor controls | `PATCH /api/processor` `osd_timeout` | Processor select/Activity setting, not Remote command |
| Internal menu event report | Not implemented | `POST /api/menu/report`, localhost-only | Internal to Symphony VP; do not expose |

### H. Prioritized recommendation

1. **No new Remote simple commands now.** The existing nine commands cover the complete supported key set and explicit open/close operations.
2. **Highest-value future investigation: controller-owned OSD page.** This is the only capability that substantially expands what the Remote can present inside Symphony VP's native menu. Treat it as a separate feature with its own interaction design and explicit approval.
3. **Optional Activity notification capability:** consider OSD text overlays only if there is a concrete use case. Define area provisioning, expiry and cleanup behavior before proposing an action.
4. **Optional processor control:** consider exposing `osd_timeout` through the existing curated processor-control approach if changing the timeout from the Remote is useful.
5. **No event consumer for the current implementation.** Add long polling only if the controller-page feature is approved and requires it. Do not confuse this JSON long-poll endpoint with the existing `/api/live` SSE worker.

### I. Unknowns and live-device verification still required

- The exact firmware/API version currently running on the user's Symphony VP device has not been queried in this investigation. Read `GET /api/info` on the live device.
- The first firmware release that introduced controller pages, leases, events and overlays is not stated in the inspected API reference. No per-endpoint minimum version is documented.
- The source repository's current `main` implementation and tests were inspected; they are not proof that every deployed firmware build contains identical behavior.
- No live requests were made against the user's processor in this investigation. Response/error behavior and controller-page rendering have source and test evidence, not live-device evidence.
- Physical behavior of controller-owned pages, choice/number interactions, event reconnect/gap recovery, lease expiry and overlay positioning remains unverified on the user's device.
- The API documentation describes key 503 as “not taken”; the implementation maps OSD socket failures/timeouts to 503. Retain conservative no-blind-retry behavior and verify actual failure behavior before relaxing it.
- The current integration's existing command path has been physically validated, but exhaustive failure/timeout behavior for every new API capability has not.

### Evidence classification

- **Documented:** API contract in `docs/api.md` at the inspected source snapshot.
- **Source-observed:** route handlers, schema validation, key constants, owner/lease management, event ring and socket behavior in `src/vpapi/vpapi.py` and menu rendering/key handling in `src/vpapi/vposd.py`.
- **Source-test-covered:** menu API behavior in `tests/test_menu.py`, including key acceptance/rejection, open/close, owner pages, leases, event long polling, stale boot IDs and page changes.
- **Live-device verified:** not performed for the newly discovered capabilities.
- **Integration implemented/physically validated:** the existing nine-command OSD Remote only.

No runtime files, command definitions, Remote layouts, physical mappings, sensors or event workers were changed by this investigation.

---

## Current implementation checkpoint — 15 December 2026

This checkpoint supersedes the earlier physical-dispatch failure and temporary-Button status recorded below.

### Confirmed Remote 3 physical mapping

The user verified the actual Remote 3 button layout through `GET /api/cfg/device/button_layout`. The keypad response explicitly identifies the dedicated hamburger button as:

- Identifier: `MENU`
- Icon: `uc:menu`
- Display name: `Menu`

The pinned UCAPI 0.8.0 `Buttons` enum includes `Buttons.MENU`. The integration now maps this physical button to the OSD Remote's `MENU` toggle. `HOME` is deliberately left unmapped so its normal behavior is preserved.

| Remote 3 physical button | Symphony simple command |
|---|---|
| MENU | MENU toggle |
| BACK | BACK |
| DPAD_UP | UP |
| DPAD_DOWN | DOWN |
| DPAD_LEFT | LEFT |
| DPAD_RIGHT | RIGHT |
| DPAD_MIDDLE | OK |

Activity-specific physical assignments remain independently configurable. Existing Movie Activity/Kodi assignments are not changed by this integration default.

### Single-entity cleanup

The temporary `.osd_menu` native Button entity has been removed. The factory now registers exactly one first-class Symphony OSD Remote. Its existing `MENU` command uses the same guarded `GET /api/menu` then explicit open/close implementation; the temporary Button introduced no unique API behavior.

### Physical validation and two-page UI acceptance

The user confirmed that the first-class Symphony OSD Remote's physical commands work on the actual Unfolded Circle Remote. The earlier report of missing command receipts and an unavailable Remote is superseded.

The user also ran the updated integration on the physical Remote and visually accepted the two-page layout:

- **Page 1 — OSD:** BACK and MENU icon controls at the top; directional navigation pad with a dedicated OK center below.
- **Page 2 — Menu Controls:** large OPEN and CLOSE text controls.
- Both pages use the agreed 4×6 grid.
- All nine simple commands remain represented and the UI command bindings cover the complete command inventory.

The simulator's Remote entity support was implemented and simulator command-path validation passed. That evidence is separate from the actual Remote test.

This confirms the user-visible Remote command path and page rendering. It does not claim exhaustive testing of every API failure/edge case or physical Activity editor selection/widget/sequence workflow.

### Current implementation state

- Nine simple commands remain: `MENU_OPEN`, `MENU_CLOSE`, `UP`, `DOWN`, `LEFT`, `RIGHT`, `OK`, `BACK`, `MENU`.
- Remote 3 `MENU` → Symphony `MENU`; `HOME` is not mapped.
- The OSD Remote UI page and Activity command support are retained.
- No OSD state sensor is introduced.
- Runtime changes belong on `feature-validation` and are mirrored byte-for-byte to `tests-and-docs`; tests and engineering docs remain on `tests-and-docs`.
- No changes are made to `main`, no release/tag is created, and no ARM64 workflow is dispatched.


---


**Status:** Initial Remote implementation committed; automated validation in progress; live API/physical Remote validation pending  
**Recorded:** 14 December 2026  
**Target repository:** [joemacjr92/uc-intg-symphonyvp](https://github.com/joemacjr92/uc-intg-symphonyvp)

## Objective

Investigate and plan support for operating Symphony VP's native on-screen display (OSD) menu from the Unfolded Circle Remote through this integration. The intended capability is to open and close the native menu, navigate menu entries, select options, and observe menu state/events.

This document records the API contract supplied for the proposed work. It is a starting point for investigation, not a substitute for checking the current Symphony VP API documentation and behavior against the target device before implementation.

## Initial implementation checkpoint — 15 December 2026

The first implementation slice is now present on `feature-validation` and mirrored byte-for-byte to `tests-and-docs`:

- Exactly one first-class Remote entity is registered through the existing driver factory.
- The Remote advertises the nine agreed simple commands and one compact OSD screen page.
- Default physical short-press mappings are DPAD_UP/DOWN/LEFT/RIGHT → UP/DOWN/LEFT/RIGHT, DPAD_MIDDLE → OK, BACK → BACK, and HOME → MENU toggle.
- `MENU_OPEN` and `MENU_CLOSE` remain screen/Activity commands.
- Activity `send_cmd` and `send_cmd_sequence` requests are validated and routed through the same command handler.
- The shared API exception now retains an optional HTTP status code. Menu commands use a dedicated per-device lock, independent of profile/tuning writes.
- MENU reads `GET /api/menu` on each invocation and acts only when `open` is a boolean. Navigation requires a boolean `used` response and treats false/malformed results as failure.
- HTTP 503 and transport timeouts are never retried automatically. No fallback command or alternate-device routing is performed.
- No menu sensor or `/api/events` worker has been added. The existing `/api/live` telemetry path is unchanged.

This slice implements only the minimum user-supplied API contract needed for control. The full menu response, endpoint-specific status/body behavior, `used: false` semantics, and `/api/events` transport remain subject to live verification. Tests workflow [#387](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49566327404) passed all 97 tests, including the 14 new OSD tests, on exact code/test commit `4722cbe4e9085079bc25dee6003268f26af12a01`. Subsequent commits after that run are documentation-only and do not change the runtime or test files.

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

## Agreed Remote entity design — 14 December 2026

**Decision:** expose the native OSD through exactly one first-class Unfolded Circle **Remote entity**. Do not create a menu sensor, a separate menu button entity, or a second Remote. The Remote must be useful on its own and its commands must also be available to Activities.

### Why a Remote entity

The official Remote entity contract supports simple_commands, a default user_interface with pages, and an optional default button_mapping. Remote simple commands are also available to Activity configuration after the Remote entity is included in that Activity. Activity configuration can assign an included entity's commands to on-screen UI widgets, sequences, and Activity-specific physical-button actions.

Provide both a default physical-button mapping and a dedicated screen UI. The default mapping makes the standalone Symphony Remote immediately useful; it does not prevent an Activity from choosing different actions for its own physical buttons.

Initial default short-press mapping:

| Remote 3 physical button | Simple command |
|---|---|
| DPAD_UP | UP |
| DPAD_DOWN | DOWN |
| DPAD_LEFT | LEFT |
| DPAD_RIGHT | RIGHT |
| DPAD_MIDDLE | OK |
| BACK | BACK |
| MENU | MENU |

Do not map MENU_OPEN or MENU_CLOSE to physical buttons. They remain explicit screen/Activity commands. the dedicated Remote 3 MENU button invokes the integration-level MENU toggle; it does not send the raw API menu key.

Activity behavior remains independently configurable. For example, a Movies Activity can keep Kodi assigned to its physical buttons while exposing Symphony commands as screen widgets or sequence steps. Another Activity can assign Symphony commands to physical buttons if desired. Do not imply two entities can both own the same physical-button press in one Activity; each Activity selects its own action for each press type.

The Remote's dedicated UI page remains available for direct control, independent of Activity configuration.

### Remote commands

Expose these stable simple_commands IDs. The concise navigation IDs are intentional and match the agreed user-facing naming; do not add a MENU_ prefix to them.

| Simple command ID | Behavior |
|---|---|
| MENU_OPEN | Explicitly call POST /api/menu/open. |
| MENU_CLOSE | Explicitly call POST /api/menu/close. |
| UP | Send key up through POST /api/menu/key. |
| DOWN | Send key down. |
| LEFT | Send key left. |
| RIGHT | Send key right. |
| OK | Send key ok. |
| BACK | Send key back. |
| MENU | Integration-level menu toggle: read current state, then explicitly open or close. |

MENU is **not** a raw key: menu passthrough. It is the agreed toggle command. Keep the raw API menu key unexposed unless a separate need is established. MENU_OPEN and MENU_CLOSE remain available for deterministic Activity sequences.

The official API limits simple command names to 20 characters, disallows whitespace, and reserves the entity command names on, off, toggle, send_cmd, and send_cmd_sequence. All IDs above comply. Define both button_mapping and user_interface explicitly so the Remote does not need to infer either from command-name patterns.

### Direct Remote user interface

Provide one focused OSD page in the Remote entity's user_interface.pages:

- A prominent Menu toggle control, with explicit Open and Close controls available.
- A directional pad: Up, Down, Left, Right, and OK/Select.
- Back.

Use explicit icon/text items linked to the simple command IDs. The exact grid coordinates, icon identifiers, and visual polish are implementation details to validate in the physical Remote; keep the first version compact and touch-friendly. Supply the default physical mapping listed above in the same RemoteEntity definition.

### Toggle semantics and concurrency

The MENU command must not rely solely on cached state or assume the raw menu key toggles. On each invocation:

1. Fetch GET /api/menu and validate the verified open field.
2. If open is true, call the explicit close endpoint; if false, call the explicit open endpoint.
3. If the state request fails, is malformed, or leaves open/closed unknown, fail without sending an action.
4. Serialize menu operations within this integration so two rapid toggle requests cannot both act on the same stale snapshot.
5. Do not automatically replay an open/close operation after an ambiguous timeout/503. Refresh state for reconciliation, but do not assume that a refresh proves the original request was not applied.

This is a best-effort read-then-act toggle, not an atomic server-side toggle. Another controller can still change menu state between the GET and POST; document that race if the API offers no atomic toggle endpoint.

### State and events

No menu sensor is required or approved. Keep menu state internal to the Remote command implementation only as needed. Because MENU performs a fresh GET /api/menu before choosing its action, a continuously running /api/events consumer is not a prerequisite for correct toggle decisions.

Investigate and document GET /api/events transport/schema, but defer adding an event worker unless the verified API shows it is necessary for a user-visible requirement. Do not assume it is SSE. Preserve the existing /api/live telemetry consumer unchanged and independently managed.

### Framework and implementation references

- Official Remote entity API: https://unfoldedcircle.github.io/core-api/entities/entity_remote.html
- Official Activity command configuration guide: https://support.unfoldedcircle.com/hc/en-us/articles/13269248303516-How-to-create-an-activity
- Official physical button mapping behavior: https://support.unfoldedcircle.com/hc/en-us/articles/13214914883356-Button-mapping
- Existing integration reference (RemoteEntity, simple commands, UI pages, mapping and command handler): https://github.com/joemacjr92/uc-intg-monoprice-htp1/blob/main/intg_monoprice_htp1/remote.py
- Secondary reference (separate Remote command/UI definitions and focused command handling): https://github.com/JackJPowell/uc-intg-plex/blob/main/intg-plex/remote.py
- Pinned framework implementation reference: https://github.com/JackJPowell/ucapi-framework/blob/v1.10.0/ucapi_framework/entities/remote.py

### Known API-client design implication

The current shared API client converts non-success HTTP statuses into a generic SymphonyApiError message and does not retain the numeric status as structured data. Before menu handling is implemented, add a backwards-compatible way to inspect HTTP status (for example, a status attribute on the existing exception) so 409 and 503 can be handled deliberately without brittle message parsing. Preserve existing callers and the shared per-device aiohttp session. Menu commands should have their own serialization lock rather than silently coupling menu navigation to profile/tuning write serialization.


## Investigation questions

1. Confirm the complete `GET /api/menu` schema, including the truncated `delay`/`output` description, field types, optional fields, and representative closed/open responses.
2. Confirm `POST /api/menu/open`, `close`, and `key` request/response schemas, success status codes, and behavior for `used: false`.
3. Confirm whether `/api/events` is SSE, another streaming format, or a conventional response; document event names/payloads, sequence handling, reconnect behavior, and boot changes.
4. Determine whether menu state can be reliably reconstructed from `GET /api/menu` after startup, reconnect, event gaps, or a changed `boot_id`.
5. Confirm the agreed RemoteEntity design against the pinned framework and actual Remote firmware, especially Activity command availability and default UI page rendering.
6. No menu sensor is planned. Confirm that internal state reads are sufficient for the toggle command and that no event worker is needed for the initial feature.
7. Define behavior when the device is offline, menu is closed (409), menu service is unavailable/ambiguous (503), the key is unhandled, or the device reboots during event monitoring.
8. Assess key-repeat/long-press behavior, command serialization, rapid sequential presses, and duplicate suppression. Do not add retries for non-idempotent key commands without a documented safe contract.
9. Confirm that all requests use the existing configurable host/port and shared API-client/session/error-handling patterns.

## Implementation and validation plan

### Phase 1 — API contract verification and design

- Continue verifying the current Symphony VP API documentation and inspect the relevant implementation if available.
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



## Morning implementation plan — approved design direction, implementation not yet started

### Phase 0 — start-of-session verification

- Fetch and inspect live GitHub heads for main, feature-validation, and tests-and-docs; verify the current local worktree/branch before editing.
- Read docs/HANDOFF.md, docs/DECISIONS.md, docs/TESTING.md, and this document.
- Check the latest Tests workflow conclusion on the current tests-and-docs head. Do not dispatch the manual ARM64 Test Bundle without explicit approval.
- Confirm the Symphony VP device/API version and obtain the complete API documentation or live schema for /api/menu and /api/events. The web research did not locate a public authoritative Symphony VP API specification; the endpoint details remain the user-supplied initial contract.

### Phase 1 — close API uncertainties

- Capture closed and open GET /api/menu payloads, including types and nullability for open, owner, page, owners, seq, boot_id, delay, and output.
- Verify open/close/key status codes, bodies, used: false, and whether 409/503 apply to each operation or only key delivery.
- Inspect /api/events transport, event payloads, sequence/replay and reconnect semantics. Since no sensor is planned and toggle reads state directly, do not implement a background event worker unless a concrete requirement justifies it.
- Confirm the actual Remote Two/3 display rendering for a RemoteEntity default UI page and Activity command picker using the pinned ucapi-framework==1.10.0.

### Phase 2 — implement the Remote entity

- Runtime work only on feature-validation; mirror exact runtime files to tests-and-docs. Never implement runtime code on tests-and-docs or modify main.
- Add a RemoteEntity using the established HTP-1 pattern and framework v1.10.0.
- Register exactly one Remote entity through the existing driver entity-factory architecture.
- Provide the nine agreed simple commands, a dedicated compact OSD page, and the explicit default physical-button mapping listed above.
- Route direct Remote UI commands and Activity commands through one validated command handler and the same device/API methods.
- Implement explicit open/close and key operations. Implement MENU as a serialized GET-state-then-open/close operation; unknown state must fail without acting.
- Add structured HTTP status handling without breaking existing API-client error behavior. Preserve the existing configurable device HTTP port and shared session.
- Keep the menu implementation independent of the existing /api/live telemetry stream and existing profile/tuning write lock.

### Phase 3 — automated tests

- Remote entity creation, one-entity registration, command inventory, UI page definitions, and absence of physical button mappings.
- Each command routes to the correct endpoint and payload.
- Toggle open/closed branches, state-read failure/malformed state, serialization of rapid toggles, and ambiguous action failure without automatic replay.
- 409 closed-menu handling; 503/timeout ambiguity; no duplicate key or fallback routing.
- Verify used: true and documented used: false behavior.
- Existing API-client tests remain green; status-code additions preserve existing callers.
- Keep tests and CI only on tests-and-docs.

### Phase 4 — Remote/Activity validation

- Direct Remote: verify the page renders and all directional/select/back/open/close/toggle controls operate the OSD.
- Activity: include the Symphony Remote entity and confirm its commands appear in the Activity command picker and can be assigned to an Activity UI widget and sequence.
- Verify a Movies Activity can retain Kodi on its physical buttons while Symphony commands remain available as UI widgets/sequences; also verify the user can assign Symphony commands to physical buttons in another Activity if desired.
- Verify the default mapping works in the standalone Remote and that Activity-specific configuration can retain Kodi on the Movies Activity physical buttons while exposing Symphony commands as screen widgets/sequences.
- Test rapid presses, menu closed, device offline, service unavailable, and reboot/reconnect behavior.
- Record unit/CI, package, simulator, physical Remote, and live-device evidence separately.

### Acceptance criteria

- Exactly one first-class Remote entity; no menu sensor or separate button entities.
- The nine stable command IDs above are available to Activities.
- Direct Remote UI and Activity execution use the same command path.
- The Remote supplies the agreed default physical-button mapping, while Activity-specific physical assignments remain configurable independently.
- MENU toggles using a fresh validated menu-state read and explicit open/close; it does not send the raw menu key.
- Unknown state and ambiguous outcomes never trigger blind retries or duplicate actions.
- Existing integration behavior, shared session, configurable HTTP port, and /api/live telemetry remain intact.
- Automated tests pass, followed by separately recorded Remote and live-device validation.

## Acceptance criteria to finalize before implementation

- The minimum control contract is implemented defensively; remaining response/event details are verified against the live device before declaring API validation complete.
- The chosen Remote interaction model is supported by the installed Unfolded Circle framework; both default button mapping and user-interface pages are explicitly defined.
- Open, close, navigation, and state feedback work reliably against the live device.
- Menu state/event monitoring recovers correctly from disconnects and device reboot, if supported by the verified API contract.
- HTTP 409 and 503 are handled safely; a 503 never causes blind replay or fallback key delivery.
- Automated tests cover success and failure behavior, and physical Remote/live-device validation is recorded separately.
- Existing integration functionality and the configurable API port remain intact.

## Scope boundaries and cautions

- Runtime implementation is approved to begin on feature-validation. API response details not yet verified must remain explicitly guarded and must not be guessed.
- Do not modify `main` during feature development.
- Runtime changes belong on `feature-validation`; tests and engineering documentation belong on `tests-and-docs`. Mirror runtime files byte-for-byte between those two branches.
- Never merge `tests-and-docs` wholesale into a runtime branch.
- Do not create a release, tag, or publish assets without explicit approval.

## Source completeness note

The initial user-provided API description ended mid-sentence in the menu-state field list, immediately after mentioning `delay` and `output`. The remainder must be supplied or independently verified before the schema/event portions of this plan are treated as complete.


---

## Implementation and current validation status — 15 December 2026

This section supersedes the earlier planning statements above that the Remote implementation had not started.

### Implemented

- The native OSD Remote is implemented and registered through the driver's existing entity factory.
- Its commands, safe MENU toggle, key routing, dedicated UI page, and agreed default physical mapping are in place.
- Remote state is initialized as UNKNOWN and synchronized with device connection updates. The command callback accepts the pinned UCAPI callback's WebSocket argument while retaining compatibility with three-argument test calls.
- The Remote physical-button path is still **not working in the user's physical Remote**. The earlier state/callback corrections did not resolve the observed issue. Do not call this physically validated.
- As a temporary workaround/diagnostic, a separate native Button entity named **Menu** has been added. Its `PUSH` command uses the same guarded `toggle_menu()` device method. It is not a replacement for the Remote entity and does not expose navigation keys.

### Latest commits and CI

- `feature-validation` runtime: `6230a4094810a0944a978edc7ffbf14be701fbcf`.
- `tests-and-docs` runtime mirror: `7c2c832a287f579c1cf560809573fd31e1c251d7`.
- Four new Button entity tests: `ebf546674ed91e706305476066c51aabd94b548`.
- Tests workflow #397 passed compilation and all **108 tests** on that exact tests commit: https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49578761255
- Runtime source file `intg_symphonyvp/remote.py` was checked byte-identical between runtime and tests/docs branches.

### Physical validation checklist

1. Install/pull the latest `feature-validation` build and restart the integration.
2. Confirm the new native Button entity is present and available.
3. Add it to an Activity. With the OSD closed, PUSH should open it; PUSH again should close it.
4. Confirm logs contain the Button PUSH receipt and success/failure result.
5. If the button is missing/unavailable, inspect registration and sync state first. If available but action fails, inspect the menu state GET and open/close API response.
6. Keep the Remote entity installed and capture its state and Core command-dispatch evidence separately.

The successful automated suite does not prove the button has been installed or exercised on the physical Remote. Physical Remote and live Symphony VP validation remain outstanding.

### Next decision

After physical testing, decide whether the temporary Menu Button is only a diagnostic bridge, should remain as an optional permanent shortcut, or can be removed once Remote physical dispatch is repaired. Do not remove it or change Remote mappings before user validation.


---

## Simulator audit and physical-validation status — 15 December 2026

The local Symphony VP Cube cannot currently be brought up, so physical validation is paused. The temporary Menu Button has **not** been proven on the physical Remote; do not mark its visibility, availability, open/close behavior, or logs as passed. The native Remote physical dispatch issue remains unresolved.

A review of [`joemacjr92/uc-simulator`](https://github.com/joemacjr92/uc-simulator), branch `feature/number-entity-support`, commit `736ee5c74682a65745eb0db4e387d9d4265f841f`, found that it advertises `remote` as a supported entity type but does not implement Remote entity handling. There is no Remote model, Remote command builder, Remote UI, dynamic Remote registration, or Remote command dispatch. Its implemented entity paths include Button, Switch, and Number (plus Sensor/Select handling in initial loading).

Button support is real and separate: it has a `ButtonEntity` model, Push UI, `build_button_command()`, and dispatch. Therefore Button simulator success cannot be treated as Remote simulator coverage. This is a simulator gap, not proof of the physical Remote root cause.

The next Remote investigation should audit the pinned UCAPI/Core Remote contract (entity registration, supported state values, command inventory, button mapping, callback signature, and actual command payload) before changing the integration. Simulator Remote support should be developed in a separate workstream. Even after that work, simulator success will not replace physical Core validation.

---

## Current status and next task — 15 December 2026

This is the authoritative current checkpoint. Earlier investigation notes in this document are historical and are superseded wherever they describe a missing simulator Remote implementation, unresolved physical Remote dispatch, or the temporary diagnostic Button as current.

### Completed and validated

- The Symphony integration exposes one native OSD Remote entity.
- The Remote 3's actual `GET /api/cfg/device/button_layout` response confirms its dedicated hamburger button identifier is `MENU` (icon `uc:menu`, display name `Menu`).
- The integration default maps Remote 3 `MENU` to Symphony `MENU`; `HOME` is deliberately left unmapped.
- `BACK` maps to `BACK`; D-pad directions map to `UP/DOWN/LEFT/RIGHT`; `DPAD_MIDDLE` maps to `OK`.
- The temporary `.osd_menu` ButtonEntity, its registration, and its dedicated tests have been removed. The factory registers exactly one Remote. No OSD state sensor is planned.
- The user has physically tested the Symphony Remote buttons successfully.
- The user has now run the updated UC Simulator against the integration and reports that the Remote implementation works as expected.
- Tests workflow #414 passed compilation and all 105 tests on the then-current `tests-and-docs` test commit. The Remote runtime file was verified byte-identical across `feature-validation` and `tests-and-docs`.
- No change has been made to `main`; no release, tag, or manual ARM64 workflow was created.

### Current native Remote UI implementation

The existing `UI_PAGES` definition is already a single page named `OSD` with a 4-column × 6-row grid. It currently uses nine `type: text` items:

- MENU spans the entire top row.
- OPEN and CLOSE occupy the second row.
- UP / LEFT / OK / RIGHT / DOWN form a D-pad in the middle rows.
- BACK spans the entire bottom row.

This is only the initial functional layout. The next task is to redesign the on-screen page, not to revisit Remote command dispatch or physical button mapping.

### Next task: agree on a polished 4×6 layout

The user's intended direction is:
- Keep a 4×6 grid.
- Put BACK and MENU at the top.
- Use the five D-pad controls (UP, LEFT, OK, RIGHT, DOWN) in the bottom portion, arranged as a recognizable directional cross.
- Inspect how the pinned UCAPI / ucapi-framework code represents UI item types, icons, labels, locations, sizes, pages, and grid dimensions before proposing exact coordinates.
- Review examples from other integrations and confirm what Core/Remote 3 actually renders.
- Decide whether OPEN and CLOSE remain visible as separate controls, are placed elsewhere, or are omitted from the main screen. Do not silently remove commands; they remain available to Activities/simple-command integrations even if not shown on the dedicated page.
- Prefer clear directional icons if supported by the pinned library and device; confirm supported icon identifiers rather than guessing. Consider labels/accessibility and simulator rendering.
- The simulator's successful command-path test does not automatically prove pixel-perfect UI rendering on Remote 3. Keep simulator UI evidence and physical Remote display evidence distinct.

No implementation until the user agrees on the proposed layout. Do not alter command IDs, API behavior, physical mappings, Activity mappings, or add an OSD state sensor as part of the UI-only task unless separately approved.


---

## Approved two-page Remote UI layout — 15 December 2026

The user approved the two-page design and the layout is now implemented.

### Page 1 — Navigation

- 4 columns × 6 rows; page ID `navigation`, display name `OSD`.
- Top row: BACK and MENU, each an icon button spanning 2×1 cells.
- Directional cross: UP (2×1), LEFT (1×2), OK (2×2), RIGHT (1×2), DOWN (2×1).
- Icons: `uc:back`, `uc:menu`, `uc:up-arrow-bold`, `uc:left-arrow`, `uc:check`, `uc:right-arrow`, `uc:down-arrow-bold`.

### Page 2 — Menu Controls

- 4 columns × 6 rows; page ID `menu_controls`, display name `Menu Controls`.
- OPEN and CLOSE are text buttons, each 2×2 cells, centered side by side.
- These remain available as explicit deterministic controls, but are moved off the primary navigation page because MENU already provides the usual toggle.

### Scope and validation

- Only `UI_PAGES` changed in runtime `intg_symphonyvp/remote.py`.
- All nine simple command IDs and their dispatch behavior are unchanged.
- Physical button mappings, Activity behavior, API behavior, entity count, and no-sensor decision are unchanged.
- Runtime was updated on `feature-validation` and mirrored byte-for-byte to `tests-and-docs`; both branches have the same runtime blob SHA `588ab85350e3e347c17249277caf8d61dc794e9d`.
- A focused regression test asserts both 4×6 pages, item types, icons/text, exact coordinates, dimensions, and complete nine-command UI coverage.
- Automated tests/CI, simulator command validation, and actual Remote 3 visual rendering remain separate evidence. The simulator's command support does not establish the rendered page appearance; confirm page swiping and visual proportions on the physical Remote 3.


---

## Symphony VP v0.9.4 — direct Dashboard overlay API (16 December 2026)

The user identified the Symphony VP v0.9.4 release and asked whether its Dashboard can be launched directly through the API. The release source, API documentation, implementation, and tests were inspected.

### Verified API contract

The v0.9.4 API exposes direct open/close operations for the native on-screen Dashboard overlay:

- `POST /api/menu/open` with JSON body `{"page":"dashboard"}` opens the box's Dashboard.
- `POST /api/menu/close` closes the currently open overlay.
- `GET /api/menu` can be used to inspect menu/overlay state.

The Dashboard overlay displays the same general signal/readings/graph information as the Dashboard page, but it is rendered on-screen over the video. It is **not** the integration's existing browser-based Web View and does not launch a browser.

### Source verification

Inspected Symphony VP repository `alexscotti/symphonyvp`, tag `v0.9.4`:

- `docs/api.md`, API section for menu open/close (around lines 454–456), explicitly documents `{"page":"dashboard"}` and states that the Dashboard does not use the normal Menu Timeout.
- `src/vpapi/vpapi.py`, `Menus.open()` (around lines 2412–2415), handles the special case where `owner` is omitted and `page == "dashboard"`, then requests the OSD box Dashboard.
- The route dispatcher maps `POST /api/menu/open` to that handler and `POST /api/menu/close` to the close handler.
- `tests/test_menu.py`, `test_open_the_dashboard` (around lines 878–884), calls the endpoint with `{"page":"dashboard"}`, checks the successful response and menu-opened event, and verifies that it does not time out automatically. The test then closes it with Back.

Reference links:
- [Symphony VP v0.9.4 API documentation](https://github.com/alexscotti/symphonyvp/blob/v0.9.4/docs/api.md)
- [Symphony VP v0.9.4 implementation](https://github.com/alexscotti/symphonyvp/blob/v0.9.4/src/vpapi/vpapi.py)
- [Symphony VP v0.9.4 menu tests](https://github.com/alexscotti/symphonyvp/blob/v0.9.4/tests/test_menu.py)

### Proposed integration scope

Add two explicit commands to the existing first-class Symphony OSD Remote:

- `DASHBOARD_OPEN` → `POST /api/menu/open`, body `{"page":"dashboard"}`.
- `DASHBOARD_CLOSE` → `POST /api/menu/close`.

These are proposed command IDs for implementation; they have not yet been added to runtime code or approved as a final UI layout.

Keep them as separate deterministic open/close commands rather than a toggle. Do not create another Remote entity or an OSD state sensor. Preserve the existing nine menu commands, physical button mappings, Activity behavior, and two-page OSD layout unless a separate UI change is approved. The commands can be exposed as simple commands for Activities even if their eventual on-screen placement is decided separately.

### Implementation and validation plan

1. Implement the API calls in the shared Symphony VP device/API layer, following the existing menu API patterns and response/error handling.
2. Add `DASHBOARD_OPEN` and `DASHBOARD_CLOSE` to the existing OSD Remote simple-command dispatch.
3. Add unit tests for exact method, path, JSON body, successful responses, API failures, and command dispatch.
4. Mirror every runtime change byte-for-byte from `feature-validation` to `tests-and-docs`; add tests and documentation only on `tests-and-docs`.
5. Run the authoritative Tests workflow, then validate through the UC Simulator and on the physical Remote against Symphony VP v0.9.4.
6. Keep CI, simulator, physical Remote, and live Symphony VP validation evidence separate.

No integration runtime changes have been made for this feature yet.


---

## Dashboard Toggle extension — 16 December 2026

The Dashboard overlay now has a requested third command, DASHBOARD_TOGGLE, alongside the deterministic DASHBOARD_OPEN and DASHBOARD_CLOSE commands.

The v0.9.4 GET /api/menu response identifies the Dashboard using open: true and page: "dashboard". Do not interpret open: true by itself as Dashboard state. A regular controller page reports its page name; the box's own first page can report page: null.

Toggle policy:
- Dashboard displayed: close with POST /api/menu/close.
- Menu closed or another OSD page displayed: open Dashboard with POST /api/menu/open, body {"page":"dashboard"}.
- Opening Dashboard from another OSD page replaces that page; closing Dashboard does not restore the previous page. The upstream vposd.Menu.open_dashboard() implementation sets Dashboard as the active page and clears the page stack.
- Missing/malformed/inconsistent state or failed state reads must fail without acting.
- The complete GET-then-POST operation is serialized under the existing menu lock. Do not retry ambiguous 503/timeouts.

The visible Dashboard Toggle control is placed at the top of the existing Menu Controls Remote page. Deterministic OPEN/CLOSE remain below it. No additional Remote entity or OSD state sensor is introduced.

See DECISIONS.md, HANDOFF.md, and TESTING.md for the implementation and validation record.

### Dashboard Toggle validation result

Tests workflow [#49929294547](https://github.com/joemacjr92/uc-intg-symphonyvp/actions/runs/49929294547) passed compilation and all 120 unit tests on tests-and-docs commit fbe33772ea320b9d4b5c60d04e2badb7486d2e6d. All 17 runtime files match byte-for-byte between feature-validation and tests-and-docs. UC Simulator and physical Remote/live-device validation remain outstanding.
