"""Tests for Symphony setup validation and configured-port persistence."""
import unittest
from unittest.mock import AsyncMock, patch

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.setup_flow import SymphonyVPSetupFlow


class SetupFlowTests(unittest.IsolatedAsyncioTestCase):
    def make_flow(self):
        flow = object.__new__(SymphonyVPSetupFlow)
        flow._add_mode = True
        return flow

    async def test_custom_port_is_probed_and_persisted(self):
        flow = self.make_flow()
        with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock(return_value=None)) as probe:
            result = await flow.query_device({"name": "Cinema VP", "host": "vp.local", "port": "8088"})
        self.assertIsInstance(result, SymphonyVPConfig)
        self.assertEqual(result.port, 8088)
        self.assertEqual(result.name, "Cinema VP")
        probe.assert_awaited_once_with("vp.local", 8088)

    async def test_default_port_and_blank_name_fallback(self):
        flow = self.make_flow()
        with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock(return_value=None)):
            result = await flow.query_device({"host": "vp.local"})
        self.assertEqual(result.port, 80)
        self.assertEqual(result.name, "Symphony VP")

    async def test_invalid_port_is_rejected_before_probe(self):
        flow = self.make_flow()
        with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock()) as probe:
            result = await flow.query_device({"host": "vp.local", "port": "8080.5"})
        self.assertNotIsInstance(result, SymphonyVPConfig)
        probe.assert_not_awaited()
