import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from stock_ageing import action_for, bucket_for, parse_rows, summarise


class TestStockAgeing(unittest.TestCase):
    def test_buckets(self):
        self.assertEqual(bucket_for(0), "0-30 days")
        self.assertEqual(bucket_for(30), "0-30 days")
        self.assertEqual(bucket_for(31), "31-60 days")
        self.assertEqual(bucket_for(90), "61-90 days")
        self.assertEqual(bucket_for(91), "90+ days")

    def test_parse_and_summarise(self):
        rows = [
            {"sku": "A1", "qty": "10", "unit_cost": "100",
             "last_movement_date": "2026-12-20"},
            {"sku": "B2", "qty": "5", "unit_cost": "200",
             "last_movement_date": "2026-08-01"},
        ]
        items = parse_rows(rows, date(2026, 12, 23))
        self.assertEqual(items[0]["value"], 1000)
        self.assertEqual(items[0]["bucket"], "0-30 days")
        self.assertEqual(items[1]["bucket"], "90+ days")
        summary = summarise(items)
        self.assertEqual(summary["90+ days"]["value"], 1000)
        self.assertEqual(summary["0-30 days"]["skus"], 1)


    def test_action_for(self):
        self.assertEqual(action_for(30), "Healthy")
        self.assertIn("Watch", action_for(75))
        self.assertIn("Discount", action_for(120))
        self.assertIn("Clear", action_for(200))


if __name__ == "__main__":
    unittest.main()
