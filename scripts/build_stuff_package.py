#!/usr/bin/env python3
"""Build a deterministic, standalone Stuff ZIP without private client data."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/stuff"
OUTPUT = ROOT / "public/stuff-package.zip"

# Explicit distribution boundary: do not recursively archive a working project.
# New runtime files must be reviewed and added here before they are published.
PACKAGE_FILES = (
    "SKILL.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "SOURCES.json",
    "agents/openai.yaml",
    "knowledge/corpus.jsonl", "knowledge/manifest.json", "knowledge/NOTICES.md",
    "scripts/analyze_metrics.py", "scripts/client_memory.py",
    "scripts/review_outreach.py", "scripts/search_knowledge.py", "scripts/treg_snapshot.py",
    "references/acquisition.md", "references/client-memory.md",
    "references/connected-research.md", "references/content-and-search.md",
    "references/context-and-strategy.md", "references/customer-evidence.md",
    "references/decision-examples.md", "references/first-customers.md",
    "references/lifecycle-and-growth.md", "references/measurement-and-experiments.md",
    "references/paid-audits.md", "references/positioning-to-outreach.md",
    "references/research-shelf.md", "references/voice.md",
    "references/writing-and-conversion.md",
)


def build_archive(skill: Path = SKILL) -> bytes:
    """Keep identical content byte-identical across machines and file timestamps."""
    root = skill.resolve()
    buffer = io.BytesIO()
    # ZIP_STORED deliberately avoids compression-version differences in release
    # checks. HTTP hosting can compress responses; the full archive is ~3.5 MB.
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        for relative in sorted(PACKAGE_FILES):
            source = root / relative
            if source.is_symlink() or not source.resolve().is_relative_to(root):
                raise ValueError(f"Package source escapes its directory: {relative}")
            if not source.is_file():
                raise ValueError(f"Missing package file: {relative}")
            info = zipfile.ZipInfo(f"stuff/{relative}", date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_STORED
            archive.writestr(info, source.read_bytes())
    return buffer.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the published archive without writing")
    args = parser.parse_args()
    content = build_archive()
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_bytes() != content:
            raise ValueError("Stuff ZIP is missing or stale; run python3 scripts/build_stuff_package.py")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_bytes(content)
    print(json.dumps({"status": "verified" if args.check else "built", "files": len(PACKAGE_FILES),
                      "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}))


if __name__ == "__main__":
    main()
