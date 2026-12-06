#!/usr/bin/env python3
"""Vendor the configured approved MIT sources as inert, pinned reference snapshots.

No downloaded code is imported, installed, or executed. Run --offline to verify
the existing snapshot against the manifest and the project's source catalog.
Python 3.10+ and the standard library are sufficient.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tarfile
import tempfile
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path("data/stuff-sources.json")
VENDOR = Path("vendor/stuff")
MAX_ARCHIVE_BYTES = 80 * 1024 * 1024
MAX_MEMBER_BYTES = 12 * 1024 * 1024
MAX_SNAPSHOT_BYTES = 40 * 1024 * 1024
MAX_MEMBERS = 20000

COREY_GROUPS = {
    "context-and-strategy": "product-marketing customer-research competitors pricing marketing-plan competitor-profiling",
    "writing-and-conversion": "copywriting copy-editing cro marketing-psychology",
    "content-and-search": "content-strategy seo-audit ai-seo programmatic-seo schema",
    "acquisition": "social ads cold-email prospecting sales-enablement",
    "lifecycle-and-growth": "launch referrals lead-magnets emails churn-prevention",
    "measurement-and-experiments": "analytics",
    "first-customers": "marketing-loops marketing-ideas",
}
SOURCES = {
    "corey": {
        "repository": "coreyhaines31/marketingskills",
        "revision": "7f27586ad939437a79600c5643278073cdbc089d",
        "packages": [(f"skills/{slug}", group) for group, slugs in COREY_GROUPS.items() for slug in slugs.split()],
        "sharedPrefixes": ["tools/"],
        "sharedFiles": ["LICENSE", "README.md"],
        "dependencyNotes": [
            "Selected skill directories and the shared tools directory are preserved byte-for-byte; unselected skill directories and the original plugin installation are not included.",
            "Upstream integration helpers can require third-party API keys or accounts. They are inert reference files here, not dependencies of Stuff's manual, no-vendor-account workflow.",
            "Links to other upstream skills or tools do not imply those workflows are installed or executable in this snapshot.",
        ],
    },
    "profound": {
        "repository": "retieedra-profound/skills-marketing-library",
        "revision": "80293f156c27d3f90aedebfb3c27309769b2eec6",
        "packages": [("wisprflow/brand-voice", "voice"), ("profound/aeo-operator-2026", "content-and-search")],
        "sharedPrefixes": [],
        "sharedFiles": ["LICENSE", "README.md"],
        "dependencyNotes": [
            "Selected directories are complete; other library skills are not included.",
            "The AEO source names Profound datasets, metric labels, and optional platform integrations. Stuff's adaptation uses user-supplied evidence and does not require a Profound subscription or registration.",
            "Upstream observational benchmarks and dated platform claims are source material, not independently validated facts or promised outcomes.",
        ],
    },
    "gtm": {
        "repository": "manojbajaj95/claude-gtm-plugin",
        "revision": "0830a46f4cfbbc8642c07b5c3748afd8efd24571",
        "packages": [
            ("skills/ab-test-setup", "measurement-and-experiments"),
            ("skills/product-market-fit-analysis", "measurement-and-experiments"),
            ("skills/brand-messaging-and-positioning", "context-and-strategy"),
            ("skills/sales-and-revenue-operations", "acquisition"),
            ("skills/user-onboarding", "lifecycle-and-growth"),
        ],
        "sharedPrefixes": [],
        "sharedFiles": ["LICENSE", "README.md"],
        "dependencyNotes": [
            "Selected directories, including A/B reference guides and templates, are complete. The complete GTM plugin and other skills are not included.",
            "Experiment execution and measurement require the user's own data or existing tools; no original-author platform account is required for reading or adapting these instructions.",
            "Original statistical wording and product-market-fit heuristics are preserved for provenance, not endorsed without review; Stuff's active adaptation must distinguish hypotheses, estimates, and evidence.",
            "Sales benchmarks, scoring weights, hiring thresholds, comprehension targets, and first-win timing are source heuristics, not universal success criteria. Only reviewed narrow methods are adapted; no CRM, analytics subscription, or source-author account is required.",
        ],
    },
    "ads": {
        "repository": "agricidaniel/claude-ads",
        "revision": "660b53340df3a0fb58347d3b4ea5bd4feff3145b",
        "packages": [("plugins/paid-ads/skills/ads-meta", "paid-audits"), ("plugins/paid-ads/skills/ads-google", "paid-audits")],
        "sharedPrefixes": [
            "plugins/paid-ads/skills/ads/", "plugins/paid-ads/claude_ads_core/",
            "plugins/paid-ads/control-plane/",
        ],
        "sharedFiles": [
            "LICENSE", "THIRD_PARTY_NOTICES.md", "README.md", "pyproject.toml",
            "plugins/paid-ads/README.md", "plugins/paid-ads/requirements.lock",
            "plugins/paid-ads/scripts/diagnose_portable.py",
        ],
        "dependencyNotes": [
            "Selected Google and Meta skill directories, shared ads references, core Python source and schemas, control-plane definitions, and the portable diagnostic script are included as inert source files.",
            "This is not a standalone installation of Claude Ads. Other workers, plugin configuration, tests, assets, and optional integrations may be absent; original CLI/runtime completeness is not promised.",
            "The preserved core pyproject declares Python 3.11+ with no mandatory runtime packages; PDF generation and other optional integrations have separate dependencies that are not installed or bundled here.",
            "Stuff uses user-provided exports for manual audits by default. Live ad-platform API/MCP access would require the user's own permissions and is outside this no-vendor-account workflow.",
            "THIRD_PARTY_NOTICES.md preserves upstream distinctions between MIT project files, optional third-party dependencies, trademarks, APIs, and external materials.",
        ],
    },
}

README = """# Stuff upstream source snapshots

