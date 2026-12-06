#!/usr/bin/env python3
"""Project CLI for the standalone stuff knowledge search implementation.

The root corpus stays the default here. A copied skills/stuff package runs its
own scripts/search_knowledge.py against the bundled corpus without this wrapper.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "knowledge/stuff/corpus.jsonl"
_SPEC = importlib.util.spec_from_file_location(
    "stuff_standalone_search", ROOT / "skills/stuff/scripts/search_knowledge.py"
)
if _SPEC is None or _SPEC.loader is None:
    raise ImportError("Standalone stuff search implementation is missing")
_IMPL = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_IMPL)

STOP = _IMPL.STOP
tokens = _IMPL.tokens
search = _IMPL.search


def load_corpus(path: Path = CORPUS) -> list[dict]:
    return _IMPL.load_corpus(path)


def main() -> int:
    return _IMPL.main(CORPUS)


if __name__ == "__main__":
    sys.exit(main())
