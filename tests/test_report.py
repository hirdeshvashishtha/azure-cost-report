import io
import unittest
from azure_cost_report import summarize


class ReportTests(unittest.TestCase):
    def test_groups_by_currency(self):
        data = io.StringIO("ServiceName,CostInBillingCurrency,BillingCurrency\nCompute,1.20,USD\nCompute,2.30,USD\nCompute,4,INR\n")
        self.assertEqual(summarize(data, "ServiceName"), [
            {"currency": "INR", "group": "Compute", "cost": "4"},
            {"currency": "USD", "group": "Compute", "cost": "3.50"},
        ])

    def test_rejects_invalid_amount(self):
        with self.assertRaises(ValueError):
            summarize(io.StringIO("ServiceName,Cost,Currency\nCompute,NaN,USD\n"), "ServiceName")

    def test_missing_columns(self):
        with self.assertRaises(ValueError):
            summarize(io.StringIO("name,value\n"), "ServiceName")


if __name__ == "__main__":
    unittest.main()
