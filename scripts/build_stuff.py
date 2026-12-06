#!/usr/bin/env python3
"""Build and verify the portable stuff skill without network access or dependencies."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from import_stuff_sources import validate as validate_sources
from package_stuff_knowledge import package as package_knowledge
from build_stuff_knowledge import validate_card

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/stuff"
VERSION = "0.6.0"
METHODS = (
    "context-and-strategy", "writing-and-conversion", "content-and-search", "voice",
    "acquisition", "lifecycle-and-growth", "measurement-and-experiments", "paid-audits", "first-customers",
)
REFERENCES = (*METHODS, "positioning-to-outreach", "decision-examples", "research-shelf", "connected-research", "client-memory", "customer-evidence")
SHELF_IDS = (
    "acquisition-dunford-positioning-alternatives-2021",
    "acquisition-stripe-landing-copy-method",
    "homepage-clerk-2026-12-06",
    "homepage-plausible-2026-12-06",
    "acquisition-tally-first-year-2021",
    "acquisition-intercom-personal-demo-2017",
    "acquisition-zapier-specific-pain-interview",
)
NOTICE_INPUTS = (
    ("Corey Haines — marketingskills", "data/notices/44eeb3fa279f1620.txt"),
    ("Profound — skills-marketing-library, including the listed Wispr Flow material", "data/notices/7c5b89e81acd1dd2.txt"),
    ("Manoj Bajaj — claude-gtm-plugin", "data/notices/9f34233824e65066.txt"),
    ("Daniel Agrici — claude-ads", "data/notices/dea72dae1cda9158.txt"),
)


def within_root(path: str) -> Path:
    target = (ROOT / path).resolve()
    if not target.is_relative_to(ROOT):
        raise ValueError(f"Path escapes project: {path}")
    return target


def read_manifest() -> dict:
    manifest = validate_sources(ROOT)
    if manifest.get("schemaVersion") != 1:
        raise ValueError("Unsupported stuff source manifest version")
    skills = manifest.get("skills", [])
    if not skills or len({s["id"] for s in skills}) != len(skills):
        raise ValueError("Source list must contain distinct, nonempty source IDs")
    for source in skills:
        if source.get("license") != "MIT":
            raise ValueError(f"Unreviewed source license: {source['id']}")
        if not re.fullmatch(r"[0-9a-f]{40}", source.get("revision", "")):
            raise ValueError(f"Unpinned source revision: {source['id']}")
        target = source.get("adaptationTarget", "")
        if target not in {f"skills/stuff/references/{m}.md" for m in METHODS}:
            raise ValueError(f"Source has no active method mapping: {source['id']}")
        if not within_root(target).is_file():
            raise ValueError(f"Missing adapted method: {target}")
        if not source.get("listingUrl", "").startswith("https://skills.marketing/skills/"):
            raise ValueError(f"Missing directory provenance: {source['id']}")
        if source["revision"] not in source.get("sourceUrl", ""):
            raise ValueError(f"Source URL does not pin revision: {source['id']}")
        if not source.get("localFiles") or source.get("entrypoint") not in {f["path"] for f in source["localFiles"]}:
            raise ValueError(f"Missing source entrypoint: {source['id']}")
        for record in source.get("localFiles", []):
            path = within_root(record["path"])
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
                raise ValueError(f"Source snapshot hash mismatch: {record['path']}")
    return manifest


def check_local_links(path: Path, text: str, generated_paths: set[Path] | None = None) -> None:
    for link in re.findall(r"\]\(([^\s)]+)(?:\s+[^)]*)?\)", text):
        if link.startswith(("https://", "http://", "#", "mailto:")):
            continue
        dest = (path.parent / link.split("#", 1)[0]).resolve()
        if not dest.is_relative_to(SKILL) or (not dest.is_file() and dest not in (generated_paths or set())):
            raise ValueError(f"Broken or external package link in {path.name}: {link}")


def portable_text(path: Path, text: str | None = None) -> str:
    text = path.read_text(encoding="utf-8") if text is None else text
    if path.name == "SKILL.md":
        text = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)
    for method in REFERENCES:
        text = text.replace(f"(references/{method}.md)", f"(#method-{method})")
        text = text.replace(f"({method}.md)", f"(#method-{method})")
        text = text.replace(f"`{method}.md`", f"the embedded {method.replace('-', ' ')} method")
    return text.strip()


def research_shelf() -> tuple[str, list[dict]]:
    cards = {}
    for name in ("homepages", "acquisition"):
        data = json.loads((ROOT / f"data/stuff-research/{name}.json").read_text())
        for card in data["cards"]:
            validate_card(card)
            if card["id"] in cards:
                raise ValueError(f"Duplicate research card: {card['id']}")
            cards[card["id"]] = card
    chosen = [cards[key] for key in SHELF_IDS]
    parts = ["# Research shelf\n\n"
             "Seven attributed examples selected for positioning, homepage copy, and early outreach. "
             "This shelf is embedded in the paste edition; the file package can search the larger corpus. "
             "These are original short analyses of public sources, not copied page bodies or proven winning templates. "
             "Source websites and articles are not relicensed by stuff. Methods, visible execution, and founder-reported outcomes are different evidence types. "
             "Use the conditions and limits below to decide whether an example fits; do not force all seven into a task.\n"]
    for card in chosen:
        citations = " · ".join(f"[{c['title']}]({c['url']}) (accessed {c['accessedAt']}; published {c['publishedAt'] or 'unknown'})" for c in card["citations"])
        parts.append(f"## {card['title']}\n\nID: `research-{card['id']}` · Evidence: `{card['evidenceType']}`\n\n"
                     + "**Observed/reported:** " + " ".join(card["observations"]) + "\n\n"
                     + "**Interpretation:** " + " ".join(card["inferences"]) + "\n\n"
                     + "**Transfer:** " + card["transfer"] + "\n\n"
                     + "**Limits:** " + card["limits"] + "\n\n"
                     + "**Outcomes:** " + card["outcomes"] + "\n\nSource: " + citations + "\n")
    return "\n".join(parts), chosen


def notices() -> str:
    sections = [
        "# Third-party notices\n",
        "stuff contains adaptations of the sources listed in SOURCES.json. "
        "Original authors retain their copyrights. Original source snapshots are kept separately "
        "under vendor/stuff and are not activated or executed by the stuff skill. "
        "The following copyright and permission notices travel with both the package and paste edition.\n",
    ]
    for (name, source_path), key in zip(NOTICE_INPUTS, ("corey", "profound", "gtm", "ads")):
        original = (ROOT / source_path).read_text(encoding="utf-8").strip()
        if not original.startswith("MIT License") or "Copyright" not in original:
            raise ValueError(f"Invalid license notice: {source_path}")
        if original != (ROOT / "vendor/stuff" / key / "LICENSE").read_text(encoding="utf-8").strip():
            raise ValueError(f"Notice does not match pinned source license: {source_path}")
        sections.append(f"## {name}\n\n{original}\n")
    sections.append(
        "Names of third-party products and platforms identify compatibility or provenance only. "
        "No affiliation, endorsement, access to those services, or rights to their trademarks are supplied.\n"
    )
    return "\n".join(sections)


def build_outputs(manifest: dict) -> dict[Path, str]:
    shelf, cards = research_shelf()
    shelf_path = SKILL / "references/research-shelf.md"
    sources = [
        {"id": s["id"], "title": s["title"], "listingUrl": s["listingUrl"],
         "sourceUrl": s["sourceUrl"], "revision": s["revision"], "license": s["license"],
         "method": s["adaptationTarget"].removeprefix("skills/stuff/")}
        for s in manifest["skills"]
    ]
    source_json = json.dumps({"version": VERSION, "sources": sources,
                             "embeddedResearch": [{"id": "research-" + c["id"], "evidenceType": c["evidenceType"],
                                                   "citations": c["citations"], "rights": c["rights"]} for c in cards]}, indent=2, ensure_ascii=False) + "\n"
    methods = [SKILL / "references" / f"{name}.md" for name in REFERENCES]
    for path in [SKILL / "SKILL.md", *methods]:
        check_local_links(path, shelf if path == shelf_path else path.read_text(), {shelf_path})
    frontmatter = (SKILL / "SKILL.md").read_text()
    if not frontmatter.startswith("---\nname: stuff\n") or "description:" not in frontmatter:
        raise ValueError("Invalid stuff skill frontmatter")
    parts = [
        f"# stuff — copy-and-paste edition · {VERSION}\n\n"
        "Paste this text into your AI conversation, then give it a marketing task and relevant product context. "
        "The working methods below are included in this text. Use them directly; no vendor signup, "
        "external module fetch, or local installation is required. Package-only scripts are optional helpers "
        "and are not attached by pasting this text. Seven research cards are embedded here; the full local corpus is not. "
        "Use the embedded shelf when file search is unavailable. Work within the tools and permissions the current host provides.\n",
        portable_text(SKILL / "SKILL.md"),
    ]
    for name, path in zip(REFERENCES, methods):
        parts.append(f'<a id="method-{name}"></a>\n\n{portable_text(path, shelf if path == shelf_path else None)}')
    parts.append("# Sources\n\nAdapted from these pinned, MIT-licensed source instructions. "
                 "These links document provenance; opening them is not required to use this edition.\n\n" +
                 "\n".join(f"- {s['id']}: {s['sourceUrl']}" for s in sources))
    parts.extend(["# stuff license\n\n" + (SKILL / "LICENSE").read_text().strip(), notices()])
    paste = "\n\n---\n\n".join(parts) + "\n"
    if re.search(r"\]\((?:references/|\.\./|scripts/)", paste):
        raise ValueError("Paste edition contains an unresolved package link")
    return {
        shelf_path: shelf,
        SKILL / "THIRD_PARTY_NOTICES.md": notices(),
        SKILL / "SOURCES.json": source_json,
        ROOT / "public/stuff.txt": paste,
        ROOT / "public/stuff-sources.json": source_json,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify generated files without writing")
    args = parser.parse_args()
    package_knowledge(ROOT, check=args.check)
    manifest = read_manifest()
    outputs = build_outputs(manifest)
    for path, content in outputs.items():
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                raise ValueError(f"Generated file is missing or stale: {path.relative_to(ROOT)}; run npm run build:stuff")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    paste = outputs[ROOT / "public/stuff.txt"]
    print(json.dumps({"status": "verified" if args.check else "built", "sources": len(manifest["skills"]),
                      "methods": len(METHODS), "connectedWorkflows": 3, "embeddedResearchCards": len(SHELF_IDS), "pasteCharacters": len(paste),
                      "pasteWords": len(paste.split()), "networkRequired": False}))


if __name__ == "__main__":
    main()
