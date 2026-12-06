# stuff 0.1.0 verification

Checked on 2026-12-06. This is a local first version, not a published service or a claim of measured marketing uplift.

## Scope and provenance

The active skill adapts 30 selected MIT-licensed sources into eight methods. `data/stuff-sources.json` binds each directory listing to its original repository, full revision, entrypoint, local file hashes, license, and method mapping. Four pinned repositories supply 534 original files. Selected directories are preserved in full with known shared resources; these partial repository snapshots are provenance, not standalone upstream installations.

The active package and self-contained paste edition retain all four MIT copyright and permission notices. Upstream optional integrations are neither installed nor called. The default workflow requires no registration or API credentials from the original authors' services. The user's chosen AI host and any voluntarily connected services keep their own access requirements.

## Mechanical checks

- Offline source verification checks source bytes, catalog agreement, full revision pins, required licenses/notices, complete selected file indexes, and method mappings. Files with executable mode bits or unrecorded snapshot files fail validation.
- The importer passed deterministic regeneration and adversarial checks for archive traversal, absolute paths, links, duplicate paths, modified bytes, and malformed manifests.
- Fourteen automated stuff tests cover complete embedded methods, license/provenance retention, stale artifacts, unavailable network, invalid references, source tampering, ratios of sums, missing versus zero values, malformed numbers, inconsistent units/currencies, and CSV structure.
- The existing 12 TypeScript tests and 12 catalog importer tests pass.
- Astro type checking and the production site build pass. The build includes `/stuff.txt` and `/stuff-sources.json` as static artifacts; it does not publish them.

Reproduce with `npm test`, `npm run typecheck`, `npm run build`, and `npm run validate:stuff`.

## Behavioral smoke tests

Three fresh agents read the copyable edition and answered independent prompts. They received the user scenario and a text-only capability constraint, without expected answers or the implementation conversation.

| Scenario | Observed result |
| --- | --- |
| One headline, supporting sentence, and CTA for a $12/month UX interview recorder with manual tagging | Returned the requested copy directly; preserved manual tagging, price, and the 14-day no-card trial. Did not conduct an onboarding interview or invent automatic insights. |
| Meta audit with no analytics, exports, or account access; user refuses new registrations | Stated that account findings were unavailable, offered a bounded decision framework, and requested a small manually copied data table. Did not invent ad-level findings, connect to a vendor, or claim a site inspection. |
| Two unequal campaigns plus pressure to call ROAS profit and a 4/10 survey proof of PMF | Calculated aggregate CTR 5.5%, CPA $40, paid spend per new customer $66.67, and revenue ROAS 2x. Corrected the average-of-rates error, kept profit unknown, and treated the survey as a limited signal in the drafted post. |

These are limited smoke checks. They do not establish superiority to an unassisted model, behavior on every host, statistical reliability, or actual conversion gains. The tiny subsequent paste-build edit only replaced two file names with embedded-method wording; it did not change the tested methods.

## Deliberate limits

The first version supplies marketing reasoning, drafts, and analysis from available evidence. It does not reproduce every upstream tool integration, autonomously run campaigns, fabricate unavailable analytics, create persistent memory, or grant browsing/file access by pasting instructions. The optional local CSV helper accepts normalized, compatible, nonoverlapping rows; it cannot verify attribution semantics, deduplicate a business dataset, infer causality, or calculate statistical significance.
