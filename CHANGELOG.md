# Changelog

Versions below describe the local stuff skill and repository work. They do not indicate a published website, trained model, or measured customer benefit. Verification records preserve the evidence available at each version.

## Website business context — 2026-12-06

- Replaced the homepage setup prompts with one website field and a compact saved business brief. The skill catalog and optional own-agent installation remain available.
- Added real, bounded public-page reading, exact source evidence and optional server-side Treg synthesis. Missing or inaccessible content is reported instead of invented.
- Added private browser-scoped server memory, corrections, refresh, copy and deletion. Refresh preserves corrections and cannot recreate a record deleted in another tab.
- Added a Node runtime, persistent-storage configuration, public-IP validation, request limits and functional browser coverage. Web memory remains separate from the portable agent skill.

[Verification](docs/web-context-verification.md)

## 0.6.0 — 2026-12-06

- Added customer-evidence research through the user's Treg connection: inspect original reviews/discussions, retain jobs and workarounds, deduplicate voices and check contrary evidence before choosing an audience and offer.
- Connected that evidence to first-customer work, positioning and client memory; public reports remain attributed signals and strategy remains a hypothesis until actual outcomes support it.
- Added an explicit public-signal classification for web-extracted reviews and community pages. Social sources cannot be promoted into product facts or customer measurements by the adapter.
- Included the new workflow in the complete package and generated paste edition. Existing source imports and the shared knowledge corpus are unchanged; private research remains outside Git.

[Verification](docs/stuff-v06-verification.md)

## 0.5.0 — 2026-12-06

- Positioned Stuff as a self-learning marketing engineer, with learning defined as client-specific memory, corrections and evidence-backed decisions; no model-weight training or outcome improvement is claimed.
- Added local per-client SQLite memory, source observation history, refresh deduplication, scoped results and lessons, stale/conflict warnings and append-only retractions. Shared skill sources remain separate from private client data.
- Added an offline Treg response adapter for supported website, X and LinkedIn response shapes. The user's host performs live calls; the helpers store no credentials and make no network requests.
- Added optional Treg-backed research through each user's own AI-host connection and selected team, with scoped research, cost accounting, and a supplied-context fallback. No shared account, credential storage or sending integration was added.
- Made first-message, follow-up and contextual-reply help explicit; research serves the requested message rather than replacing it.
- Included the connection guidance in the complete package and generated paste edition.

[Verification](docs/stuff-v05-verification.md)

## 0.4.0 — 2026-12-06

- Added a connected first-customer workflow: evidence, qualification, a feasible offer, outreach drafts, reply review, and one next decision carried between runs.
- Imported complete MIT `marketing-loops` and `marketing-ideas` packages at the existing pin; adapted manual review and channel selection without upstream automation defaults or universal success thresholds. Now 37 sources, nine methods and 720 local knowledge records.
- Added a portable offline CSV outreach reviewer with explicit denominators, unknown coverage, observation windows and cross-experiment follow-up holds; 12 new tests.
- Preserved a fresh two-case, four-answer comparison with ordinary chat. Both met the practical checklist; no clear superiority or customer uplift was established.
- Updated README positioning and usage around marketing engineering for first customers.

[Verification](docs/stuff-v04-verification.md) · [Source review](data/stuff-v04-source-review.json)

## Repository groundwork — 2026-12-06

- Reworked the repository README around the copy-and-paste skill, the connected positioning → homepage → outreach workflow, and a clearly fictional example.
- Moved setup, catalog imports, provenance, knowledge tools, and rendering boundaries into a development guide; added contribution guidance.
- Added six original synthetic correction candidates, an offline validator and exporter, deterministic reports, and split checks. Human approvals are bound to the reviewed content hash; all 61 historical evaluation files remain protected. This is repository and data work; no model weights have been trained.
- Added continuous-integration checks for tests, types, generated artifacts, learning records, and the production build.

## 0.3.0 — 2026-12-06

- Made customer facts, actual alternatives, qualification, and product constraints explicit inputs to decisions. Added requirements for a finished useful sample and feasible next action.
- Added three original fictional decision examples and five selected MIT source skills covering competitor profiling, positioning, sales enablement, qualification, and onboarding.
- Brought the selection to 35 source skills across four pinned repositories. The local corpus contains 674 records; the paste edition retains eight methods and seven research cards.
- Preserved a frozen comparison of nine first answers across three cases. It found no decisive practical advantage over ordinary AI with the same evidence; one case improved on v0.2 by respecting the support allowance.

[Verification and comparison](docs/stuff-v03-verification.md) · [Source review](data/stuff-v03-source-review.json)

## 0.2.0 — 2026-12-06

- Connected positioning, homepage copy, and outreach around one audience, alternative, supported claim, offer, and next action.
- Packaged 581 attributed knowledge records with notices and a standalone local search helper. Embedded seven selected research cards in the portable edition.
- Added retrieval checks and a three-condition development comparison. The skill, ordinary AI, and ordinary AI with matched evidence were essentially tied in practical value in that single-task run.

[Verification](docs/stuff-v02-verification.md)

## 0.1.0 — 2026-12-06

- Created the stuff skill with eight adapted marketing methods from 30 selected MIT-licensed sources across four pinned repositories.
- Added a self-contained paste edition, preserved source snapshots and notices, reproducible builds, integrity checks, and an optional local CSV metrics helper.
- Checked three text-only behavioral scenarios covering copy, an audit without account access, and metric interpretation. These smoke checks did not establish marketing uplift or superiority over ordinary AI.

[Verification](docs/stuff-verification.md)
