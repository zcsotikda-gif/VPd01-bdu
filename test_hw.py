"""Проверка без интернета и ключей: подменяем сетевые вызовы заглушками."""

import unittest
from unittest import mock

import main
from http_client import ApiError, get, pick


class FakeResponse:
    def __init__(self, status_code=200, payload=None, bad_json=False):
        self.status_code = status_code
        self.url = "https://example.test/x"
        self._payload = payload
        self._bad_json = bad_json

    def json(self):
        if self._bad_json:
            raise ValueError("not json")
        return self._payload


def patch_get(response=None, side_effect=None):
    return mock.patch("http_client.requests.get", return_value=response, side_effect=side_effect)


class HttpClientTests(unittest.TestCase):
    def test_ok(self):
        fake = FakeResponse(payload={"a": 1})
        with patch_get(fake):
            self.assertEqual(get("https://example.test"), {"a": 1})

    def test_bad_status(self):
        with patch_get(FakeResponse(status_code=404)):
            with self.assertRaisesRegex(ApiError, "404"):
                get("https://example.test")

    def test_not_json(self):
        with patch_get(FakeResponse(bad_json=True)):
            with self.assertRaisesRegex(ApiError, "JSON"):
                get("https://example.test")

    def test_timeout(self):
        import requests

        with patch_get(side_effect=requests.Timeout()):
            with self.assertRaisesRegex(ApiError, "не ответил"):
                get("https://example.test")

    def test_pick(self):
        self.assertEqual(pick({"a": 1, "b": 2, "c": 3}, "a", "c", "zzz"), {"a": 1, "c": 3})


class MainTests(unittest.TestCase):
    def test_country_needs_key(self):
        with mock.patch.dict(main.os.environ, {"RESTCOUNTRIES_KEY": ""}):
            with self.assertRaisesRegex(ApiError, "Нужен ключ"):
                main.country_info("france")

    def test_country_info(self):
        # Форма ответа записана с настоящего сервера v5 30.12.2026.
        env = mock.patch.dict(main.os.environ, {"RESTCOUNTRIES_KEY": "test-key"})
        env.start()
        self.addCleanup(env.stop)
        payload = {"data": {"objects": [
            {"names": {"common": "France"}, "capitals": [{"name": "Paris", "timezone": "Europe/Paris"}], "population": 69081996},
            {"names": {"common": "French Guiana"}, "capitals": [{"name": "Cayenne"}], "population": 300},
        ], "meta": {"total": 2}}}
        with patch_get(FakeResponse(payload=payload)):
            self.assertEqual(
                main.country_info("france"),
                {"name": "France", "capital": "Paris", "population": 69081996},
            )

    def test_country_without_capital(self):
        env = mock.patch.dict(main.os.environ, {"RESTCOUNTRIES_KEY": "test-key"})
        env.start()
        self.addCleanup(env.stop)
        payload = {"data": {"objects": [{"names": {"common": "Atlantis"}, "capitals": [], "population": 1}]}}
        with patch_get(FakeResponse(payload=payload)):
            self.assertEqual(main.country_info("atlantis")["capital"], "—")

    def test_country_not_found(self):
        # Настоящий ответ без совпадений — 200 с пустым списком.
        env = mock.patch.dict(main.os.environ, {"RESTCOUNTRIES_KEY": "test-key"})
        env.start()
        self.addCleanup(env.stop)
        payload = {"data": {"objects": [], "meta": {"total": 0, "count": 0}}}
        with patch_get(FakeResponse(payload=payload)):
            with self.assertRaisesRegex(ApiError, "не найдена"):
                main.country_info("atlantis")

    def test_random_dog(self):
        with patch_get(FakeResponse(payload={"message": "https://dogs.test/a.jpg"})):
            self.assertEqual(main.random_dog(), "https://dogs.test/a.jpg")


if __name__ == "__main__":
    unittest.main()
