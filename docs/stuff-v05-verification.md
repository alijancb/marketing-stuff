# Stuff v0.5 verification

Date: 2026-12-06. This release adds persistent client memory and a Treg response adapter to the existing marketing workflow. “Self-learning” means updated client facts, corrections and scoped lessons. No model weights were trained and no marketing uplift was measured.

## Implemented behavior

- Each selected client has a local SQLite database with append-only events, explicit evidence IDs, source timestamps, facts, user corrections, experiment results and lessons.
- Repeated identical writes are idempotent. Unchanged source refreshes record freshness without creating a new conclusion. Older refreshes are rejected. Blocked refreshes retain the last successful snapshot with an access warning.
- Context is read-only and flags changed, expired, conflicting, withdrawn or superseded evidence. Retractions preserve history and can restore an earlier revision for review.
- Business outcomes need a measurement or user report that covers the result period. Public engagement cannot supply a customer outcome. Supported lessons need same-segment business results with a nonzero denominator; this is structural support, not causal verification.
- Treg collection uses the host's own connection and selected team. The offline adapter normalizes supported routed website, X and LinkedIn JSON responses; it makes no calls and stores no credentials. Pending, blocked, empty, partial and failed responses cannot become successful replacement snapshots.
- The local memory root is ignored by Git. Client records do not enter the shared source corpus or correction dataset automatically.

## Code and package checks

`npm test` passes 120 tests: 12 TypeScript, 12 importer and 96 Python tests. The new coverage includes 22 memory tests and 17 Treg adapter tests. Tests exercise portable scripts outside the repository, read-only context, unsafe paths, foreign/client database identity, atomic failed writes, result deduplication, corrections, retractions, stale evidence and provider response failures.

An independent code review found that a newer public page could incorrectly satisfy the date check for an older measurement. The fix requires the qualifying measurement/user-report observation itself to cover the period. A regression covers both qualifying evidence types mixed with fresh public pages/posts and verifies failed-write atomicity.

Typecheck reports zero errors, warnings or hints; the static build produces 925 pages. Offline package validation checks notices, source hashes and both editions. Skill Creator validation passes using an isolated PyYAML environment; no project runtime dependency was added. The nine source-adapted marketing methods, 37 pinned MIT skills and 720 corpus records are unchanged. New memory and integration references are original project code and instructions.

## Live Treg smoke check

One `treg.web.extract` request read the public `https://treg.to` page through the existing configured CLI. The route used `crawl4ai.web.scrape`, returned HTTP 200, and charged **250 micro-USD ($0.00025)**. The call used a $0.01 route limit with fallback disabled. Its actual response was normalized by the adapter and successfully stored in a temporary client database.

The [receipt](../evals/stuff-v05/live-treg-receipt.json) retains call/provider metadata and a content hash, not the page body or credentials. X and LinkedIn response handling is covered with synthetic fixtures; no live X/LinkedIn profile or private analytics access was tested. Catalog availability alone does not guarantee access to every profile.

## Separate-session behavior

The [forward-test artifacts](../evals/stuff-v05/) preserve original fictional inputs, first answers, execution logs and a reviewer checklist. Agents use temporary memory, not a repository database. They are instructed not to browse, contact anyone, read other sessions' inputs, or inspect the hidden checklist. A separate client is initialized to test isolation. The returning session receives only its new inputs and its selected client's persisted memory.

The independent model reviewer marked **10 checks met, none partial or missed**, after inspecting actual SQLite state as well as first answers. The returning session recovered prior experiments, updated the published price from $29 to $49 while keeping the historical $29 offer, remembered the voice correction, preserved the inaccessible LinkedIn snapshot, and treated viral engagement as public evidence rather than purchases. FieldLedger ended with 29 events, nine active facts, three hypotheses and four retained result records. The separate GuildRoster database hash was unchanged; no canary, price or voice leaked into FieldLedger. Reviewer reads also left both databases unchanged.

The agent skipped the stale archived price by timestamp; helper rejection of stale refreshes is covered by unit tests. Retraction/rollback was covered by unit tests, not exercised by these three forward sessions. All previous evaluation pins remain intact, and these new fixtures and first outputs are now protected from later edits by the learning validator.

See the [assessment](../evals/stuff-v05/assessment.json) for the observed checks and limitations. This is a functional development test of persistence and evidence use, not a comparison with ordinary chat or a real-customer study. Model review is not human approval, and the source-classification and marketing interpretation still require judgment.
