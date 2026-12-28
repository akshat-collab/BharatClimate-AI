import unittest

from app.services import data_service


class StationLookupTests(unittest.TestCase):
    def test_lookup_ignores_case_and_keeps_date_order(self):
        name = data_service.get_all_stations()[0]
        rows = data_service.get_city_records(name.upper())
        self.assertFalse(rows.empty)
        self.assertTrue(rows["date_of_record"].is_monotonic_increasing)

    def test_unknown_station_is_empty(self):
        self.assertTrue(data_service.get_city_records("no-such-station").empty)

    def test_caller_changes_do_not_leak_into_cache(self):
        name = data_service.get_all_stations()[0]
        first = data_service.get_city_records(name)
        first["avg_temp"] = -999
        self.assertNotEqual(data_service.get_city_records(name)["avg_temp"].iloc[-1], -999)


if __name__ == "__main__":
    unittest.main()
