"""Behavioral checks for the local outreach snapshot reviewer."""

import importlib.util
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/stuff/scripts/review_outreach.py"
SPEC = importlib.util.spec_from_file_location("stuff_outreach", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
HEADER = ",".join(MODULE.COLUMNS) + "\n"


def calculate(*rows, as_of="2026-12-06", window_days=7):
    return MODULE.review(StringIO(HEADER + "\n".join(rows)), as_of, window_days)


class OutreachTest(unittest.TestCase):
    def test_unequal_cohorts_keep_counts_and_denominators_separate(self):
        rows = ["small,e1,solo,a,2026-11-20,delivered,positive,trial"]
        rows += [f"big{i},e1,teams,b,2026-11-20,delivered,{reply},none"
                 for i, reply in enumerate(["positive", "negative", "no_reply", "no_reply"])]
        result = calculate(*rows)
        a, b = result["groups"]
        self.assertEqual(result["unique_organizations"], 5)
        self.assertEqual(a["fractions_among_confirmed_delivered"]["positive_replies"]["value"], 1)
        self.assertEqual(b["fractions_among_confirmed_delivered"]["positive_replies"]["value"], .25)
        self.assertEqual(b["fractions_among_confirmed_delivered"]["replies"]["denominator"], 4)
        self.assertNotIn("winner", result)

    def test_unknowns_do_not_become_negative_results_or_zero(self):
        result = calculate(
            "a,e1,solo,a,2026-11-20,delivered,positive,none",
            "b,e1,solo,a,2026-11-20,delivered,,",
            "c,e1,solo,a,2026-11-20,,,",
        )
        group = result["groups"][0]
        fraction = group["fractions_among_confirmed_delivered"]["positive_replies"]
        self.assertIsNone(fraction["value"])
        self.assertEqual(fraction["numerator"], 1)
        self.assertEqual(fraction["denominator"], 2)
        self.assertEqual(fraction["unknown_in_denominator"], 1)
        self.assertEqual(group["counts"]["delivery"]["unknown"], 1)
        self.assertEqual(group["counts"]["reply"]["no_reply"], 0)
        self.assertEqual(len(result["review_holds"]), 2)

    def test_unknown_delivery_is_not_in_confirmed_delivery_denominator(self):
        group = calculate("a,e1,solo,a,2026-11-20,unknown,positive,unknown")["groups"][0]
        self.assertEqual(group["observed_replies"], 1)
        self.assertEqual(group["fractions_among_confirmed_delivered"]["replies"]["numerator"], 0)
        self.assertIsNone(group["fractions_among_confirmed_delivered"]["replies"]["value"])

    def test_pending_and_mature_no_reply_use_the_explicit_window(self):
        result = calculate(
            "a,e1,solo,a,2026-11-29,delivered,no_reply,none",
            "b,e1,solo,a,2026-11-30,delivered,no_reply,none",
            "c,e1,solo,a,2026-12-06,delivered,positive,none",
        )
        group = result["groups"][0]
        self.assertEqual(group["mature_delivered_no_reply"], 1)
        self.assertEqual(group["pending_delivered_no_reply"], 1)
        self.assertEqual(group["immature_observations"], 2)
        self.assertEqual(group["observed_replies"], 1)

    def test_any_reply_bounce_or_outcome_stops_cold_followups(self):
        rows = [f"{reply},e1,solo,a,2026-11-20,delivered,{reply},none"
                for reply in MODULE.REPLIED]
        rows += ["bounce,e1,solo,a,2026-11-20,bounced,no_reply,none",
                 "signup,e1,solo,a,2026-11-20,delivered,no_reply,trial"]
        result = calculate(*rows)
        stopped = {row["organization_id"]: row["reasons"] for row in result["stop_cold_followups"]}
        self.assertEqual(set(stopped), MODULE.REPLIED | {"bounce", "signup"})
        self.assertEqual(stopped["opt_out"], ["opt_out"])
        self.assertEqual(stopped["signup"], ["outcome_recorded"])

    def test_duplicate_organization_rejected_across_message_variants(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            calculate("Acme,e1,solo,a,2026-11-20,delivered,no_reply,none",
                      "acme,E1,solo,b,2026-11-22,delivered,positive,trial")

    def test_same_organization_across_experiments_is_not_two_unique_buyers(self):
        result = calculate("acme,e1,solo,a,2026-11-20,delivered,opt_out,none",
                           "acme,e2,solo,b,2026-11-22,delivered,no_reply,none")
        self.assertEqual(result["unique_organizations"], 1)
        self.assertEqual(result["organization_experiment_records"], 2)
        self.assertEqual(result["stop_cold_followups"], [{"organization_id": "acme", "reasons": ["opt_out"]}])

    def test_latest_outcomes_do_not_invent_previous_funnel_stages(self):
        group = calculate("a,e1,solo,a,2026-11-20,delivered,positive,customer")["groups"][0]
        self.assertEqual(group["counts"]["outcome"]["customer"], 1)
        self.assertEqual(group["counts"]["outcome"]["qualified_conversation"], 0)
        self.assertEqual(group["counts"]["outcome"]["trial"], 0)

    def test_contradictory_bounce_rejected(self):
        for reply, outcome in (("positive", "none"), ("opt_out", "none"), ("unknown", "trial")):
            with self.subTest(reply=reply, outcome=outcome), self.assertRaisesRegex(ValueError, "contradicts"):
                calculate(f"a,e1,solo,a,2026-11-20,bounced,{reply},{outcome}")

    def test_bad_or_future_dates_and_invalid_windows_rejected(self):
        for sent in ("2026-12-07", "2026-02-30", "2026-1-1", "today", ""):
            with self.subTest(sent=sent), self.assertRaises(ValueError):
                calculate(f"a,e1,solo,a,{sent},delivered,no_reply,none")
        for window in (0, -1, 1.5, True):
            with self.subTest(window=window), self.assertRaises(ValueError):
                calculate("a,e1,solo,a,2026-11-20,delivered,no_reply,none", window_days=window)
        with self.assertRaises(ValueError):
            calculate("a,e1,solo,a,2026-11-20,delivered,no_reply,none", as_of="2026-02-30")

    def test_malformed_csv_rejected_without_silent_cell_loss(self):
        for value in ("", HEADER, HEADER + "a,e1", HEADER + "a,e1,solo,a,2026-11-20,delivered,no_reply,none,extra",
                      HEADER.replace("reply", "delivery"), HEADER.replace("reply", "unsupported")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                MODULE.review(StringIO(value), "2026-12-06", 7)
        for row in ("a,e1,solo,a,2026-11-20,sent,no_reply,none", "a,,solo,a,2026-11-20,delivered,no_reply,none"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                calculate(row)

    def test_review_is_offline_and_cli_does_not_modify_input(self):
        row = "a,e1,solo,a,2026-11-20,delivered,no_reply,none"
        with patch("socket.socket", side_effect=AssertionError("Network forbidden")):
            result = calculate(row)
        self.assertEqual(result["unique_organizations"], 1)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.csv"
            standalone = Path(directory) / "review_outreach.py"
            standalone.write_bytes(SCRIPT.read_bytes())
            content = HEADER + row + "\n"
            path.write_text(content)
            run = subprocess.run([sys.executable, str(standalone), str(path), "--as-of", "2026-12-06", "--window-days", "7"],
                                 cwd=directory, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(run.stdout)["unique_organizations"], 1)
            self.assertEqual(path.read_text(), content)
            self.assertEqual(set(Path(directory).iterdir()), {path, standalone})


if __name__ == "__main__":
    unittest.main()
