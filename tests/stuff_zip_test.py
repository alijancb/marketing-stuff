"""Check that the public download is complete, portable and excludes client data."""
from __future__ import annotations

import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_stuff_package as package


class DownloadPackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = package.build_archive()

    def test_archive_is_deterministic_and_published(self):
        self.assertEqual(self.content, package.build_archive())
        self.assertEqual(self.content, package.OUTPUT.read_bytes())

    def test_files_and_licenses_match_the_source_without_external_paths(self):
        with zipfile.ZipFile(io.BytesIO(self.content)) as archive:
            names = set(archive.namelist())
            self.assertEqual(names, {f"stuff/{name}" for name in package.PACKAGE_FILES})
            for name in package.PACKAGE_FILES:
                self.assertEqual(archive.read(f"stuff/{name}"), (package.SKILL / name).read_bytes())
                if name.endswith(".md"):
                    for link in re.findall(r"\]\(([^\s)]+)", archive.read(f"stuff/{name}").decode()):
                        if link.startswith(("https://", "http://", "#", "mailto:")):
                            continue
                        target = (package.SKILL / name).parent / link.split("#", 1)[0]
                        relative = target.resolve().relative_to(package.SKILL.resolve()).as_posix()
                        self.assertIn(f"stuff/{relative}", names)
            for required in ("stuff/LICENSE", "stuff/THIRD_PARTY_NOTICES.md", "stuff/knowledge/NOTICES.md"):
                self.assertIn(required, names)

    def test_archive_ignores_accidental_client_files_and_rejects_symlinks(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "skill"
            shutil.copytree(package.SKILL, source)
            (source / ".stuff/clients/private").mkdir(parents=True)
            (source / ".stuff/clients/private/memory.sqlite3").write_text("private business context")
            (source / "knowledge/client-export.json").write_text("private business context")
            self.assertEqual(self.content, package.build_archive(source))
            (source / "LICENSE").unlink()
            (source / "LICENSE").symlink_to(package.SKILL / "LICENSE")
            with self.assertRaisesRegex(ValueError, "escapes"):
                package.build_archive(source)

    def test_extracted_package_can_search_and_create_isolated_memory(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            with zipfile.ZipFile(io.BytesIO(self.content)) as archive:
                archive.extractall(project)
            search = subprocess.run(
                [sys.executable, "-I", str(project / "stuff/scripts/search_knowledge.py"), "homepage positioning", "--limit", "2", "--json"],
                cwd=project, capture_output=True, text=True, timeout=20,
            )
            self.assertEqual(search.returncode, 0, search.stderr)
            self.assertTrue(json.loads(search.stdout)["results"])
            memory = subprocess.run(
                [sys.executable, "-I", str(project / "stuff/scripts/client_memory.py"), "--root", ".stuff", "--client", "demo", "init"],
                cwd=project, capture_output=True, text=True, timeout=20,
            )
            self.assertEqual(memory.returncode, 0, memory.stderr)
            self.assertTrue((project / ".stuff/clients/demo/memory.sqlite3").is_file())
            self.assertFalse((project / "stuff/.stuff").exists())


if __name__ == "__main__":
    unittest.main()
