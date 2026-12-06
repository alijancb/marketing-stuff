"""Distribution integrity checks for the copyable marketing skill."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_stuff as build


class PackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Validation and assembly must work when all network access is unavailable.
        with patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("Network forbidden")):
            cls.manifest = build.read_manifest()
            cls.outputs = build.build_outputs(cls.manifest)

    def test_paste_contains_all_methods_and_original_permission_notices(self):
        paste = self.outputs[ROOT / "public/stuff.txt"]
        for name in build.REFERENCES:
            self.assertEqual(paste.count(f'<a id="method-{name}"></a>'), 1)
            method = build.portable_text(build.SKILL / "references" / f"{name}.md")
            self.assertIn(method, paste)
        for _, path in build.NOTICE_INPUTS:
            self.assertIn((ROOT / path).read_text().strip(), paste)
        self.assertIn((build.SKILL / "LICENSE").read_text().strip(), paste)

    def test_every_source_has_pinned_provenance_in_both_editions(self):
        published = json.loads(self.outputs[ROOT / "public/stuff-sources.json"])["sources"]
        self.assertEqual(len(published), len(self.manifest["skills"]))
        self.assertEqual({s["id"] for s in published}, {s["id"] for s in self.manifest["skills"]})
        self.assertEqual(self.outputs[ROOT / "public/stuff-sources.json"], self.outputs[build.SKILL / "SOURCES.json"])
        paste = self.outputs[ROOT / "public/stuff.txt"]
        for source in published:
            self.assertIn(source["sourceUrl"], paste)
            self.assertIn(source["revision"], source["sourceUrl"])
            self.assertEqual(source["license"], "MIT")

    def test_portable_research_keeps_evidence_limits_and_matches_packaged_corpus(self):
        paste = self.outputs[ROOT / "public/stuff.txt"]
        shelf, cards = build.research_shelf()
        self.assertEqual(len(cards), 7)
        corpus = {r["id"]: r for r in (json.loads(line) for line in (build.SKILL / "knowledge/corpus.jsonl").read_text().splitlines())}
        for card in cards:
            self.assertIn("research-" + card["id"], corpus)
            self.assertIn(card["limits"], paste)
            self.assertIn(card["outcomes"], paste)
            for citation in card["citations"]:
                self.assertIn(citation["url"], paste)
        self.assertIn(shelf.strip(), paste)
        workflow = build.SKILL / "references/positioning-to-outreach.md"
        self.assertIn(build.portable_text(workflow), paste)
        self.assertNotIn("](references/", paste)

    def test_committed_artifacts_are_current(self):
        for path, content in self.outputs.items():
            self.assertEqual(path.read_text(), content, f"Stale artifact: {path}")

    def test_missing_and_escaping_references_fail_closed(self):
        root = build.SKILL / "SKILL.md"
        for link in ("references/does-not-exist.md", "../../package.json", "/etc/passwd"):
            with self.subTest(link=link), self.assertRaisesRegex(ValueError, "Broken or external"):
                build.check_local_links(root, f"[method]({link})")

    def test_source_mutation_cannot_be_packaged(self):
        # Isolate the failure test: never modify the real vendor snapshot.
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "skills/stuff/references").mkdir(parents=True)
            (root / "skills/stuff/references/voice.md").write_text("method")
            (root / "source.md").write_text("changed source")
            source = {
                "id": "test/source", "license": "MIT", "revision": "a" * 40,
                "adaptationTarget": "skills/stuff/references/voice.md",
                "listingUrl": "https://skills.marketing/skills/test",
                "sourceUrl": "https://github.com/test/repo/blob/" + "a" * 40 + "/SKILL.md",
                "entrypoint": "source.md",
                "localFiles": [{"path": "source.md", "sha256": "0" * 64}],
            }
            with patch.object(build, "ROOT", root), patch.object(build, "validate_sources", return_value={"schemaVersion": 1, "skills": [source]}):
                with self.assertRaisesRegex(ValueError, "hash mismatch"):
                    build.read_manifest()


if __name__ == "__main__":
    unittest.main()
