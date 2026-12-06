#!/usr/bin/env python3
"""Validate and report on local correction cases; no network or model training."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "learning/schema.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def read_json(path):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError(f"Non-finite JSON value: {value}")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs, parse_constant=invalid)


def check_schema(value, spec, location="case"):
    """Validate the subset used by our bundled JSON Schema, without dependencies."""
    types = {"object": dict, "array": list, "string": str, "boolean": bool,
             "integer": int, "null": type(None)}
    if "type" in spec:
        allowed = spec["type"] if isinstance(spec["type"], list) else [spec["type"]]
        require(any(type(value) is types[t] for t in allowed), f"{location}: expected {allowed}")
    if "enum" in spec:
        require(value in spec["enum"], f"{location}: invalid value {value!r}")
    if "const" in spec:
        require(type(value) is type(spec["const"]) and value == spec["const"], f"{location}: wrong version")
    if isinstance(value, str):
        require(len(value.strip()) >= spec.get("minLength", 0), f"{location}: blank text")
        if "pattern" in spec:
            require(re.fullmatch(spec["pattern"], value) is not None, f"{location}: invalid identifier")
    if type(value) is int and "minimum" in spec:
        require(value >= spec["minimum"], f"{location}: below minimum")
    if isinstance(value, list):
        require(len(value) >= spec.get("minItems", 0), f"{location}: too few items")
        if spec.get("uniqueItems"):
            require(len({encoded(v) for v in value}) == len(value), f"{location}: duplicate items")
        for i, item in enumerate(value):
            check_schema(item, spec.get("items", {}), f"{location}[{i}]")
    if isinstance(value, dict):
        require(len(value) >= spec.get("minProperties", 0), f"{location}: empty object")
        require(set(spec.get("required", [])) <= value.keys(), f"{location}: missing required fields")
        props, extra = spec.get("properties", {}), spec.get("additionalProperties", True)
        for key, item in value.items():
            require(key in props or extra is not False, f"{location}: unexpected field {key}")
            check_schema(item, props.get(key, extra if isinstance(extra, dict) else {}), f"{location}.{key}")


def content_fingerprint(case):
    """Bind approval to content, excluding the review log to avoid circular hashes."""
    payload = {key: value for key, value in case.items() if key != "review"}
    payload["evidence"] = [entry for entry in case["evidence"] if entry["kind"] != "human_review"]
    return digest(encoded(payload).encode("utf-8"))


def validate_case(case, schema=None):
    check_schema(case, schema or read_json(SCHEMA))
    label = case["id"]
    evidence = {e["id"]: e for e in case["evidence"]}
    require(len(evidence) == len(case["evidence"]), f"{label}: duplicate evidence IDs")
    for section in ("rights", "review", "observedOutcomes", "provenance"):
        require(set(case[section]["evidenceIds"]) <= evidence.keys(), f"{label}: unresolved {section} evidence IDs")
    def has_evidence(section, kind):
        return any(evidence[i]["kind"] == kind for i in case[section]["evidenceIds"])
    draft, corrected = case["draftArtifacts"], case["correctedArtifacts"]
    require(draft.keys() == corrected.keys(), f"{label}: artifact keys differ")
    for correction in case["corrections"]:
        key = correction["artifact"]
        require(key in draft and correction["before"] in draft[key] and correction["after"] in corrected[key],
                f"{label}: correction must quote its draft and corrected artifact")
        require(correction["before"] != correction["after"], f"{label}: correction does not change text")
    changed = {key for key in draft if draft[key] != corrected[key]}
    require(all(c["artifact"] in changed for c in case["corrections"]), f"{label}: correction cites an unchanged artifact")
    require(changed <= {c["artifact"] for c in case["corrections"]}, f"{label}: changed artifact lacks correction reason")
    review, rights, outcomes = case["review"], case["rights"], case["observedOutcomes"]
    require(review["type"] == "human" or review["status"] != "approved", f"{label}: only human review can be approved")
    require((review["type"] == "none") == (review["status"] == "unreviewed"), f"{label}: inconsistent review status")
    require(review["type"] == "none" or review["reviewer"] is not None, f"{label}: reviewer must be identified")
    require(review["type"] != "none" or (review["reviewer"] is None and not review["evidenceIds"]),
            f"{label}: unreviewed cases cannot claim a reviewer")
    if review["status"] == "approved":
        require(has_evidence("review", "human_review"), f"{label}: approval requires human review evidence")
        require(review.get("contentSha256") == content_fingerprint(case),
                f"{label}: human approval content hash missing or stale; obtain review of this revision")
    if rights["status"] == "permission_granted":
        require(has_evidence("rights", "permission"), f"{label}: permission requires evidence")
    require(not rights["trainingAllowed"] or rights["status"] in ("original_synthetic", "permission_granted"),
            f"{label}: training permission contradicts rights status")
    require(rights["status"] != "original_synthetic" or case["origin"] == "synthetic", f"{label}: real data cannot claim synthetic rights")
    if outcomes["status"] == "observed":
        require(case["origin"] == "real", f"{label}: synthetic cases cannot claim observed outcomes")
        require(has_evidence("observedOutcomes", "outcome") and outcomes["measurementWindow"] is not None
                and outcomes["denominator"] is not None and outcomes["attributionLimits"] is not None,
                f"{label}: observed outcomes require evidence, window, denominator and attribution limits")
    else:
        require(not outcomes["evidenceIds"] and all(outcomes[k] is None for k in
                ("measurementWindow", "denominator", "attributionLimits")), f"{label}: unknown outcomes must stay unknown")
    return case


def normalized(text):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold(), flags=re.UNICODE))


def local_file(root, relative):
    path = Path(relative)
    require(not path.is_absolute() and ".." not in path.parts, f"Unsafe path: {relative}")
    target = (root / path).resolve()
    require(target.is_relative_to(root.resolve()) and target.is_file(), f"Missing or unsafe file: {relative}")
    return target


def protected_files(root):
    manifest = root / "learning/protected-evals.json"
    if not manifest.exists():
        return []
    data = read_json(local_file(root, "learning/protected-evals.json"))
    require(data.get("schemaVersion") == 1 and isinstance(data.get("files"), list), "Invalid protected evaluation manifest")
    seen = set()
    for item in data["files"]:
        relative, expected = item["path"], item["sha256"]
        require(relative.startswith("evals/") and relative not in seen, "Invalid or duplicate protected evaluation path")
        require(re.fullmatch(r"[0-9a-f]{64}", expected) is not None, "Invalid protected evaluation hash")
        seen.add(relative)
        require(digest(local_file(root, relative).read_bytes()) == expected, f"Protected evaluation changed: {relative}")
    return sorted(data["files"], key=lambda item: item["path"])


def eligible(case, include_synthetic=False):
    if case["split"] != "train" or not case["rights"]["trainingAllowed"]:
        return False
    if case["origin"] == "real":
        return case["review"]["type"] == "human" and case["review"]["status"] == "approved" and case["rights"]["status"] == "permission_granted"
    return include_synthetic and case["review"]["type"] == "model" and case["review"]["status"] == "candidate" and case["rights"]["status"] == "original_synthetic"


def assemble(root=ROOT):
    root = Path(root).resolve()
    schema = read_json(SCHEMA)
    cases, inputs, seen_ids, groups = [], [], set(), {}
    protected = protected_files(root)
    for path in sorted((root / "learning/cases").glob("*.json")):
        relative = path.relative_to(root).as_posix()
        path = local_file(root, relative)
        case = validate_case(read_json(path), schema)
        require(case["id"] not in seen_ids, f"Duplicate case ID: {case['id']}")
        seen_ids.add(case["id"])
        for field in ("company", "sourceFamily", "rawBrief"):
            key = (field, normalized(case[field]))
            require(key not in groups or groups[key] == case["split"], f"Split leakage by {field}: {case['id']}")
            groups[key] = case["split"]
        cases.append(case)
        inputs.append({"path": relative, "sha256": digest(path.read_bytes())})
    require(cases, "No learning cases found in learning/cases/*.json")
    cases.sort(key=lambda c: c["id"])
    report = {"schemaVersion": 1, "fineTuningPerformed": False, "externalFetches": False,
              "caseCount": len(cases), "caseSetSha256": digest(encoded(cases).encode()),
              "schemaSha256": digest(SCHEMA.read_bytes()), "inputs": inputs,
              "counts": {field: dict(sorted(Counter(c[field] for c in cases).items())) for field in ("origin", "split")},
              "reviewCounts": dict(sorted(Counter(f"{c['review']['type']}:{c['review']['status']}" for c in cases).items())),
              "realExportEligibleIds": [c["id"] for c in cases if eligible(c)],
              "syntheticExportEligibleIds": [c["id"] for c in cases if c["origin"] == "synthetic" and eligible(c, True)],
              "protectedEvaluations": protected,
              "limitations": ["Model-reviewed synthetic cases are learning/regression candidates, not human expert ground truth.",
                              "Validation checks structure and declared evidence, not authenticity of consent, review or outcomes.",
                              "Company, source-family and normalized-brief split checks do not detect every semantic near-duplicate.",
                              "No model weights changed; no measured performance improvement is established."]}
    return cases, report


def build(root=ROOT, check=False):
    _, report = assemble(root)
    path, content = Path(root) / "learning/report.json", encoded(report)
    if check:
        require(path.is_file() and path.read_text(encoding="utf-8") == content, "Missing or stale learning/report.json; run build")
    else:
        require(not path.is_symlink() and path.parent.resolve().is_relative_to(Path(root).resolve()), "Unsafe report output path")
        path.write_text(content, encoding="utf-8")
    return report


def export(root, output, include_synthetic=False):
    cases, report = assemble(root)
    selected = [c for c in cases if eligible(c, include_synthetic)]
    require(selected, "No eligible train examples; export refused. Real cases need evidenced human approval and explicit training permission; synthetic candidates need --include-synthetic and trainingAllowed=true.")
    records = [{"schemaVersion": 1, "label": "human_approved_real" if c["origin"] == "real" else "synthetic_model_candidate",
                "expertGroundTruth": False, "caseSetSha256": report["caseSetSha256"], "case": c} for c in selected]
    output = Path(output)
    require(not output.exists(), f"Export output already exists: {output}")
    with output.open("x", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return len(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate", help="Validate cases and protected fixtures without writing")
    fingerprint_parser = sub.add_parser("fingerprint", help="Print the exact case-content hash for a future human review; never approve")
    fingerprint_parser.add_argument("casepath", type=Path)
    build_parser = sub.add_parser("build", help="Write a deterministic learning/report.json")
    build_parser.add_argument("--check", action="store_true", help="Check report freshness without writing")
    export_parser = sub.add_parser("export", help="Export permissioned train cases as labeled local JSONL; never upload")
    export_parser.add_argument("--output", required=True, type=Path)
    export_parser.add_argument("--include-synthetic", action="store_true", help="Explicitly include reusable original synthetic model candidates")
    args = parser.parse_args()
    try:
        if args.command == "fingerprint":
            case = read_json(args.casepath)
            check_schema(case, read_json(SCHEMA))
            print(content_fingerprint(case))
        elif args.command == "export":
            count = export(ROOT, args.output, args.include_synthetic)
            print(json.dumps({"status": "exported", "cases": count, "fineTuningPerformed": False}))
        else:
            report = assemble()[1] if args.command == "validate" else build(check=args.check)
            print(json.dumps({"status": "valid" if args.command == "validate" else "checked" if args.check else "built",
                              "cases": report["caseCount"], "realExportEligible": len(report["realExportEligibleIds"]),
                              "syntheticExportEligible": len(report["syntheticExportEligibleIds"]), "fineTuningPerformed": False}))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Learning data failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
