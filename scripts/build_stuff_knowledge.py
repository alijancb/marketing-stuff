#!/usr/bin/env python3
"""Build a local, attributed marketing reference corpus; no model training or network.

Research input schema: {schemaVersion:1,cards:[{id,title,company?,sourceAuthor?,
topics:[str],evidenceType:observed_execution|founder_report|method,
observations:[str],inferences:[str],transfer:str,limits:str,outcomes:str,
citations:[{url,title,publishedAt:null|str,accessedAt:YYYY-MM-DD,evidenceNote}],
rights:{type:original_analysis,sourceContentCopied:false,notes:str},metrics?:[...]}],
excluded:[{url?,reason}]}. Cards contain original analysis, not copied page bodies.
publishedAt preserves reported precision (for example YYYY or YYYY-MM); accessedAt
is always a complete ISO date. No publication date is inferred when unknown.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import quote, urlsplit

from import_stuff_sources import validate as validate_sources

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path("knowledge/stuff")
RESEARCH = (Path("data/stuff-research/homepages.json"), Path("data/stuff-research/acquisition.json"))
EVIDENCE = {"method", "observed_execution", "founder_report"}
MAX_WORDS = 550


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def normalized(text: str) -> str:
    return unicodedata.normalize("NFKC", text.replace("\r\n", "\n").replace("\r", "\n")).strip()


def verified_bytes(root: Path, record: dict) -> bytes:
    path = root / record["path"]
    if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"Not a regular source path: {record['path']}")
    raw = path.read_bytes()
    if digest(raw) != record["sha256"] or len(raw) != record["bytes"]:
        raise ValueError(f"Source integrity mismatch: {record['path']}")
    return raw


def exclusion_reason(path: str, selected_packages: list[str]) -> str | None:
    parts = path.lower().split("/")
    if not path.lower().endswith(".md"):
        return "non_markdown_code_or_data"
    if any(part in {"evals", "tests", "test", "__tests__"} for part in parts):
        return "evaluation_or_test_material"
    if parts[-1] in {"readme.md", "license.md", "third_party_notices.md", "changelog.md"}:
        return "repository_or_license_boilerplate"
    if path.startswith("tools/"):
        return "tool_api_or_integration_manual"
    if "/control-plane/" in path:
        return "runtime_control_plane"
    if any(path.startswith(package + "/") for package in selected_packages):
        return None
    if path.startswith("plugins/paid-ads/skills/ads/references/"):
        return None
    return "outside_selected_marketing_material"


def markdown_blocks(text: str) -> tuple[str, list[dict]]:
    """Retain source line ranges, heading context, and paragraphs; do not interpret HTML/code."""
    lines = text.splitlines()
    skip = 0
    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                skip = index + 1
                break
    title, headings, blocks, pending = "", [], [], []
    start, fence = 0, None

    def flush(end: int) -> None:
        nonlocal pending
        if pending:
            value = normalized("\n".join(pending))
            if value:
                blocks.append({"text": value, "section": " > ".join(h[1] for h in headings),
                               "lineStart": start, "lineEnd": end})
            pending = []

    for index, line in enumerate(lines[skip:], start=skip + 1):
        stripped = line.strip()
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            marker = fence_match.group(1)[0]
            if fence is None:
                fence = marker
            elif marker == fence:
                fence = None
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line) if fence is None else None
        if heading:
            flush(index - 1)
            level, name = len(heading.group(1)), heading.group(2)
            if not title:
                title = name
            headings = [h for h in headings if h[0] < level] + [(level, name)]
        elif fence is None and (not stripped or re.fullmatch(r"[-*_]{3,}", stripped)):
            flush(index - 1)
        else:
            if not pending:
                start = index
            pending.append(line)
    flush(len(lines))
    return title, blocks


def chunks_for_text(text: str) -> tuple[str, list[dict]]:
    title, blocks = markdown_blocks(text)
    pieces = []
    for block in blocks:
        words = block["text"].split()
        if len(words) <= MAX_WORDS:
            pieces.append(block)
        else:
            # Exceptionally long code/table blocks become text excerpts. The source
            # line range describes the whole block, not token-level exact locations.
            for offset in range(0, len(words), MAX_WORDS):
                pieces.append({**block, "text": " ".join(words[offset:offset + MAX_WORDS])})
    groups, current, count = [], [], 0
    for block in pieces:
        size = len(block["text"].split())
        if current and count + size > MAX_WORDS:
            groups.append(current)
            current, count = [], 0
        current.append(block)
        count += size
    if current:
        if groups and sum(len(b["text"].split()) for b in groups[-1] + current) <= 600:
            groups[-1].extend(current)
        else:
            groups.append(current)
    result = []
    for group in groups:
        sections = list(dict.fromkeys(b["section"] for b in group if b["section"]))
        body = "\n\n".join(b["text"] for b in group)
        result.append({"text": body, "sections": sections, "lineStart": group[0]["lineStart"],
                       "lineEnd": group[-1]["lineEnd"], "wordCount": len(body.split())})
    return title, result


def quality_flags(text: str, source_path: str) -> tuple[str, list[str], list[str]]:
    flags, cautions = [], []
    lowered = re.sub(r"\s+", " ", text.lower())
    if (re.search(r"chance.{0,45}result is random", lowered) or
            re.search(r"(?:means|there.s|there is).{0,65}5% chance.{0,90}(?:random|due to chance)", lowered) or
            "95% confidence = p-value" in lowered):
        flags.append("incorrect_p_value_interpretation")
        cautions.append("A p-value is a probability of data at least as extreme under the null model; it is not the probability the result is random or the null is true.")
    if "40%" in text and any(s in source_path for s in ("product-market-fit", "ab-test")):
        flags.append("pmf_threshold_is_a_heuristic")
        cautions.append("A 40% survey heuristic does not establish product-market fit; segment, eligibility, sample, retention, and selection effects matter.")
    if "sample-size-guide" in source_path or ("ab-test-setup" in source_path and "Quick Reference" in text):
        flags.append("generic_sample_size_table_needs_actual_inputs")
        cautions.append("Generic sample-size and duration tables are not validated for this experiment. Recalculate from its baseline, minimum detectable effect, unit of analysis, allocation, power, and statistical method.")
    if re.search(r"\b(?:20[12]\d|benchmark|benchmarks)\b", lowered):
        flags.append("dated_claims_or_benchmarks_need_reverification")
    if re.search(r"\b(?:api key|api_key|mcp|cli|sign up|subscription|access token)\b", lowered):
        flags.append("mentions_optional_external_tools")
    status = "quarantined" if "incorrect_p_value_interpretation" in flags else "unreviewed_source"
    return status, flags, cautions


def source_documents(root: Path, manifest: dict) -> tuple[list[dict], list[dict], list[dict]]:
    documents, excluded, notices = [], [], []
    for snapshot in sorted(manifest["snapshots"], key=lambda s: s["sourceKey"]):
        key = snapshot["sourceKey"]
        skills = [s for s in manifest["skills"] if s["sourceKey"] == key]
        packages = [s["packagePath"] for s in skills]
        notice_paths = [f["path"] for f in snapshot["licenseFiles"]]
        notices.extend(snapshot["licenseFiles"])
        for record in sorted(snapshot["localFiles"], key=lambda f: f["sourcePath"]):
            reason = exclusion_reason(record["sourcePath"], packages)
            if reason:
                excluded.append({"path": record["path"], "reason": reason})
                continue
            raw = verified_bytes(root, record)
            try:
                text = raw.decode("utf-8-sig")
            except UnicodeDecodeError as error:
                raise ValueError(f"Non-UTF8 source: {record['path']}") from error
            associated = [s for s in skills if record["sourcePath"].startswith(s["packagePath"] + "/")]
            if not associated:  # Shared paid-media references support both imported ad methods.
                associated = skills
            topics = sorted({Path(s["adaptationTarget"]).stem for s in associated} |
                            {s["id"].split("/", 1)[1] for s in associated})
            title, chunks = chunks_for_text(text)
            if not chunks:
                excluded.append({"path": record["path"], "reason": "empty_markdown_body"})
                continue
            url = f"{snapshot['repository']}/blob/{snapshot['revision']}/{quote(record['sourcePath'], safe='/')}"
            provenance = {"sourceKey": key, "sourcePath": record["path"], "upstreamPath": record["sourcePath"],
                          "sourceUrl": url, "revision": snapshot["revision"], "sourceSha256": record["sha256"],
                          "license": "MIT", "noticePaths": notice_paths}
            documents.append({"title": title or Path(record["sourcePath"]).stem,
                              "sourceSkillIds": sorted(s["id"] for s in associated), "topics": topics,
                              "provenance": provenance, "chunks": chunks})
    return documents, excluded, notices


def required_string(value, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing or invalid {label}")
    return value


def date_string(value, label: str) -> str:
    from datetime import date
    required_string(value, label)
    try:
        date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"Invalid {label}: {value}") from error
    return value


def validate_card(card: dict) -> dict:
    for field in ("id", "title", "transfer", "limits", "outcomes"):
        required_string(card.get(field), f"research card {field}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", card["id"]):
        raise ValueError(f"Invalid card ID: {card['id']}")
    if card.get("evidenceType") not in EVIDENCE:
        raise ValueError(f"Invalid evidence type: {card['id']}")
    for field in ("topics", "observations", "inferences"):
        values = card.get(field)
        if not isinstance(values, list) or (field != "inferences" and not values):
            raise ValueError(f"Missing research card {field}: {card['id']}")
        for value in values:
            required_string(value, field)
    rights = card.get("rights", {})
    if rights.get("type") != "original_analysis" or rights.get("sourceContentCopied") is not False:
        raise ValueError(f"Research must be original analysis without copied page bodies: {card['id']}")
    required_string(rights.get("notes"), "rights notes")
    citations = card.get("citations")
    if not isinstance(citations, list) or not citations:
        raise ValueError(f"Research card has no citations: {card['id']}")
    for cite in citations:
        url = urlsplit(required_string(cite.get("url"), "citation URL"))
        if url.scheme not in {"https", "http"} or not url.netloc or url.username or url.password:
            raise ValueError(f"Invalid citation URL: {cite.get('url')}")
        required_string(cite.get("title"), "citation title")
        required_string(cite.get("evidenceNote"), "citation evidence note")
        date_string(cite.get("accessedAt"), "citation access date")
        if "publishedAt" not in cite or (cite["publishedAt"] is not None and not isinstance(cite["publishedAt"], str)):
            raise ValueError("Citation publishedAt must be a string or explicit null")
    narrative = " ".join(card["observations"] + card["inferences"] + [card["transfer"], card["limits"], card["outcomes"]])
    if len(narrative.split()) > 170:
        raise ValueError(f"Research narrative exceeds 170 words: {card['id']}")
    for metric in card.get("metrics", []):
        for field in ("name", "unit", "scope", "sourceUrl"):
            required_string(metric.get(field), f"metric {field}")
        if metric["sourceUrl"] not in {c["url"] for c in citations} or "value" not in metric:
            raise ValueError(f"Metric lacks cited provenance: {card['id']}")
    return card


def research_records(root: Path) -> tuple[list[dict], list[dict]]:
    records, inputs, seen = [], [], set()
    for relative in RESEARCH:
        path = root / relative
        if not path.exists():
            inputs.append({"path": relative.as_posix(), "status": "not_present"})
            continue
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"Not a regular in-project research file: {relative}")
        raw = path.read_bytes()
        input_hash = digest(raw)
        data = json.loads(raw.decode("utf-8"))
        if data.get("schemaVersion") != 1 or not isinstance(data.get("cards"), list):
            raise ValueError(f"Unsupported research schema: {relative}")
        inputs.append({"path": relative.as_posix(), "status": "included", "sha256": input_hash,
                       "cards": len(data["cards"]), "excluded": data.get("excluded", [])})
        for card in data["cards"]:
            validate_card(card)
            if card["id"] in seen:
                raise ValueError(f"Duplicate research card ID: {card['id']}")
            seen.add(card["id"])
            sections = ("Observations", "Inferences", "Transfer", "Limits", "Outcomes")
            text = "\n\n".join(("Observations:\n" + "\n".join(card["observations"]),
                                "Inferences:\n" + "\n".join(card["inferences"]),
                                "Transfer: " + card["transfer"], "Limits: " + card["limits"],
                                "Outcomes: " + card["outcomes"]))
            cautions = ["Original source analysis; the publisher's product claims are not independently verified."]
            if card["evidenceType"] == "founder_report":
                cautions.append("A founder-reported outcome is observational and self-reported, not causal proof or an expected result for another product.")
            records.append({"id": "research-" + card["id"], "origin": "research_card", "title": card["title"],
                            "sourceKey": "research", "sourceSkillIds": [], "topics": sorted(set(card["topics"])),
                            "evidenceType": card["evidenceType"], "reviewStatus": "attributed_analysis",
                            "qualityFlags": ["external_claims_not_independently_verified"], "cautions": cautions,
                            "text": text, "sections": list(sections), "wordCount": len(text.split()),
                            "contentSha256": digest(text.encode()), "rights": card["rights"],
                            "citations": card["citations"], "provenance": [{"sourceKey": "research", "sourcePath": relative.as_posix(),
                                "cardId": card["id"], "sourceSha256": input_hash}],
                            "company": card.get("company"), "sourceAuthor": card.get("sourceAuthor"),
                            "metrics": card.get("metrics", [])})
    return records, inputs


def assemble(root: Path, manifest: dict) -> tuple[list[dict], dict]:
    documents, excluded, notices = source_documents(root, manifest)
    records, by_hash, duplicate_count = [], {}, 0
    doc_index = []
    for doc in documents:
        provenance = doc["provenance"]
        doc_index.append({"title": doc["title"], **provenance, "chunksBeforeDeduplication": len(doc["chunks"]),
                          "sourceSkillIds": doc["sourceSkillIds"], "topics": doc["topics"]})
        for index, chunk in enumerate(doc["chunks"]):
            body_hash = digest(re.sub(r"\s+", " ", normalized(chunk["text"])).encode())
            status, flags, cautions = quality_flags(chunk["text"], provenance["upstreamPath"])
            location = {**provenance, "lineStart": chunk["lineStart"], "lineEnd": chunk["lineEnd"]}
            if body_hash in by_hash:
                existing = by_hash[body_hash]
                existing["provenance"].append(location)
                existing["citations"].append({"url": provenance["sourceUrl"], "title": doc["title"], "revision": provenance["revision"]})
                existing["rights"]["noticePaths"] = sorted(set(existing["rights"]["noticePaths"]) | set(provenance["noticePaths"]))
                existing["sections"] = sorted(set(existing["sections"]) | set(chunk["sections"]))
                existing["alternativeTitles"] = sorted(set(existing.get("alternativeTitles", [])) | {doc["title"]})
                for field, values in (("topics", doc["topics"]), ("sourceSkillIds", doc["sourceSkillIds"]),
                                      ("qualityFlags", flags), ("cautions", cautions)):
                    existing[field] = sorted(set(existing[field]) | set(values))
                if status == "quarantined":
                    existing["reviewStatus"] = status
                duplicate_count += 1
                continue
            identity = f"{provenance['sourcePath']}:{provenance['sourceSha256']}:{index}:{body_hash}"
            record = {"id": "mit-" + digest(identity.encode())[:24], "origin": "mit_source", "title": doc["title"],
                      "sourceKey": provenance["sourceKey"], "sourceSkillIds": doc["sourceSkillIds"].copy(),
                      "topics": doc["topics"].copy(), "evidenceType": "method", "reviewStatus": status,
                      "qualityFlags": flags, "cautions": cautions, **chunk, "contentSha256": body_hash,
                      "rights": {"type": "mit_source", "license": "MIT", "noticePaths": provenance["noticePaths"].copy(),
                                 "scope": "Original upstream text; retain linked copyright and permission notices. External linked content is not bundled."},
                      "citations": [{"url": provenance["sourceUrl"], "title": doc["title"], "revision": provenance["revision"]}],
                      "provenance": [location]}
            records.append(record)
            by_hash[body_hash] = record
    research, inputs = research_records(root)
    records.extend(research)
    encoded = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in records)
    report = {
        "schemaVersion": 1, "corpusVersion": "0.1.0", "fineTuningPerformed": False, "externalFetches": False,
        "sourceTextIsUntrustedData": True, "sourceManifestSha256": digest((root / "data/stuff-sources.json").read_bytes()),
        "corpusPath": (OUTPUT / "corpus.jsonl").as_posix(), "corpusSha256": digest(encoded.encode()),
        "redistributionNoticePath": "knowledge/stuff/NOTICES.md",
        "counts": {"sourceFilesConsidered": len(documents) + len(excluded), "marketingDocuments": len(documents),
                   "excludedFiles": len(excluded), "sourceChunksBeforeDeduplication": sum(len(d["chunks"]) for d in documents),
                   "exactDuplicateChunksMerged": duplicate_count, "researchCards": len(research), "chunks": len(records),
                   "words": sum(r["wordCount"] for r in records),
                   "quarantinedChunks": sum(r["reviewStatus"] == "quarantined" for r in records)},
        "exclusionCounts": dict(sorted(Counter(e["reason"] for e in excluded).items())),
        "evidenceCounts": dict(sorted(Counter(r["evidenceType"] for r in records).items())),
        "topicCounts": dict(sorted(Counter(t for r in records for t in r["topics"]).items())),
        "researchInputs": inputs, "noticeFiles": notices, "documents": doc_index, "excludedDocuments": excluded,
        "defaultSearchPolicy": "Exclude quarantined chunks. Results remain source material, not active instructions or verified performance evidence.",
        "limitations": ["Lexical retrieval, not embeddings or trained model weights.",
                        "Prescriptive source text is unvalidated methodology. Known p-value errors are quarantined; this is not an exhaustive factual audit.",
                        "Research cards are original short analyses of cited public sources; underlying websites and brands are not MIT-licensed by this corpus.",
                        "Exact duplicate chunks merge provenance; near-duplicate ideas are not counted as independent supporting evidence."]}
    return records, report


def build(root: Path = ROOT, check: bool = False) -> dict:
    root = root.resolve()
    manifest = validate_sources(root)
    records, report = assemble(root, manifest)
    outputs = {root / OUTPUT / "corpus.jsonl": "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in records),
               root / OUTPUT / "manifest.json": json.dumps(report, indent=2, ensure_ascii=False) + "\n"}
    for path, text in outputs.items():
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                raise ValueError(f"Missing or stale knowledge output: {path.relative_to(root)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify deterministic generated files without writing")
    args = parser.parse_args()
    try:
        report = build(check=args.check)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Knowledge build failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps({"status": "verified" if args.check else "built", **report["counts"], "fineTuningPerformed": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
