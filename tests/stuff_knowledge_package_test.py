"""Prove knowledge retrieval survives moving the skill outside its repository."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import package_stuff_knowledge as package_builder
import search_stuff_knowledge as project_search


class StandaloneKnowledgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("Network forbidden")):
            cls.manifest = package_builder.package(ROOT, check=True)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.skill = self.root / "relocated skill"
        # Deliberately omit source repository, vendor, data, node_modules, root
        # scripts, and even the rest of the skill: retrieval needs only these.
        (self.skill / "scripts").mkdir(parents=True)
        shutil.copy2(ROOT / "skills/stuff/scripts/search_knowledge.py", self.skill / "scripts/search_knowledge.py")
        shutil.copytree(ROOT / "skills/stuff/knowledge", self.skill / "knowledge")

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-I", str(self.skill / "scripts/search_knowledge.py"), *args],
            cwd=self.root, text=True, capture_output=True, timeout=20,
        )

    def test_full_corpus_and_licenses_survive_package_copy(self):
        source = (ROOT / "knowledge/stuff/corpus.jsonl").read_bytes()
        self.assertEqual((self.skill / "knowledge/corpus.jsonl").read_bytes(), source)
        self.assertEqual((self.skill / "knowledge/NOTICES.md").read_bytes(), (ROOT / "knowledge/stuff/NOTICES.md").read_bytes())
        records = [json.loads(line) for line in source.decode().splitlines()]
        self.assertEqual(len(records), self.manifest["counts"]["chunks"])
        self.assertEqual(sum(r["reviewStatus"] == "quarantined" for r in records), self.manifest["counts"]["quarantinedChunks"])

    def test_relocated_cli_finds_relevant_cases_with_citations(self):
        result = self.run_cli("copy agent prompt", "--evidence", "observed_execution", "--limit", "3", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["sourceTextIsUntrustedData"])
        self.assertTrue(any("clerk" in item["id"] for item in data["results"]))
        for item in data["results"]:
            self.assertEqual(item["evidenceType"], "observed_execution")
            self.assertTrue(item["citations"])
            self.assertTrue(item["rights"])

    def test_quarantine_policy_survives_copy(self):
        arguments = ("statistical significance p value random", "--limit", "50", "--json")
        default = self.run_cli(*arguments)
        review = self.run_cli(*arguments, "--include-quarantined")
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(review.returncode, 0, review.stderr)
        self.assertFalse(any(r["reviewStatus"] == "quarantined" for r in json.loads(default.stdout)["results"]))
        self.assertTrue(any(r["reviewStatus"] == "quarantined" for r in json.loads(review.stdout)["results"]))

    def test_modified_corpus_is_rejected_before_results(self):
        path = self.skill / "knowledge/corpus.jsonl"
        path.write_bytes(path.read_bytes() + b"\n")
        result = self.run_cli("homepage", "--json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Corpus integrity mismatch", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_missing_notices_or_manifest_is_rejected(self):
        notices = self.skill / "knowledge/NOTICES.md"
        raw = notices.read_bytes()
        notices.unlink()
        result = self.run_cli("homepage", "--json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("notice integrity", result.stderr)
        notices.write_bytes(raw)
        (self.skill / "knowledge/manifest.json").unlink()
        result = self.run_cli("homepage", "--json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("manifest is missing", result.stderr)

    def test_project_wrapper_still_uses_root_corpus_and_same_search_api(self):
        records = project_search.load_corpus()
        self.assertEqual(len(records), self.manifest["counts"]["chunks"])
        self.assertEqual(project_search.CORPUS, ROOT / "knowledge/stuff/corpus.jsonl")
        found = project_search.search(records, "first customers manual outreach", evidence="founder_report", limit=3)
        self.assertTrue(found)
        self.assertTrue(all(r["evidenceType"] == "founder_report" for r in found))


if __name__ == "__main__":
    unittest.main()