These are the {source_count} approved MIT source packages, pinned to the revisions in
`data/stuff-sources.json`. Original bytes, attribution, license files, and relevant
third-party notices are retained. This directory is provenance and reference data:
do not auto-load its SKILL.md files or run its scripts as part of Stuff.

The active, reviewed skill lives in `skills/stuff/`. It uses user-provided context
and exports by default and does not require registration on the original authors'
platforms. Optional APIs, subscriptions, CLIs, and third-party dependencies named
inside these original files are not installed, activated, or required by Stuff.

Every selected package directory is copied in full. Known shared resources are
also preserved and inventoried in the manifest. These are deliberately partial
repository snapshots, not complete standalone installations of the source plugins.
The manifest records the exact included paths and dependency limitations.

Rebuild: `python3 scripts/import_stuff_sources.py`
Verify without network: `python3 scripts/import_stuff_sources.py --offline`
Reuse downloaded archives: add `--archive-cache /path/to/cache` to the rebuild.
Only HTTPS public GitHub archives are fetched; no authentication is used, and no
upstream code is executed. Vendored files are stored without executable bits.
"""


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_path(value: str) -> str:
    """Reject traversal and platform-dependent names before using archive paths."""
    if not value or "\\" in value or "\x00" in value or value.startswith("/"):
        raise ValueError(f"Unsafe relative path: {value!r}")
    parts = value.split("/")
    if any(part in ("", ".", "..") or ":" in part for part in parts):
        raise ValueError(f"Unsafe relative path: {value!r}")
    if PurePosixPath(value).is_absolute():
        raise ValueError(f"Unsafe relative path: {value!r}")
    return value


def file_record(source_key: str, source_path: str, data: bytes) -> dict:
    return {"path": f"{VENDOR.as_posix()}/{source_key}/{source_path}",
            "sourcePath": source_path, "sha256": digest(data), "bytes": len(data)}


def catalog_selection(root: Path) -> dict:
    catalog = json.loads((root / "data/catalog.json").read_text())
    chosen = {}
    for key, config in SOURCES.items():
        for package, _ in config["packages"]:
            if (key, package) in chosen:
                raise ValueError(f"Duplicate configured source package: {key}/{package}")
            path = f"{package}/SKILL.md"
            matches = [item for item in catalog if item.get("repository", {}).get("url") ==
                       f"https://github.com/{config['repository']}" and
                       item.get("repository", {}).get("skillPath") == path]
            if len(matches) != 1:
                raise ValueError(f"Expected one catalog entry for {key}/{path}, found {len(matches)}")
            item = matches[0]
            if item["repository"]["revision"] != config["revision"]:
                raise ValueError(f"Pinned revision changed in catalog for {key}/{path}")
            if item["license"]["identifier"] != "MIT" or item["license"]["redistribution"] != "permitted":
                raise ValueError(f"Expected redistributable MIT source: {key}/{path}")
            raw = (root / safe_path(item["instructions"]["localPath"])).read_bytes()
            if digest(raw) != item["instructions"]["contentHash"]:
                raise ValueError(f"Catalog instruction cache hash mismatch: {key}/{path}")
            chosen[(key, package)] = item
    return chosen


class PublicHTTPSRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://codeload.github.com/"):
            raise ValueError(f"Unexpected archive redirect: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_archive(config: dict, cache: Path) -> tuple[Path, str]:
    revision = config["revision"]
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("A full pinned revision is required")
    url = f"https://codeload.github.com/{config['repository']}/tar.gz/{revision}"
    target = cache / f"{config['repository'].replace('/', '--')}--{revision}.tar.gz"
    if target.exists():
        if target.is_symlink() or not target.is_file() or target.stat().st_size > MAX_ARCHIVE_BYTES:
            raise ValueError(f"Invalid archive cache file: {target}")
        return target, url
    cache.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "stuff-source-importer/1", "Accept": "application/gzip"})
    # No .netrc, tokens, cookies, authorization headers, or authenticated clients.
    opener = urllib.request.build_opener(PublicHTTPSRedirect())
    fd, temp_name = tempfile.mkstemp(prefix="archive-", dir=cache)
    try:
        with os.fdopen(fd, "wb") as out, opener.open(request, timeout=45) as response:
            length = response.headers.get("Content-Length")
            if length and int(length) > MAX_ARCHIVE_BYTES:
                raise ValueError("Archive exceeds download limit")
            total = 0
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_ARCHIVE_BYTES:
                    raise ValueError("Archive exceeds download limit")
                out.write(chunk)
        os.replace(temp_name, target)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
    return target, url


def selected_archive_files(archive: Path, config: dict) -> tuple[dict[str, bytes], list[str]]:
    prefixes = [package + "/" for package, _ in config["packages"]] + config["sharedPrefixes"]
    exact = set(config["sharedFiles"])
    output, roots, seen = {}, set(), set()
    total = 0
    with tarfile.open(archive, "r:gz") as tar:
        for count, member in enumerate(tar, start=1):
            if count > MAX_MEMBERS:
                raise ValueError("Archive member limit exceeded")
            name = safe_path(member.name.rstrip("/"))
            parts = name.split("/", 1)
            roots.add(parts[0])
            if len(roots) != 1:
                raise ValueError("Expected a single archive root")
            if len(parts) == 1:
                if not member.isdir():
                    raise ValueError("Archive root must be a directory")
                continue
            rel = safe_path(parts[1])
            if rel in seen:
                raise ValueError(f"Duplicate archive path: {rel}")
            seen.add(rel)
            wanted = rel in exact or any(rel.startswith(prefix) for prefix in prefixes)
            if not wanted or member.isdir():
                continue
            if not member.isfile():
                raise ValueError(f"Selected source is not a regular file: {rel}")
            if member.size < 0 or member.size > MAX_MEMBER_BYTES:
                raise ValueError(f"Source file exceeds size limit: {rel}")
            total += member.size
            if total > MAX_SNAPSHOT_BYTES:
                raise ValueError("Selected snapshot exceeds size limit")
            stream = tar.extractfile(member)
            if stream is None:
                raise ValueError(f"Cannot read regular file: {rel}")
            raw = stream.read(MAX_MEMBER_BYTES + 1)
            if len(raw) != member.size:
                raise ValueError(f"Archive size mismatch: {rel}")
            output[rel] = raw
    for package, _ in config["packages"]:
        if package + "/SKILL.md" not in output:
            raise ValueError(f"Missing selected entrypoint: {package}")
    if "LICENSE" not in output:
        raise ValueError("Root license missing")
    missing_shared = sorted(exact - output.keys())
    return output, missing_shared


def verify_catalog_bytes(root: Path, item: dict, files: dict[str, bytes]) -> None:
    path = item["repository"]["skillPath"]
    if digest(files[path]) != item["instructions"]["contentHash"]:
        raise ValueError(f"Upstream SKILL differs from catalog snapshot: {path}")
    notices = item["license"]["noticePaths"]
    if not notices or not any((root / safe_path(path)).read_bytes() == files["LICENSE"] for path in notices):
        raise ValueError(f"Upstream LICENSE differs from catalog notices: {path}")


def generate(root: Path, cache: Path) -> dict:
    selected = catalog_selection(root)
    manifest = {
        "schemaVersion": 1,
        "purpose": "Inert, byte-preserved upstream reference snapshots; not an installed or automatically activated skill runtime.",
        "catalogPath": "data/catalog.json",
        "accountPolicy": "The active Stuff adaptation requires no original-author platform account by default. Optional upstream integrations remain inert.",
        "snapshots": [], "skills": [],
    }
    root.joinpath("vendor").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".stuff-import-", dir=root / "vendor") as temp:
        staged = Path(temp) / "stuff"
        staged.mkdir()
        (staged / "README.md").write_text(README.format(source_count=len(selected)))
        for key, config in SOURCES.items():
            archive, url = fetch_archive(config, cache)
            files, missing_shared = selected_archive_files(archive, config)
            for package, _ in config["packages"]:
                verify_catalog_bytes(root, selected[(key, package)], files)
            records = [file_record(key, path, raw) for path, raw in sorted(files.items())]
            license_records = [record for record in records if record["sourcePath"] in ("LICENSE", "THIRD_PARTY_NOTICES.md")]
            package_prefixes = tuple(package + "/" for package, _ in config["packages"])
            shared_records = [record for record in records if not record["sourcePath"].startswith(package_prefixes)]
            for path, raw in files.items():
                destination = staged / key / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(raw)
                destination.chmod(0o644)
            manifest["snapshots"].append({
                "sourceKey": key, "repository": f"https://github.com/{config['repository']}",
                "revision": config["revision"], "archiveUrl": url,
                "archiveSha256": digest(archive.read_bytes()), "archiveBytes": archive.stat().st_size,
                "license": "MIT", "licenseFiles": license_records,
                "coverage": {"selectedDirectories": [package for package, _ in config["packages"]],
                             "selectedDirectoriesComplete": True, "wholeRepository": False,
                             "standaloneRuntime": False, "sharedPrefixes": config["sharedPrefixes"],
                             "sharedFiles": config["sharedFiles"], "missingSharedFiles": missing_shared},
                "dependencyNotes": config["dependencyNotes"], "localFiles": records,
                "sharedLocalFiles": [record["path"] for record in shared_records],
            })
            for package, group in config["packages"]:
                item = selected[(key, package)]
                own = [record for record in records if record["sourcePath"].startswith(package + "/")]
                manifest["skills"].append({
                    "id": f"{key}/{package.rsplit('/', 1)[-1]}", "catalogId": item["id"],
                    "title": item["title"], "sourceKey": key,
                    "listingUrl": item["listingUrls"][0], "sourceUrl": item["sourceUrl"],
                    "originalUrl": item["sourceUrl"], "revision": config["revision"],
                    "license": "MIT", "licenseUrl": item["license"]["url"],
                    "entrypoint": f"{VENDOR.as_posix()}/{key}/{package}/SKILL.md",
                    "packagePath": package, "sourceContentHash": item["instructions"]["contentHash"],
                    "localFiles": own + license_records,
                    "sharedFilesSourceKey": key, "dependencyNotes": config["dependencyNotes"],
                    "adaptationTarget": f"skills/stuff/references/{group}.md",
                    "coverage": "Complete selected directory plus shared source resources inventoried in its snapshot; not a standalone upstream runtime.",
                })
            print(f"{key}: {len(config['packages'])} skills, {len(records)} files, {sum(record['bytes'] for record in records):,} bytes; MIT")
            if missing_shared:
                print(f"  Optional shared files absent at pinned revision: {', '.join(missing_shared)}")
        # Swap only the directory owned by this importer, retaining a rollback copy
        # until the complete manifest has been written.
        destination = root / VENDOR
        backup = Path(temp) / "previous"
        if destination.is_symlink():
            raise ValueError("Refusing to replace a symlinked vendor directory")
        if destination.exists():
            destination.rename(backup)
        try:
            staged.rename(destination)
            encoded = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
            manifest_temp = root / MANIFEST.with_suffix(".json.tmp")
            manifest_temp.write_bytes(encoded)
            os.replace(manifest_temp, root / MANIFEST)
        except Exception:
            if destination.exists():
                shutil.rmtree(destination)
            if backup.exists():
                backup.rename(destination)
            raise
    return manifest


def validate(root: Path) -> dict:
    # Resolve platform aliases such as macOS /tmp -> /private/tmp; reject
    # symlinks inside the actual source tree below this trusted root.
    root = root.resolve()
    selected = catalog_selection(root)
    manifest = json.loads((root / MANIFEST).read_text())
    if manifest.get("schemaVersion") != 1 or len(manifest.get("skills", [])) != len(selected):
        raise ValueError(f"Expected manifest schema 1 and exactly {len(selected)} configured skills")
    snapshots = {item["sourceKey"]: item for item in manifest["snapshots"]}
    if len(manifest["snapshots"]) != len(SOURCES) or set(snapshots) != set(SOURCES):
        raise ValueError("Snapshot source selection changed")
    expected_ids = {f"{key}/{package.rsplit('/', 1)[-1]}" for key, cfg in SOURCES.items() for package, _ in cfg["packages"]}
    if {item["id"] for item in manifest["skills"]} != expected_ids:
        raise ValueError("Skill source selection changed")
    for key, snapshot in snapshots.items():
        config = SOURCES[key]
        if (snapshot["revision"] != config["revision"] or snapshot["license"] != "MIT" or
                snapshot["repository"] != f"https://github.com/{config['repository']}"):
            raise ValueError(f"Snapshot pin/license changed: {key}")
        if not snapshot["localFiles"]:
            raise ValueError(f"Empty snapshot file index: {key}")
        paths = set()
        records = {}
        for record in snapshot["localFiles"]:
            path = safe_path(record["path"])
            expected = f"{VENDOR.as_posix()}/{key}/{safe_path(record['sourcePath'])}"
            if path != expected or path in paths:
                raise ValueError(f"Unexpected or duplicate recorded path: {path}")
            paths.add(path)
            local = root / path
            if local.is_symlink() or not local.is_file() or any(parent.is_symlink() for parent in local.parents):
                raise ValueError(f"Not a regular local source file: {path}")
            if local.stat().st_mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH):
                raise ValueError(f"Inert source file has executable bits: {path}")
            raw = local.read_bytes()
            if len(raw) != record["bytes"] or digest(raw) != record["sha256"]:
                raise ValueError(f"Source hash/size mismatch: {path}")
            records[record["sourcePath"]] = raw
        actual = {path.relative_to(root).as_posix() for path in (root / VENDOR / key).rglob("*") if not path.is_dir()}
        if actual != paths:
            raise ValueError(f"Unrecorded or missing snapshot files: {key}")
        for package, _ in SOURCES[key]["packages"]:
            verify_catalog_bytes(root, selected[(key, package)], records)
        record_index = {record["path"]: record for record in snapshot["localFiles"]}
        required_notice_paths = ["LICENSE"] + (["THIRD_PARTY_NOTICES.md"] if key == "ads" else [])
        notice_records = [record_index[f"{VENDOR.as_posix()}/{key}/{path}"] for path in required_notice_paths]
        if snapshot["licenseFiles"] != notice_records:
            raise ValueError(f"Missing or inconsistent license/notice records: {key}")
        for skill in (skill for skill in manifest["skills"] if skill["sourceKey"] == key):
            item = selected[(key, skill["packagePath"])]
            package = skill["packagePath"]
            group = dict(config["packages"])[package]
            expected_entrypoint = f"{VENDOR.as_posix()}/{key}/{package}/SKILL.md"
            expected_files = [record for record in snapshot["localFiles"] if record["sourcePath"].startswith(package + "/")] + notice_records
            if (skill["id"] != f"{key}/{package.rsplit('/', 1)[-1]}" or
                    skill["catalogId"] != item["id"] or skill["revision"] != config["revision"] or
                    skill["license"] != "MIT" or skill["licenseUrl"] != item["license"]["url"] or
                    skill["sourceUrl"] != item["sourceUrl"] or skill["originalUrl"] != item["sourceUrl"] or
                    skill["listingUrl"] not in item["listingUrls"] or
                    skill["entrypoint"] != expected_entrypoint or
                    skill["sourceContentHash"] != item["instructions"]["contentHash"] or
                    skill["adaptationTarget"] != f"skills/stuff/references/{group}.md" or
                    skill["sharedFilesSourceKey"] != key):
                raise ValueError(f"Skill provenance mismatch: {skill['id']}")
            if (not skill["localFiles"] or skill["localFiles"] != expected_files or
                    record_index[expected_entrypoint]["sha256"] != item["instructions"]["contentHash"]):
                raise ValueError(f"Skill file index mismatch: {skill['id']}")
    if any(skill["sourceKey"] not in SOURCES for skill in manifest["skills"]):
        raise ValueError("Unexpected skill sourceKey")
    total = sum(len(snapshot["localFiles"]) for snapshot in snapshots.values())
    print(f"Verified offline: {len(selected)} skills, {len(snapshots)} pinned MIT sources, {total} byte-preserved files; catalog SKILL and LICENSE hashes match.")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Validate local files only; never download or execute anything")
    parser.add_argument("--archive-cache", type=Path, help="Reuse/store public pinned source archives in this directory")
    args = parser.parse_args()
    try:
        if args.offline:
            validate(ROOT)
        elif args.archive_cache:
            generate(ROOT, args.archive_cache.resolve())
            validate(ROOT)
        else:
            with tempfile.TemporaryDirectory(prefix="stuff-source-archives-") as cache:
                generate(ROOT, Path(cache))
            validate(ROOT)
    except (OSError, ValueError, KeyError, TypeError, tarfile.TarError) as error:
        print(f"Source import failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
