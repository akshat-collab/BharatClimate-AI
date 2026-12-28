import unittest
from unittest.mock import patch

from app.services import data_service


def _station(pressure, wind):
    return {
        "station_name": "Test", "state": "TS", "temperature": 25.0,
        "rainfall": 0.0, "wind_speed": wind, "pressure": pressure,
    }


class PressureAlertTests(unittest.TestCase):
    def _alerts(self, pressure, wind):
        with patch.object(data_service, "get_all_cities", return_value=[_station(pressure, wind)]):
            return data_service.build_alerts()

    def test_normal_winter_pressure_does_not_alert(self):
        self.assertEqual(self._alerts(1017.0, 15.0), [])

    def test_low_pressure_with_wind_alerts(self):
        alerts = self._alerts(990.0, 15.0)
        self.assertEqual([a["alert_type"] for a in alerts], ["Extreme Weather"])
        self.assertEqual(alerts[0]["value"], 38.0)


if __name__ == "__main__":
    unittest.main()
