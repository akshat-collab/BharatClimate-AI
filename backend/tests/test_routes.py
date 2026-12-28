import unittest
from urllib.parse import quote

from fastapi.testclient import TestClient

from app.main import app


class SlashStationRouteTests(unittest.TestCase):
    def test_station_name_with_slash_is_reachable(self):
        name = quote("Bombay / Santacruz", safe="")
        client = TestClient(app)
        for url in (f"/api/forecast/{name}", f"/api/risk/{name}"):
            with self.subTest(url=url):
                self.assertEqual(client.get(url).status_code, 200)


if __name__ == "__main__":
    unittest.main()
