"""Tests for Symphony setup validation and configured-port persistence."""
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from intg_symphonyvp.config import SymphonyVPConfig
from intg_symphonyvp.setup_flow import SymphonyVPSetupFlow
from intg_symphonyvp.web_control.settings import WebControlSettings


class SetupFlowTests(unittest.IsolatedAsyncioTestCase):
    def make_flow(self):
        flow = object.__new__(SymphonyVPSetupFlow)
        flow._add_mode = True
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        flow.config = SimpleNamespace(data_path=temp_dir.name)
        return flow

    async def test_custom_port_is_probed_and_persisted(self):
        flow = self.make_flow()
        with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock(return_value=None)) as probe:
            result = await flow.query_device({"name": "Cinema VP", "host": "vp.local", "port": "8088"})
        self.assertIsInstance(result, SymphonyVPConfig)
        self.assertEqual(result.port, 8088)
        self.assertEqual(result.name, "Cinema VP")
        self.assertEqual(WebControlSettings(flow.config.data_path).load_port(), 9990)
        probe.assert_awaited_once_with("vp.local", 8088)

    async def test_default_port_and_blank_name_fallback(self):
        flow = self.make_flow()
        with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock(return_value=None)):
            result = await flow.query_device({"host": "vp.local"})
        self.assertEqual(result.port, 80)
        self.assertEqual(result.name, "Symphony VP")

    async def test_custom_dashboard_port_is_persisted_integration_wide(self):
        flow = self.make_flow()
        with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock(return_value=None)):
            result = await flow.query_device({
                "host": "vp.local", "port": "80", "webview_port": "8123"
            })
        self.assertIsInstance(result, SymphonyVPConfig)
        self.assertEqual(WebControlSettings(flow.config.data_path).load_port(), 8123)

    async def test_invalid_dashboard_port_is_rejected_before_probe(self):
        flow = self.make_flow()
        with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock()) as probe:
            result = await flow.query_device({
                "host": "vp.local", "port": "80", "webview_port": "65536"
            })
        self.assertNotIsInstance(result, SymphonyVPConfig)
        probe.assert_not_awaited()

    async def test_invalid_port_is_rejected_before_probe(self):
        flow = self.make_flow()
        with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock()) as probe:
            result = await flow.query_device({"host": "vp.local", "port": "8080.5"})
        self.assertNotIsInstance(result, SymphonyVPConfig)
        probe.assert_not_awaited()


    async def test_host_is_normalized_before_probe_and_persistence(self):
        flow = self.make_flow()
        with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock(return_value=None)) as probe:
            result = await flow.query_device({
                "host": "  http://vp.local///  ", "port": "8080"
            })
        self.assertIsInstance(result, SymphonyVPConfig)
        self.assertEqual(result.host, "vp.local")
        probe.assert_awaited_once_with("vp.local", 8080)

    async def test_invalid_hosts_are_rejected_before_probe(self):
        flow = self.make_flow()
        invalid_hosts = (
            "https://vp.local",
            "ftp://vp.local",
            "vp.local/path",
            "vp.local:8080",
            "bad host",
            "999.1.1.1",
        )
        for host in invalid_hosts:
            with self.subTest(host=host):
                with patch("intg_symphonyvp.setup_flow.probe_symphonyvp", new=AsyncMock()) as probe:
                    result = await flow.query_device({"host": host})
                self.assertNotIsInstance(result, SymphonyVPConfig)
                probe.assert_not_awaited()
