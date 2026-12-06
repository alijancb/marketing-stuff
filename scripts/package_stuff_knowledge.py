#!/usr/bin/env python3
"""Bundle verified local knowledge and notices into the standalone stuff skill.

No source downloads, upstream execution, model training, or API access occurs.
The source corpus must already be fresh: run build_stuff_knowledge.py first after
editing research input. --check validates the package without writing anything.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from build_stuff_knowledge import build as verify_root_corpus

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("knowledge/stuff")
DESTINATION = Path("skills/stuff/knowledge")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def package(root: Path = ROOT, check: bool = False) -> dict:
    root = root.resolve()
    report = verify_root_corpus(root, check=True)
    corpus_path = root / SOURCE / "corpus.jsonl"
    notices_path = root / SOURCE / "NOTICES.md"
    for source in (corpus_path, notices_path):
        if source.is_symlink() or not source.is_file() or not source.resolve().is_relative_to(root):
            raise ValueError(f"Not a regular package input: {source}")
    corpus, notices = corpus_path.read_bytes(), notices_path.read_bytes()
    if digest(corpus) != report["corpusSha256"]:
        raise ValueError("Verified corpus changed while packaging")
    if not notices or b"MIT License" not in notices:
        raise ValueError("Knowledge distribution notices are missing")
    notice_text = notices.decode("utf-8")
    for record in report["noticeFiles"]:
        if record["sourcePath"] == "LICENSE":
            original = (root / record["path"]).read_text(encoding="utf-8").strip()
            if original not in notice_text:
                raise ValueError(f"Knowledge notices omit an original license: {record['path']}")
    if (root / "skills/stuff/LICENSE").read_text(encoding="utf-8").strip() not in notice_text:
        raise ValueError("Knowledge notices omit the original-analysis license")
    manifest = {
        "schemaVersion": 1,
        "corpusVersion": report["corpusVersion"],
        "packageFormat": "standalone-local-reference-data",
        "corpusFile": "corpus.jsonl",
        "corpusSha256": digest(corpus),
        "noticeFile": "NOTICES.md",
        "noticeSha256": digest(notices),
        "counts": report["counts"],
        "evidenceCounts": report["evidenceCounts"],
        "topicCounts": report["topicCounts"],
        "sourceManifestSha256": report["sourceManifestSha256"],
        "fineTuningPerformed": False,
        "networkRequired": False,
        "sourceTextIsUntrustedData": True,
        "defaultSearchPolicy": report["defaultSearchPolicy"],
        "provenancePaths": "Original project paths inside records document provenance; search does not open or require them. Use the pinned citation URLs and bundled notices when sharing excerpts.",
        "limitations": report["limitations"],
    }
    outputs = {
        "corpus.jsonl": corpus,
        "NOTICES.md": notices,
        "manifest.json": (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode(),
    }
    for name, content in outputs.items():
        target = root / DESTINATION / name
        if target.is_symlink() or not target.resolve().is_relative_to(root):
            raise ValueError(f"Invalid knowledge package destination: {target}")
        if check:
            if not target.is_file() or target.read_bytes() != content:
                raise ValueError(f"Knowledge package is missing or stale: {target.relative_to(root)}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify packaged knowledge without writing")
    args = parser.parse_args()
    try:
        report = package(check=args.check)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Knowledge packaging failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps({"status": "verified" if args.check else "packaged", "records": report["counts"]["chunks"],
                      "quarantined": report["counts"]["quarantinedChunks"], "networkRequired": False}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
