"""Behavior checks for the optional account-free metrics helper."""

import importlib.util
from io import StringIO
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/stuff/scripts/analyze_metrics.py"
SPEC = importlib.util.spec_from_file_location("stuff_metrics", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def calculate(csv_text):
    return MODULE.analyze(StringIO(csv_text))


class MetricsTest(unittest.TestCase):
    def test_aggregate_uses_ratio_of_sums_and_new_customers(self):
        result = calculate(
            "campaign,impressions,clicks,conversions,new_customers,spend,revenue,currency\n"
            "small,100,10,2,1,20,100,USD\n"
            "large,900,45,3,2,180,300,USD\n"
        )
        self.assertEqual(result["rows"], 2)
        self.assertAlmostEqual(result["ratios"]["clicks_per_impression"], 0.055)
        self.assertEqual(result["ratios"]["spend_per_conversion_event"], 40)
        self.assertAlmostEqual(result["ratios"]["paid_spend_per_new_customer"], 200 / 3)
        self.assertEqual(result["ratios"]["revenue_roas"], 2)

    def test_unknown_cells_are_not_zero_or_partial_totals(self):
        result = calculate("impressions,clicks\n100,10\n100,\n")
        self.assertEqual(result["totals"]["impressions"], 200)
        self.assertIsNone(result["totals"]["clicks"])
        self.assertIsNone(result["ratios"]["clicks_per_impression"])
        self.assertIn("unknown", result["unavailable_totals"]["clicks"])

    def test_absent_denominator_stays_unknown(self):
        result = calculate("clicks\n10\n")
        self.assertIsNone(result["ratios"]["clicks_per_impression"])
        self.assertEqual(result["unavailable_totals"]["impressions"], "column absent")

    def test_zero_denominator_is_undefined_not_infinite_or_zero(self):
        result = calculate("clicks,spend,currency\n0,20,USD\n")
        self.assertIsNone(result["ratios"]["spend_per_click"])
        self.assertEqual(result["unavailable_ratios"]["spend_per_click"], "zero denominator")

    def test_zero_numerator_is_valid(self):
        result = calculate("impressions,clicks\n100,0\n")
        self.assertEqual(result["ratios"]["clicks_per_impression"], 0)

    def test_malformed_and_nonfinite_numbers_fail(self):
        for value in ("NaN", "inf", "-1", "ten", "10%", "$10", "1e3"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                calculate(f"clicks\n{value}\n")

    def test_fractional_attributed_conversions_are_supported(self):
        result = calculate("conversions,spend,currency\n0.5,10,USD\n")
        self.assertEqual(result["ratios"]["spend_per_conversion_event"], 20)
        with self.assertRaises(ValueError):
            calculate("new_customers\n0.5\n")

    def test_monetary_values_require_known_consistent_units(self):
        invalid = (
            "spend\n10\n",
            "spend,currency\n10,\n",
            "spend,currency\n10,USD\n20,EUR\n",
            "spend,currency,money_unit\n10,USD,major\n20,USD,minor\n",
            "spend,currency,money_unit\n10,USD,minor\n",
        )
        for csv_text in invalid:
            with self.subTest(csv_text=csv_text), self.assertRaises(ValueError):
                calculate(csv_text)

    def test_structural_errors_do_not_drop_or_misassign_cells(self):
        invalid = (
            "", "clicks\n", "clicks,clicks\n1,2\n",
            "clicks,impressions\n1,2,3\n", "clicks,impressions\n1\n",
            "clicks,spend_unit\n10,cents\n",
        )
        for csv_text in invalid:
            with self.subTest(csv_text=csv_text), self.assertRaises(ValueError):
                calculate(csv_text)


if __name__ == "__main__":
    unittest.main()
