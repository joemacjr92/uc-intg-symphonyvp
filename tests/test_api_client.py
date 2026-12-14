"""Tests for Symphony API client validation and SSE parsing."""
import unittest
from intg_symphonyvp.api_client import SymphonyApiClient


class ApiClientTests(unittest.TestCase):
    def test_default_and_custom_ports(self):
        self.assertEqual(SymphonyApiClient("vp.local").base_url, "http://vp.local:80")
        self.assertEqual(SymphonyApiClient("vp.local", 8088).base_url, "http://vp.local:8088")

    def test_invalid_ports_and_paths(self):
        for port in (0, 65536, True, "80"):
            with self.subTest(port=port), self.assertRaises(ValueError):
                SymphonyApiClient("vp.local", port)
        client = SymphonyApiClient("vp.local")
        for path in ("/status", "/api/../status", "http://example.com"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                import asyncio
                asyncio.run(client.get(path))


    def test_normalizes_hostname_ipv4_and_ipv6(self):
        self.assertEqual(
            SymphonyApiClient("  http://vp.local///  ").base_url,
            "http://vp.local:80",
        )
        self.assertEqual(
            SymphonyApiClient("192.168.1.20", 8080).base_url,
            "http://192.168.1.20:8080",
        )
        self.assertEqual(
            SymphonyApiClient("2001:db8::1", 8081).base_url,
            "http://[2001:db8::1]:8081",
        )
        self.assertEqual(
            SymphonyApiClient("[2001:0db8:0:0::1]", 8081).base_url,
            "http://[2001:db8::1]:8081",
        )

    def test_rejects_invalid_host_values(self):
        for host in (
            "https://vp.local",
            "ftp://vp.local",
            "vp.local/path",
            "http://vp.local?",
            "http://vp.local#",
            "vp.local:8080",
            "bad host",
            "999.1.1.1",
            "not:an:ipv6:address",
        ):
            with self.subTest(host=host), self.assertRaises(ValueError):
                SymphonyApiClient(host)
