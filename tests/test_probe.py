"""Tests for the documented /api/info setup probe."""
import unittest
from unittest.mock import patch
from intg_symphonyvp.probe import probe_symphonyvp


class FakeResponse:
    def __init__(self, status=200, payload=None):
        self.status = status
        self.payload = payload if payload is not None else {"api_version": 1}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        return None

    async def json(self, content_type=None):
        return self.payload


class FakeSession:
    response = FakeResponse()
    url = None

    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        return None

    def get(self, url):
        type(self).url = url
        return type(self).response


class ProbeTests(unittest.IsolatedAsyncioTestCase):
    async def test_valid_api_info_and_custom_port(self):
        FakeSession.response = FakeResponse()
        with patch("intg_symphonyvp.probe.aiohttp.ClientSession", FakeSession):
            self.assertIsNone(await probe_symphonyvp("vp.local", 8081))
        self.assertEqual(FakeSession.url, "http://vp.local:8081/api/info")

    async def test_rejects_http_error_and_invalid_payload(self):
        for response in (FakeResponse(status=404), FakeResponse(payload={"version": "x"}), FakeResponse(payload=[])):
            FakeSession.response = response
            with patch("intg_symphonyvp.probe.aiohttp.ClientSession", FakeSession):
                self.assertIsNotNone(await probe_symphonyvp("vp.local", 80))


    async def test_bare_ipv6_is_bracketed_in_probe_url(self):
        FakeSession.response = FakeResponse()
        with patch("intg_symphonyvp.probe.aiohttp.ClientSession", FakeSession):
            self.assertIsNone(await probe_symphonyvp("2001:db8::1", 8082))
        self.assertEqual(FakeSession.url, "http://[2001:db8::1]:8082/api/info")

    async def test_missing_and_unsupported_api_versions_are_rejected(self):
        FakeSession.response = FakeResponse(payload={"version": 1})
        with patch("intg_symphonyvp.probe.aiohttp.ClientSession", FakeSession):
            error = await probe_symphonyvp("vp.local", 80)
        self.assertIn("missing api_version", error)

        for version in (2, 0, 1.0, True, None, "1"):
            with self.subTest(version=version):
                FakeSession.response = FakeResponse(payload={"api_version": version})
                with patch("intg_symphonyvp.probe.aiohttp.ClientSession", FakeSession):
                    error = await probe_symphonyvp("vp.local", 80)
                self.assertIn("requires API version 1", error)

    async def test_invalid_host_returns_useful_error_without_request(self):
        with patch("intg_symphonyvp.probe.aiohttp.ClientSession", FakeSession) as session:
            error = await probe_symphonyvp("https://vp.local/path", 80)
        self.assertIn("http://", error)
        session.assert_not_called()
