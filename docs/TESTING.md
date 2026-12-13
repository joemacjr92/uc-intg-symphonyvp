# Validation and Test Plan

## Current baseline

The implementation contains native sensors, curated profile and processor controls, a Compare button, configurable HTTP port setup, and a shared SSE status client.

The last recorded successful CI run was GitHub Actions run #19 (ID `49151239780`), which passed source compilation and the unit tests for commit `986e38e6f615835ea41abe88176aef9e08ceb48a`. A later README-only commit was made after that run. Run CI again for the current branch head before calling the latest revision CI-verified.

No simulator or live-device validation is implied by that CI result.

## Automated checks

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python -m compileall -q intg_symphonyvp tests
python -m unittest discover -s tests -v
```

GitHub Actions performs the same dependency installation, compilation, and unittest discovery on Python 3.11.

## Simulator validation checklist

- Integration starts and discovers the configured device.
- All expected sensors register and display meaningful values.
- Profile selector options and active profile synchronize correctly.
- Display Peak presents the discrete schema stops (not a continuous slider).
- Curve, Brightness, Dark Scene Boost, Mode, Fixed Source Peak, and Target Colour Space/Output Mode appear when supported by the device schema.
- Conditional controls respond to mode/profile changes and do not remain actionable when their `when` condition is false.
- Processor controls display their current values and valid choices.
- Compare is available while connected and invokes the expected action.
- Disconnected state is reflected consistently by sensors and controls.

## Live-device validation checklist

Test against the actual Symphony VP. Record firmware/API version, Remote/simulator version, selected profile, and the exact control/action tested.

- Select a different profile and confirm the device and integration both reflect it.
- Change each exposed profile setting individually; confirm the API accepts the write and the value survives a refresh/reconnect.
- Change processor settings individually; confirm `PATCH /api/processor` succeeds and returned settings update the entities.
- Exercise Dynamic/Static mode and verify Fixed Source Peak visibility/availability follows the actual schema dependency.
- Exercise processor Look-ahead mode/unit/value dependencies and verify only applicable controls are available.
- Press Compare and confirm the documented 30-second temporary bypass behavior.
- Confirm SSE telemetry updates without rapid repeated `/api/status` polling.
- Test a non-default HTTP port and verify setup, connection, and reconnect behavior.

## Reporting

Report each item using one of: Not tested, Pass, Fail, or Blocked. Include logs/API response evidence for failures. Never promote an item from automated-test status to live-device verified based only on a passing unit test.
