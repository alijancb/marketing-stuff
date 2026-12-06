"""Behavioral checks for attributed, account-free knowledge build and retrieval."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_stuff_knowledge as build
import search_stuff_knowledge as lookup


def research_card():
    return {"id": "example", "title": "A visible product workflow", "topics": ["positioning"],
            "evidenceType": "observed_execution", "observations": ["The page shows the product flow."],
            "inferences": ["A demonstration may clarify the mechanism."], "transfer": "Show the actual action.",
            "limits": "No conversion results were supplied.", "outcomes": "Unknown.",
            "citations": [{"url": "https://example.com/product", "title": "Example product",
                           "publishedAt": None, "accessedAt": "2026-12-06", "evidenceNote": "Visible flow only."}],
            "rights": {"type": "original_analysis", "sourceContentCopied": False,
                       "notes": "Own short analysis; the original page is not relicensed."}}


class KnowledgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("Network forbidden")):
            cls.manifest = build.validate_sources(ROOT)
            cls.records, cls.report = build.assemble(ROOT, cls.manifest)

    def test_source_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "source.md").write_bytes(b"modified")
            record = {"path": "source.md", "bytes": 8, "sha256": hashlib.sha256(b"original").hexdigest()}
            with self.assertRaisesRegex(ValueError, "integrity mismatch"):
                build.verified_bytes(root, record)

    def test_deterministic_ids_and_complete_inventory_accounting(self):
        again, report = build.assemble(ROOT, self.manifest)
        self.assertEqual([r["id"] for r in again], [r["id"] for r in self.records])
        self.assertEqual(report["corpusSha256"], self.report["corpusSha256"])
        included = {d["sourcePath"] for d in report["documents"]}
        excluded = {d["path"] for d in report["excludedDocuments"]}
        inventory = {f["path"] for s in self.manifest["snapshots"] for f in s["localFiles"]}
        self.assertFalse(included & excluded)
        self.assertEqual(included | excluded, inventory)
        self.assertFalse(any("/tools/" in path or "/evals/" in path for path in included))

    def test_mit_chunks_keep_pins_notices_and_evidence_boundaries(self):
        records = [r for r in self.records if r["origin"] == "mit_source"]
        self.assertTrue(records)
        for record in records:
            self.assertEqual(record["evidenceType"], "method")
            self.assertEqual(record["rights"]["license"], "MIT")
            self.assertTrue(record["rights"]["noticePaths"])
            self.assertLessEqual(record["wordCount"], 600)
            for provenance in record["provenance"]:
                self.assertIn(provenance["revision"], provenance["sourceUrl"])
                for notice in provenance["noticePaths"]:
                    self.assertTrue((ROOT / notice).is_file())

    def test_practical_marketing_queries_find_relevant_material(self):
        expectations = [("customer interviews positioning", "customer-research"),
                        ("homepage headline copywriting", "copywriting"),
                        ("cold email follow up outreach", "cold-email")]
        for query, path in expectations:
            with self.subTest(query=query):
                found = lookup.search(self.records, query, limit=3)
                self.assertTrue(any(path in p["sourcePath"] for r in found for p in r["provenance"]))

    def test_known_statistical_error_is_quarantined_not_silently_taught(self):
        query = "statistical significance p value random"
        default = lookup.search(self.records, query, limit=50)
        self.assertFalse(any(r["reviewStatus"] == "quarantined" for r in default))
        review = lookup.search(self.records, query, limit=50, include_quarantined=True)
        flagged = [r for r in review if "incorrect_p_value_interpretation" in r["qualityFlags"]]
        self.assertTrue(flagged)
        self.assertTrue(all(r["cautions"] for r in flagged))
        cases = ["Means <5% chance result is random",
                 "**Statistical significance (95%)**: Means there's less than 5% chance the observed difference is due to random chance."]
        for text in cases:
            with self.subTest(text=text):
                status, flags, _ = build.quality_flags(text, "skills/ab-test-setup/references/sample-size-guide.md")
                self.assertEqual(status, "quarantined")
                self.assertIn("incorrect_p_value_interpretation", flags)

    def test_evidence_filters_do_not_promote_methods_into_observed_results(self):
        base = {"title": "Homepage positioning", "text": "Homepage positioning", "topics": ["positioning"],
                "reviewStatus": "attributed_analysis", "provenance": [{"sourceKey": "research"}]}
        records = [{**base, "id": name, "evidenceType": name, "origin": "research_card"}
                   for name in ("method", "observed_execution", "founder_report")]
        found = lookup.search(records, "homepage", evidence="founder_report")
        self.assertEqual([r["id"] for r in found], ["founder_report"])
        self.assertEqual(lookup.search(records, "homepage", topic="unavailable"), [])
        self.assertEqual(lookup.search(records, "homepage", source="corey"), [])

    def test_research_requires_rights_sources_dates_and_concise_original_analysis(self):
        build.validate_card(research_card())
        invalid = []
        for field, value in (("citations", []), ("evidenceType", "proven_success"), ("topics", [])):
            card = research_card()
            card[field] = value
            invalid.append(card)
        card = research_card()
        card["rights"]["sourceContentCopied"] = True
        invalid.append(card)
        card = research_card()
        card["citations"][0]["accessedAt"] = "2026-99-01"
        invalid.append(card)
        card = research_card()
        card["observations"] = ["word " * 171]
        invalid.append(card)
        for card in invalid:
            with self.subTest(card=card), self.assertRaises(ValueError):
                build.validate_card(card)

    def test_duplicate_research_ids_fail_instead_of_double_counting(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / build.RESEARCH[0]
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"schemaVersion": 1, "cards": [research_card(), research_card()]}))
            with self.assertRaisesRegex(ValueError, "Duplicate research card"):
                build.research_records(root)

    def test_duplicate_source_passages_keep_all_attribution(self):
        chunk = {"text": "A shared marketing method.", "sections": ["Method"], "lineStart": 1, "lineEnd": 2, "wordCount": 4}
        documents = []
        for key in ("one", "two"):
            documents.append({"title": key, "topics": [key], "sourceSkillIds": [key + "/marketing"],
                              "chunks": [copy.deepcopy(chunk)], "provenance": {
                                  "sourceKey": key, "sourcePath": key + "/source.md", "upstreamPath": "source.md",
                                  "sourceSha256": key, "revision": key, "sourceUrl": "https://example.com/" + key,
                                  "license": "MIT", "noticePaths": [key + "/LICENSE"]}})
        with patch.object(build, "source_documents", return_value=(documents, [], [])), patch.object(build, "research_records", return_value=([], [])):
            records, report = build.assemble(ROOT, {})
        self.assertEqual(len(records), 1)
        self.assertEqual(report["counts"]["exactDuplicateChunksMerged"], 1)
        self.assertEqual(len(records[0]["citations"]), 2)
        self.assertEqual(set(records[0]["rights"]["noticePaths"]), {"one/LICENSE", "two/LICENSE"})
        self.assertEqual(len(records[0]["provenance"]), 2)

    def test_search_rejects_changed_corpus_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "corpus.jsonl"
            path.write_text('{"id":"changed"}\n')
            path.with_name("manifest.json").write_text(json.dumps({"corpusSha256": "0" * 64}))
            with self.assertRaisesRegex(ValueError, "integrity mismatch"):
                lookup.load_corpus(path)


if __name__ == "__main__":
    unittest.main()
