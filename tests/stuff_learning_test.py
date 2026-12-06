"""Evidence and split boundaries for the account-free correction-data workflow."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import learning_data as learning


def case(identifier="sample", split="train", real=False):
    result = {
        "schemaVersion": 1, "id": identifier, "company": identifier, "sourceFamily": identifier,
        "split": split, "origin": "real" if real else "synthetic",
        "rights": {"status": "pending" if real else "original_synthetic", "trainingAllowed": not real, "evidenceIds": []},
        "rawBrief": f"Write a homepage for {identifier}.", "facts": ["A working calendar exists."],
        "constraints": ["Do not invent usage numbers."], "draftArtifacts": {"homepage": "Trusted by millions."},
        "correctedArtifacts": {"homepage": "Plan next week in one calendar."},
        "corrections": [{"artifact": "homepage", "before": "Trusted by millions.",
                         "after": "Plan next week in one calendar.", "reason": "Remove unsupported social proof."}],
        "review": {"type": "model", "status": "candidate", "reviewer": "Model fixture", "evidenceIds": []},
        "observedOutcomes": {"status": "unknown", "summary": "Unknown; no outcomes supplied.", "evidenceIds": [],
                             "measurementWindow": None, "denominator": None, "attributionLimits": None},
        "provenance": {"createdBy": "model", "evidenceIds": [], "notes": "An original test fixture, not a client record."},
        "evidence": []}
    return result


def approve_real(value):
    value["review"] = {"type": "human", "status": "approved", "reviewer": "Test-only reviewer", "evidenceIds": ["review"]}
    value["rights"] = {"status": "permission_granted", "trainingAllowed": True, "evidenceIds": ["consent"]}
    value["evidence"] = [{"id": "review", "kind": "human_review", "reference": "test-fixture:review", "note": "Simulated approval in unit test only."},
                         {"id": "consent", "kind": "permission", "reference": "test-fixture:permission", "note": "Simulated training permission in unit test only."}]
    value["review"]["contentSha256"] = learning.content_fingerprint(value)
    return value


def write_case(root, value):
    directory = root / "learning/cases"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / (value["id"] + ".json")).write_text(json.dumps(value), encoding="utf-8")


class LearningTest(unittest.TestCase):
    def test_validating_is_offline_and_does_not_write(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_case(root, case())
            before = {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            with patch("urllib.request.urlopen", side_effect=AssertionError("Network forbidden")):
                cases, report = learning.assemble(root)
            self.assertEqual(report["caseCount"], 1)
            self.assertEqual(cases[0]["observedOutcomes"]["status"], "unknown")
            self.assertEqual(before, {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()})
            self.assertFalse(report["fineTuningPerformed"])

    def test_build_is_deterministic_and_check_rejects_stale_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_case(root, case("second"))
            write_case(root, case("first"))
            first = learning.build(root)
            self.assertEqual(first, learning.build(root, check=True))
            content = (root / "learning/report.json").read_bytes()
            learning.build(root)
            self.assertEqual(content, (root / "learning/report.json").read_bytes())
            updated = case("first")
            updated["constraints"].append("Use a direct CTA.")
            write_case(root, updated)
            with self.assertRaisesRegex(ValueError, "stale"):
                learning.build(root, check=True)
            self.assertEqual(content, (root / "learning/report.json").read_bytes())

    def test_company_source_family_and_normalized_brief_cannot_cross_splits(self):
        for field in ("company", "sourceFamily", "rawBrief"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                train, heldout = case("first"), case("second", "test")
                heldout[field] = train[field] if field != "rawBrief" else "  WRITE a homepage FOR first!!!  "
                write_case(root, train)
                write_case(root, heldout)
                with self.assertRaisesRegex(ValueError, f"Split leakage by {field}"):
                    learning.assemble(root)

    def test_duplicate_case_ids_are_not_counted_twice(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_case(root, case())
            (root / "learning/cases/duplicate.json").write_text(json.dumps(case()))
            with self.assertRaisesRegex(ValueError, "Duplicate case ID"):
                learning.assemble(root)

    def test_model_review_cannot_become_expert_approval(self):
        value = case()
        value["review"]["status"] = "approved"
        with self.assertRaisesRegex(ValueError, "only human"):
            learning.validate_case(value)
        value["review"]["type"] = "human"
        with self.assertRaisesRegex(ValueError, "human review evidence"):
            learning.validate_case(value)

    def test_synthetic_outcomes_cannot_become_observed_success(self):
        value = case()
        value["observedOutcomes"]["status"] = "observed"
        with self.assertRaisesRegex(ValueError, "synthetic cases"):
            learning.validate_case(value)
        value = case(real=True)
        value["observedOutcomes"]["status"] = "observed"
        with self.assertRaisesRegex(ValueError, "window, denominator"):
            learning.validate_case(value)
        value["observedOutcomes"] = {"status": "observed", "summary": "Two of ten recipients replied.",
                                    "evidenceIds": ["outcome"], "measurementWindow": "2026-01-01 to 2026-01-07",
                                    "denominator": 10, "attributionLimits": "Small uncontrolled sample; no causal claim."}
        value["evidence"] = [{"id": "outcome", "kind": "outcome", "reference": "test-fixture:replies", "note": "Test-only evidence."}]
        learning.validate_case(value)

    def test_real_export_requires_permission_and_review_and_excludes_heldout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            train = case("first", real=True)
            write_case(root, train)
            output = root / "export.jsonl"
            with self.assertRaisesRegex(ValueError, "No eligible"):
                learning.export(root, output)
            self.assertFalse(output.exists())
            write_case(root, approve_real(train))
            write_case(root, approve_real(case("heldout", "validation", real=True)))
            self.assertEqual(learning.export(root, output), 1)
            record = json.loads(output.read_text())
            self.assertEqual(record["case"]["id"], "first")
            self.assertEqual(record["label"], "human_approved_real")
            self.assertFalse(record["expertGroundTruth"])
            with self.assertRaisesRegex(ValueError, "already exists"):
                learning.export(root, output)

    def test_synthetic_export_is_explicit_labeled_and_permissioned(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            value = case()
            write_case(root, value)
            output = root / "synthetic.jsonl"
            with self.assertRaisesRegex(ValueError, "No eligible"):
                learning.export(root, output)
            self.assertEqual(learning.export(root, output, include_synthetic=True), 1)
            record = json.loads(output.read_text())
            self.assertEqual(record["label"], "synthetic_model_candidate")
            self.assertEqual(record["case"]["review"]["status"], "candidate")
            self.assertFalse(record["expertGroundTruth"])
            value["rights"]["trainingAllowed"] = False
            write_case(root, value)
            with self.assertRaisesRegex(ValueError, "No eligible"):
                learning.export(root, root / "forbidden.jsonl", include_synthetic=True)

    def test_human_approval_is_bound_to_the_exact_revision(self):
        original = approve_real(case(real=True))
        mutations = {
            "raw brief": lambda c: c.update(rawBrief=c["rawBrief"] + " Private client detail."),
            "facts": lambda c: c["facts"].append("A confidential internal customer count."),
            "constraints": lambda c: c["constraints"].append("Include this new offer."),
            "draft": lambda c: c["draftArtifacts"].update(homepage=c["draftArtifacts"]["homepage"] + " New claim."),
            "revision": lambda c: c["correctedArtifacts"].update(homepage=c["correctedArtifacts"]["homepage"] + " New private fact."),
            "permission": lambda c: c["evidence"][1].update(note="A different permission scope."),
            "rights": lambda c: c["rights"].update(trainingAllowed=False),
            "outcomes": lambda c: c["observedOutcomes"].update(summary="A different account of outcomes."),
            "source": lambda c: c["evidence"].append({"id": "new-source", "kind": "source", "reference": "test-fixture:source", "note": "New source evidence."}),
        }
        for name, mutate in mutations.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                changed = copy.deepcopy(original)
                mutate(changed)
                root = Path(directory)
                write_case(root, changed)
                output = root / "export.jsonl"
                with self.assertRaisesRegex(ValueError, "approval content hash missing or stale"):
                    learning.export(root, output)
                self.assertFalse(output.exists())
        del original["review"]["contentSha256"]
        with self.assertRaisesRegex(ValueError, "approval content hash missing or stale"):
            learning.validate_case(original)

    def test_fingerprint_is_read_only_and_excludes_only_the_approval_log(self):
        value = approve_real(case(real=True))
        expected = value["review"].pop("contentSha256")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "case.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            original = path.read_bytes()
            result = subprocess.run([sys.executable, str(ROOT / "scripts/learning_data.py"), "fingerprint", str(path)],
                                    capture_output=True, text=True, check=True)
            self.assertEqual(result.stdout.strip(), expected)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(sorted(p.name for p in path.parent.iterdir()), ["case.json"])
        value["review"]["contentSha256"] = expected
        value["evidence"][0]["note"] = "Recorded actual review details here in the test."
        self.assertEqual(learning.content_fingerprint(value), expected)
        learning.validate_case(value)

    def test_invalid_permission_evidence_and_artifact_corrections_fail(self):
        broken = []
        value = approve_real(case(real=True))
        value["rights"]["evidenceIds"] = ["missing"]
        broken.append(value)
        value = approve_real(case(real=True))
        value["rights"]["evidenceIds"] = ["review"]
        broken.append(value)
        value = case()
        value["corrections"][0]["after"] = "Something the revision does not contain."
        broken.append(value)
        value = case()
        value["draftArtifacts"]["outreach"] = "Old."
        value["correctedArtifacts"]["outreach"] = "New."
        broken.append(value)
        for value in broken:
            with self.subTest(value=value), self.assertRaises(ValueError):
                learning.validate_case(value)

    def test_json_schema_rejects_typos_wrong_types_and_extra_fields(self):
        for field, value in (("split", "heldout"), ("id", "../unsafe"), ("schemaVersion", True), ("unapprovedField", "value")):
            item = case()
            item[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                learning.validate_case(item)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            path.write_text('{"rights": {}, "rights": {}}')
            with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
                learning.read_json(path)

    def test_protected_fixture_tampering_and_path_escape_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_case(root, case())
            fixture = root / "evals/benchmark.txt"
            fixture.parent.mkdir()
            fixture.write_text("frozen brief")
            manifest = root / "learning/protected-evals.json"
            entry = {"path": "evals/benchmark.txt", "sha256": hashlib.sha256(fixture.read_bytes()).hexdigest()}
            manifest.write_text(json.dumps({"schemaVersion": 1, "files": [entry]}))
            self.assertEqual(len(learning.assemble(root)[1]["protectedEvaluations"]), 1)
            fixture.write_text("changed brief")
            with self.assertRaisesRegex(ValueError, "Protected evaluation changed"):
                learning.assemble(root)
            for path in ("evals/../../outside", "/etc/passwd"):
                entry["path"] = path
                manifest.write_text(json.dumps({"schemaVersion": 1, "files": [entry]}))
                with self.assertRaises(ValueError):
                    learning.assemble(root)

    def test_symlinked_case_outside_repo_is_not_read(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            write_case(root, case())
            target = Path(outside) / "outside.json"
            target.write_text(json.dumps(case("outside")))
            (root / "learning/cases/link.json").symlink_to(target)
            with self.assertRaisesRegex(ValueError, "unsafe file"):
                learning.assemble(root)


if __name__ == "__main__":
    unittest.main()
