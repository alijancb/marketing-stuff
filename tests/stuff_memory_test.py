"""Persistent client memory behavior, isolated from private data and network."""

import importlib.util
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/stuff/scripts/client_memory.py"
SPEC = importlib.util.spec_from_file_location("stuff_memory", SCRIPT)
MEMORY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MEMORY)


class MemoryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / ".stuff"
        connection = MEMORY.connect(self.root, "acme", create=True)
        connection.close()

    def append(self, kind, payload, client="acme"):
        return MEMORY.append(self.root, client, kind, payload)

    def observe(self, identity="page-1", **changes):
        payload = {"id": identity, "source_id": "pricing", "url": "https://example.test/pricing",
                   "fetched_at": "2026-12-01T10:00:00Z", "status": "ok", "text": "Price is $19/month",
                   "evidence_type": "published_fact"}
        payload.update(changes)
        self.append("observe", payload)
        return payload

    def fact(self, identity="price-1", **changes):
        payload = {"id": identity, "key": "price", "value": "$19/month", "origin": "observation",
                   "evidence_ids": ["page-1"]}
        payload.update(changes)
        self.append("remember", payload)
        return payload

    def outcome(self, identity="result-1", **changes):
        payload = {"id": identity, "experiment_id": "intro", "segment": "studios", "offer": "$19/month",
                   "message_version": "A", "period_start": "2026-11-01", "period_end": "2026-11-30",
                   "metric": "customers", "numerator": 2, "denominator": 10,
                   "evidence_ids": ["measurement-1"]}
        payload.update(changes)
        self.append("result", payload)
        return payload

    def measurement(self):
        self.observe("measurement-1", source_id="nov-results", url="supplied:nov-results.csv",
                     evidence_type="measurement", text="Two of ten studios purchased during November.")

    def context(self, client="acme", as_of="2026-12-06"):
        return MEMORY.read_context(self.root, client, as_of)

    def retract(self, target, identity="withdraw-1"):
        self.append("retract", {"id": identity, "target_id": target, "reason": "Corrected by the owner"})

    def test_init_is_repeatable_and_does_not_overwrite_ignore(self):
        self.assertIn("clients/", (self.root / ".gitignore").read_text())
        (self.root / ".gitignore").write_text("my-choice\n")
        connection = MEMORY.connect(self.root, "acme", create=True)
        connection.close()
        self.assertEqual((self.root / ".gitignore").read_text(), "my-choice\n")
        self.assertEqual(self.context()["events"], 0)

    def test_idempotent_replay_and_conflicting_id_fail_atomically(self):
        payload = self.observe()
        self.assertEqual(self.append("observe", payload)["status"], "unchanged")
        with self.assertRaisesRegex(ValueError, "different content"):
            self.append("observe", {**payload, "text": "Price is $99"})
        self.assertEqual(self.context()["events"], 1)

    def test_unchanged_refresh_updates_freshness_without_staling_fact(self):
        payload = self.observe()
        self.fact()
        response = self.append("observe", {**payload, "id": "page-2", "fetched_at": "2026-12-02T10:00:00Z"})
        self.assertEqual(response["status"], "unchanged")
        context = self.context()
        self.assertTrue(context["facts"][0]["usable"])
        self.assertEqual(context["sources"][0]["last_success"]["id"], "page-2")

    def test_changed_source_requires_fact_review_until_explicit_revision(self):
        self.observe()
        self.fact()
        self.observe("page-2", fetched_at="2026-12-02T10:00:00Z", text="Price is $29/month")
        self.assertIn("source_changed:page-1", self.context()["facts"][0]["issues"])
        self.fact("price-2", value="$29/month", evidence_ids=["page-2"], supersedes="price-1")
        self.assertEqual([f["value"] for f in self.context()["facts"]], ["$29/month"])
        self.assertTrue(self.context()["facts"][0]["usable"])

    def test_blocked_refresh_preserves_success_but_reports_missing_freshness(self):
        self.observe()
        self.fact()
        self.append("observe", {"id": "blocked-1", "source_id": "pricing", "url": "https://example.test/pricing",
                                "fetched_at": "2026-12-02T10:00:00Z", "status": "blocked", "note": "Login needed"})
        context = self.context()
        self.assertEqual(context["sources"][0]["last_success"]["text"], "Price is $19/month")
        self.assertIn("refresh_unavailable:pricing", context["facts"][0]["issues"])

    def test_out_of_order_refresh_and_identity_switch_are_rejected(self):
        payload = self.observe()
        for changes in ({"id": "old", "fetched_at": "2026-11-30T10:00:00Z"},
                        {"id": "same-time"}, {"id": "different-url", "url": "https://other.test"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.append("observe", {**payload, **changes})
        self.assertEqual(self.context()["events"], 1)

    def test_user_correction_and_rollback_preserve_history(self):
        self.observe()
        self.fact()
        self.fact("price-2", value="$29/month", origin="user_correction", evidence_ids=[],
                  reason="Owner confirmed the new price", supersedes="price-1")
        self.assertEqual(self.context()["facts"][0]["value"], "$29/month")
        self.retract("price-2")
        self.assertEqual(self.context()["facts"][0]["value"], "$19/month")
        self.assertEqual(self.context()["events"], 4)

    def test_rollback_chain_does_not_resurrect_an_ancestor_under_active_child(self):
        self.observe()
        self.fact()
        self.fact("price-2", supersedes="price-1", value="$29")
        self.fact("price-3", supersedes="price-2", value="$39")
        self.retract("price-2")
        self.assertEqual([f["id"] for f in self.context()["facts"]], ["price-3"])
        self.retract("price-3", "withdraw-2")
        self.assertEqual([f["id"] for f in self.context()["facts"]], ["price-1"])

    def test_conflict_expiry_and_missing_evidence_are_visible(self):
        self.observe()
        self.fact(expires_on="2026-12-05")
        self.fact("another-price", value="$27")
        context = self.context()
        self.assertIn("expired", context["facts"][0]["issues"])
        self.assertTrue(all("conflicting_current_records" in f["issues"] for f in context["facts"]))
        before = context["events"]
        with self.assertRaisesRegex(ValueError, "evidence"):
            self.fact("fake", evidence_ids=["invented"])
        self.assertEqual(self.context()["events"], before)

    def test_scoped_supported_lesson_uses_recorded_results_and_is_invalidated_by_retraction(self):
        self.measurement()
        self.outcome()
        lesson = {"id": "lesson-1", "key": "offer-fit", "statement": "Keep testing the studio offer",
                  "segment": "studios", "status": "supported", "evidence_ids": ["result-1"],
                  "limitations": "Ten organizations in one period; descriptive, not causal"}
        self.append("learn", lesson)
        self.assertTrue(self.context()["lessons"][0]["usable"])
        self.retract("measurement-1")
        context = self.context()
        self.assertFalse(context["results"][0]["usable"])
        self.assertIn("withdrawn_evidence:measurement-1", context["lessons"][0]["issues"])

    def test_public_engagement_cannot_be_promoted_to_customers_or_supported_lessons(self):
        self.observe("social-1", source_id="social", url="https://example.test/post", evidence_type="public_signal",
                     text="The post got 100 likes")
        with self.assertRaisesRegex(ValueError, "measurement or user_report"):
            self.outcome(evidence_ids=["social-1"])
        self.outcome("engagement-1", metric="engagement", numerator=2, denominator=10, evidence_ids=["social-1"])
        lesson = {"id": "lesson-1", "key": "topic", "statement": "Try this topic", "segment": "studios",
                  "status": "supported", "evidence_ids": ["engagement-1"], "limitations": "Public engagement only"}
        with self.assertRaisesRegex(ValueError, "business results"):
            self.append("learn", lesson)
        self.append("learn", {**lesson, "status": "hypothesis"})
        self.assertEqual(self.context()["lessons"][0]["status"], "hypothesis")

    def test_lesson_segment_and_result_period_must_match_evidence(self):
        self.measurement()
        with self.assertRaisesRegex(ValueError, "cover the end"):
            self.outcome(period_end="2026-12-05")
        self.outcome()
        with self.assertRaisesRegex(ValueError, "segment"):
            self.append("learn", {"id": "l1", "key": "fit", "statement": "Works", "segment": "enterprises",
                                  "status": "supported", "evidence_ids": ["result-1"], "limitations": "Small test"})

    def test_new_public_page_cannot_extend_old_business_measurement_coverage(self):
        for kind in ("measurement", "user_report"):
            self.observe("old-" + kind, source_id="old-" + kind, url="supplied:old-" + kind,
                         evidence_type=kind, text="Outcome report collected December 1")
        for kind in ("published_fact", "public_signal"):
            self.observe("new-" + kind, source_id="new-" + kind, url="https://example.test/" + kind,
                         fetched_at="2026-12-06T10:00:00Z", evidence_type=kind,
                         text="Recent public website or post unrelated to purchase results")
        before = self.context()["events"]
        for business in ("measurement", "user_report"):
            for public in ("published_fact", "public_signal"):
                with self.subTest(business=business, public=public), self.assertRaisesRegex(ValueError, "cover the end"):
                    self.outcome("mixed-" + business + "-" + public, period_end="2026-12-05",
                                 evidence_ids=["old-" + business, "new-" + public])
        self.assertEqual(self.context()["events"], before)
        self.assertEqual(self.context()["results"], [])
        self.observe("fresh-measurement", source_id="fresh-measurement", url="supplied:dec-results",
                     fetched_at="2026-12-06T10:00:00Z", evidence_type="measurement",
                     text="Outcome report covering December 5")
        self.outcome("covered", period_end="2026-12-05", evidence_ids=["fresh-measurement", "new-published_fact"])
        self.assertEqual(self.context()["results"][0]["id"], "covered")

    def test_superseded_result_marks_existing_lesson_for_review(self):
        self.measurement()
        self.outcome()
        self.append("learn", {"id": "l1", "key": "fit", "statement": "Continue", "segment": "studios",
                              "status": "supported", "evidence_ids": ["result-1"], "limitations": "Small test"})
        self.outcome("result-2", numerator=1, supersedes="result-1")
        self.assertIn("superseded_result:result-1", self.context()["lessons"][0]["issues"])

    def test_empty_population_cannot_support_a_lesson(self):
        self.measurement()
        self.outcome(numerator=0, denominator=0)
        lesson = {"id": "l1", "key": "fit", "statement": "Continue", "segment": "studios",
                  "status": "supported", "evidence_ids": ["result-1"], "limitations": "No observations"}
        with self.assertRaisesRegex(ValueError, "nonzero denominator"):
            self.append("learn", lesson)
        self.append("learn", {**lesson, "status": "hypothesis"})
        self.assertEqual(self.context()["lessons"][0]["status"], "hypothesis")

    def test_same_result_population_requires_explicit_revision(self):
        self.measurement()
        self.outcome()
        with self.assertRaisesRegex(ValueError, "Duplicate current result"):
            self.outcome("duplicate", numerator=1)
        self.outcome("corrected", numerator=1, supersedes="result-1")
        self.assertEqual([r["id"] for r in self.context()["results"]], ["corrected"])
        with self.assertRaisesRegex(ValueError, "Duplicate current result"):
            self.outcome("wrong-parent", supersedes="result-1")

    def test_init_rejects_other_client_or_foreign_database_without_modification(self):
        foreign = self.root / "clients/other"
        foreign.mkdir()
        database = foreign / "memory.sqlite3"
        connection = sqlite3.connect(database)
        connection.execute("CREATE TABLE unrelated (value TEXT)")
        connection.close()
        before = database.read_bytes()
        with self.assertRaisesRegex(ValueError, "not an initialized"):
            MEMORY.connect(self.root, "other", create=True)
        self.assertEqual(database.read_bytes(), before)
        shutil.copyfile(self.root / "clients/acme/memory.sqlite3", database)
        before = database.read_bytes()
        with self.assertRaisesRegex(ValueError, "identity"):
            MEMORY.connect(self.root, "other", create=True)
        self.assertEqual(database.read_bytes(), before)

    def test_client_isolation_and_database_identity(self):
        self.observe()
        self.fact()
        connection = MEMORY.connect(self.root, "other", create=True)
        connection.close()
        self.assertEqual(self.context("other")["facts"], [])
        with self.assertRaisesRegex(ValueError, "evidence"):
            self.append("remember", {"id": "cross-client", "key": "price", "value": "leak", "origin": "observation",
                                     "evidence_ids": ["page-1"]}, client="other")
        shutil.copyfile(self.root / "clients/acme/memory.sqlite3", self.root / "clients/other/memory.sqlite3")
        with self.assertRaisesRegex(ValueError, "identity"):
            self.context("other")

    def test_unsafe_paths_and_symlinks_are_rejected(self):
        for slug in ("../other", "a/b", ".", "UPPER", "", "a..b"):
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                MEMORY.connect(self.root, slug, create=True)
        (self.root / "clients/linked").symlink_to(self.root / "clients/acme", target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            MEMORY.connect(self.root, "linked", readonly=True)

    def test_readonly_context_has_no_file_changes_and_events_cannot_be_deleted(self):
        self.observe()
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        with patch("socket.create_connection", side_effect=AssertionError("No network")):
            self.context()
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        connection = MEMORY.connect(self.root, "acme")
        try:
            with self.assertRaisesRegex(sqlite3.IntegrityError, "append-only"):
                connection.execute("DELETE FROM events")
        finally:
            connection.close()

    def test_portable_cli_reopens_memory_in_another_process(self):
        copied = Path(self.temp.name) / "client_memory.py"
        shutil.copyfile(SCRIPT, copied)
        self.observe()
        self.fact()
        command = [sys.executable, str(copied), "--root", str(self.root), "--client", "acme", "context", "--as-of", "2026-12-06"]
        output = subprocess.run(command, cwd=self.temp.name, check=True, text=True, capture_output=True)
        self.assertEqual(json.loads(output.stdout)["facts"][0]["value"], "$19/month")

    def test_malformed_payloads_fail_without_writes(self):
        self.measurement()
        invalid = [
            ("remember", {"id": "f", "key": "p", "value": "v", "origin": "user_correction", "evidence_ids": []}),
            ("observe", {"id": "x", "source_id": "x", "url": "https://user:secret@example.test", "fetched_at": "2026-12-06T01:00:00Z", "status": "missing"}),
            ("observe", {"id": "x", "source_id": "x", "url": "supplied:x", "fetched_at": "2026-12-06T01:00:00Z", "status": "blocked", "text": "overwrite"}),
            ("retract", {"id": "r", "target_id": "fake", "reason": "Wrong"}),
        ]
        for kind, payload in invalid:
            with self.subTest(kind=kind, payload=payload), self.assertRaises(ValueError):
                self.append(kind, payload)
        for changes in ({"numerator": True}, {"numerator": 11}, {"denominator": -1}, {"period_start": "2026-12-05"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.outcome(**changes)
        self.assertEqual(self.context()["events"], 1)


if __name__ == "__main__":
    unittest.main()
