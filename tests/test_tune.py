"""Tests for schema-driven Symphony profile and tune entities."""
import asyncio
import copy
import unittest
from unittest.mock import PropertyMock, patch

from ucapi import StatusCodes
from ucapi.button import Commands as ButtonCommands
from ucapi.select import Attributes as SelectAttributes, Commands as SelectCommands, States as SelectStates
from ucapi.number import (
    Commands as NumberCommands, DisplayMode, Options as NumberOptions, States as NumberStates,
)
from ucapi_framework import ButtonEntity
from ucapi_framework import NumberEntity, SelectEntity

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.device import SymphonyVPDevice
from intg_symphonyvp.tune import (
    SymphonyProfileSelect, SymphonyTuneNumber, SymphonyTuneSelect, SymphonyProcessorSelect,
    _visible, create_tune_entities, SymphonyCompareButton,
)


SCHEMA = {
    "profile": [
        {"key": "curve", "label": "Curve", "type": "choice",
         "choices": [["spline", "Spline"], ["bt2390", "BT.2390"]], "default": "spline"},
        {"key": "brightness", "label": "Brightness", "type": "number",
         "min": -2, "max": 2, "step": 0.25, "unit": "EV", "default": 0},
        {"key": "conditional", "label": "Conditional", "type": "number",
         "min": 0, "max": 10, "step": 1, "when": {"curve": ["spline"]}},
        {"key": "display_peak", "label": "Display Peak", "type": "number",
         "min": 20, "max": 4000, "step": 1, "stops": [20, 30, 48, 100, 200]},
    ],
}
SETTINGS = {
    "active_profile": "p1",
    "profiles": [
        {"id": "p1", "name": "Cinema", "curve": "spline", "brightness": 0.5, "conditional": 3},
        {"id": "p2", "name": "Cinema", "curve": "bt2390", "brightness": 0, "conditional": 0},
    ],
}


class FakeDevice:
    is_connected = True
    schema = SCHEMA

    def __init__(self):
        self.settings = copy.deepcopy(SETTINGS)
        self.compare_toggles = 0

    @property
    def profiles(self):
        return list(self.settings["profiles"])

    @property
    def active_profile(self):
        return next(p for p in self.profiles if p["id"] == self.settings["active_profile"])

    async def set_active_profile(self, profile_id):
        self.settings["active_profile"] = profile_id
        return True

    async def set_profile_value(self, key, value):
        self.active_profile[key] = value
        return True

    async def toggle_compare(self):
        self.compare_toggles += 1
        return True


class TuneEntityTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.patches = [
            patch.object(SelectEntity, "subscribe_to_device", lambda *_: None),
            patch.object(NumberEntity, "subscribe_to_device", lambda *_: None),
            patch.object(ButtonEntity, "subscribe_to_device", lambda *_: None),
        ]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)
        self.config = SymphonyVPConfig("test", "Test VP", "vp.local")
        self.device = FakeDevice()

    def test_factory_builds_controls_from_schema(self):
        entities = create_tune_entities(self.config, self.device)
        self.assertEqual(len(entities), 5)
        self.assertIsInstance(entities[0], SymphonyProfileSelect)
        self.assertEqual(sum(isinstance(e, SymphonyTuneSelect) for e in entities), 1)
        self.assertEqual(sum(isinstance(e, SymphonyTuneNumber) for e in entities), 2)
        display_peak = next(e for e in entities
                            if isinstance(e, SymphonyTuneNumber)
                            and e._entry.get("key") == "display_peak")
        self.assertEqual((display_peak._minimum, display_peak._maximum, display_peak._step),
                         (20, 4000, 1))
        self.assertEqual(display_peak.options[NumberOptions.DISPLAY_MODE], DisplayMode.STEPPER)
        self.assertEqual(display_peak.options[NumberOptions.UNIT], "nits")

    def test_factory_skips_numeric_schema_entries_with_invalid_steps(self):
        device = FakeDevice()
        device.schema = {
            "profile": [
                {"key": "brightness", "label": "Brightness", "type": "number",
                 "min": -2, "max": 2, "step": 0},
            ],
            "processor": [],
        }
        entities = create_tune_entities(self.config, device)
        self.assertFalse(any(isinstance(entity, SymphonyTuneNumber) for entity in entities))
        with self.assertRaisesRegex(ValueError, "Invalid numeric schema"):
            SymphonyTuneNumber(self.config, device, device.schema["profile"][0])

    async def test_compare_button_uses_toggle_command(self):
        entities = create_tune_entities(self.config, self.device)
        compare = next(entity for entity in entities
                       if isinstance(entity, SymphonyCompareButton))
        result = await compare._handle_command(compare, ButtonCommands.PUSH, None)
        self.assertEqual(result, StatusCodes.OK)
        self.assertEqual(self.device.compare_toggles, 1)

    async def test_factory_builds_controls_from_persisted_schema_cache(self):
        config = SymphonyVPConfig(
            "cached", "Cached VP", "127.0.0.1", schema_cache=copy.deepcopy(SCHEMA)
        )
        device = SymphonyVPDevice(config)
        try:
            self.assertEqual(device.schema, SCHEMA)
            entities = create_tune_entities(config, device)
            brightness = [
                entity for entity in entities
                if isinstance(entity, SymphonyTuneNumber)
                and entity._entry.get("key") == "brightness"
            ]
            self.assertEqual(len(brightness), 1)
        finally:
            await device.disconnect()

    async def test_display_peak_accepts_continuous_values_within_bounds(self):
        entity = next(e for e in create_tune_entities(self.config, self.device)
                      if isinstance(e, SymphonyTuneNumber)
                      and e._entry.get("key") == "display_peak")
        result = await entity._handle_command(
            entity, NumberCommands.SET_VALUE, {"value": 1234}
        )
        self.assertEqual(result, StatusCodes.OK)
        self.assertEqual(self.device.active_profile["display_peak"], 1234)

    async def test_display_peak_rejects_values_outside_schema_limits(self):
        entity = next(e for e in create_tune_entities(self.config, self.device)
                      if isinstance(e, SymphonyTuneNumber)
                      and e._entry.get("key") == "display_peak")
        for value in (0, 19, 4001, 5000):
            result = await entity._handle_command(
                entity, NumberCommands.SET_VALUE, {"value": value}
            )
            self.assertEqual(result, StatusCodes.BAD_REQUEST)

    async def test_display_peak_increment_decrement_uses_one_nit_and_clamps(self):
        device = SymphonyVPDevice(self.config)
        device._schema = {
            "profile": [{"key": "display_peak", "type": "number",
                         "min": 20, "max": 4000, "step": 1,
                         "stops": [20, 100, 1000]}],
            "processor": [],
        }
        device._settings = {
            "active_profile": "p1",
            "profiles": [{"id": "p1", "name": "Cinema", "display_peak": 3999}],
        }
        device.push_update = lambda: None
        writes = []

        async def request(method, path, payload):
            self.assertEqual((method, path), ("PATCH", "/api/profiles/p1"))
            writes.append(payload["display_peak"])
            device._settings["profiles"][0]["display_peak"] = payload["display_peak"]
            return copy.deepcopy(device._settings)

        device._client.request = request
        entry = device.schema["profile"][0]
        entity = SymphonyTuneNumber(self.config, device, entry)
        try:
            with patch.object(
                SymphonyVPDevice, "is_connected", new_callable=PropertyMock, return_value=True
            ):
                results = [
                    await entity._handle_command(entity, NumberCommands.INCREMENT, None),
                    await entity._handle_command(entity, NumberCommands.INCREMENT, None),
                    await entity._handle_command(entity, NumberCommands.DECREMENT, None),
                ]
                device._settings["profiles"][0]["display_peak"] = 0
                results.extend([
                    await entity._handle_command(entity, NumberCommands.DECREMENT, None),
                    await entity._handle_command(entity, NumberCommands.INCREMENT, None),
                ])
            self.assertEqual(results, [StatusCodes.OK] * 5)
            self.assertEqual(writes, [4000, 4000, 3999, 20, 21])
        finally:
            await device.disconnect()

    async def test_profile_selector_disambiguates_duplicate_names(self):
        entity = SymphonyProfileSelect(self.config, self.device)
        updates = []
        entity.update = updates.append
        await entity.sync_state()
        self.assertEqual(updates[-1][SelectAttributes.STATE], SelectStates.ON)
        self.assertEqual(updates[-1][SelectAttributes.OPTIONS], ["Cinema (p1)", "Cinema (p2)"])
        result = await entity._handle_command(entity, SelectCommands.SELECT_OPTION,
                                              {"option": "Cinema (p2)"})
        self.assertEqual(result, StatusCodes.OK)
        self.assertEqual(self.device.settings["active_profile"], "p2")

    async def test_choice_entity_writes_schema_value(self):
        entity = SymphonyTuneSelect(self.config, self.device, SCHEMA["profile"][0])
        entity.update = lambda _attributes: None
        await entity.sync_state()
        result = await entity._handle_command(entity, SelectCommands.SELECT_OPTION,
                                              {"option": "BT.2390"})
        self.assertEqual(result, StatusCodes.OK)
        self.assertEqual(self.device.active_profile["curve"], "bt2390")

    async def test_number_entity_applies_schema_step(self):
        entity = SymphonyTuneNumber(self.config, self.device, SCHEMA["profile"][1])
        result = await entity._handle_command(entity, NumberCommands.SET_VALUE, {"value": 0.62})
        self.assertEqual(result, StatusCodes.OK)
        self.assertEqual(self.device.active_profile["brightness"], 0.5)

    async def test_concurrent_brightness_increments_are_serialized(self):
        schema = {
            "profile": [
                {"key": "brightness", "type": "number", "min": -2, "max": 2, "step": 0.25}
            ],
            "processor": [],
        }
        device = SymphonyVPDevice(self.config)
        device._schema = schema
        device._settings = {
            "active_profile": "p1",
            "profiles": [{"id": "p1", "name": "Cinema", "brightness": 0.5}],
        }
        device.push_update = lambda: None
        writes = []

        async def request(method, path, payload):
            await asyncio.sleep(0.01)
            self.assertEqual((method, path), ("PATCH", "/api/profiles/p1"))
            writes.append(payload["brightness"])
            device._settings["profiles"][0]["brightness"] = payload["brightness"]
            return copy.deepcopy(device._settings)

        device._client.request = request
        entity = SymphonyTuneNumber(self.config, device, schema["profile"][0])
        try:
            with patch.object(
                SymphonyVPDevice, "is_connected", new_callable=PropertyMock, return_value=True
            ):
                results = await asyncio.gather(*[
                    entity._handle_command(
                        entity, NumberCommands.INCREMENT, {"step": 0.25}
                    )
                    for _ in range(5)
                ])
            self.assertEqual(results, [StatusCodes.OK] * 5)
            self.assertEqual(len(writes), 5)
            self.assertEqual(writes[-1], 1.75)
            self.assertEqual(device.active_profile["brightness"], 1.75)
        finally:
            await device.disconnect()

    async def test_failed_adjustment_releases_write_lock(self):
        schema = {
            "profile": [
                {"key": "brightness", "type": "number", "min": -2, "max": 2, "step": 0.25}
            ],
            "processor": [],
        }
        device = SymphonyVPDevice(self.config)
        device._schema = schema
        device._settings = {
            "active_profile": "p1",
            "profiles": [{"id": "p1", "name": "Cinema", "brightness": 0.5}],
        }
        device.push_update = lambda: None
        attempts = 0

        async def request(_method, _path, payload):
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise RuntimeError("simulated API write failure")
            device._settings["profiles"][0]["brightness"] = payload["brightness"]
            return copy.deepcopy(device._settings)

        device._client.request = request
        entity = SymphonyTuneNumber(self.config, device, schema["profile"][0])
        try:
            with patch.object(
                SymphonyVPDevice, "is_connected", new_callable=PropertyMock, return_value=True
            ):
                failed = await entity._handle_command(
                    entity, NumberCommands.INCREMENT, {"step": 0.25}
                )
                self.assertEqual(failed, StatusCodes.SERVER_ERROR)
                self.assertFalse(device._write_lock.locked())
                succeeded = await entity._handle_command(
                    entity, NumberCommands.INCREMENT, {"step": 0.25}
                )
            self.assertEqual(succeeded, StatusCodes.OK)
            self.assertEqual(attempts, 2)
            self.assertEqual(device.active_profile["brightness"], 0.75)
        finally:
            await device.disconnect()

    async def test_number_entity_rejects_out_of_range_value(self):
        entity = SymphonyTuneNumber(self.config, self.device, SCHEMA["profile"][1])
        result = await entity._handle_command(entity, NumberCommands.SET_VALUE, {"value": 3})
        self.assertEqual(result, StatusCodes.BAD_REQUEST)

    async def test_when_dependency_controls_availability(self):
        entity = SymphonyTuneNumber(self.config, self.device, SCHEMA["profile"][2])
        updates = []
        entity.set_attributes = lambda **kwargs: updates.append(kwargs)
        await entity.sync_state()
        self.assertEqual(updates[-1]["state"], NumberStates.ON)
        self.device.active_profile["curve"] = "bt2390"
        await entity.sync_state()
        self.assertEqual(updates[-1]["state"], NumberStates.UNAVAILABLE)

    def test_when_supports_scalar_and_list_values(self):
        self.assertTrue(_visible({"when": {"curve": "spline"}}, self.device.active_profile))
        self.assertFalse(_visible({"when": {"curve": "bt2390"}}, self.device.active_profile))
        self.assertTrue(_visible({"when": {"curve": ["spline", "bt2390"]}},
                                 self.device.active_profile))


if __name__ == "__main__":
    unittest.main()
