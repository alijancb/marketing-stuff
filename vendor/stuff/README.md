# Stuff upstream source snapshots

These are the 35 approved MIT source packages, pinned to the revisions in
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
