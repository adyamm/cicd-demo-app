import unittest

from src.http_app import handle_request


class TestHttpApp(unittest.TestCase):
    def test_health(self):
        self.assertEqual(handle_request("/health"), (200, {"status": "ok"}))

    def test_add(self):
        self.assertEqual(handle_request("/add?a=2&b=3"), (200, {"result": 999}))

    def test_add_invalid_number(self):
        status, _ = handle_request("/add?a=abc&b=3")
        self.assertEqual(status, 400)
