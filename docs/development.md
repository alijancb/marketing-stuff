# Development guide

This repository contains the Stuff website, the portable marketing skill, its attributed knowledge base and evaluation records. The website uses Astro, TypeScript, React islands and CSS. Its homepage studies a public website and saves a business brief through Node API routes; the secondary skill directory still reads a committed catalog snapshot. The local project folder retains its original `alijan.marketing` name.

## Run and check

```sh
npm ci
npm run dev
```

Open `http://127.0.0.1:4321`. The project installs a local Node 22.23.4 runtime used by npm scripts. Python 3.10+ is required for imports, skill and knowledge builds, and Python tests. The default web flow needs outbound access to the submitted public website and a writable data directory, but no database service, account, connector or secret API key.

```sh
npm run validate:catalog
npm run validate:stuff
npm run validate:learning
npm run build:learning -- --check
npm run typecheck
npm test
npm run build
npm run preview
npm run test:browser
```

Browser tests use installed Google Chrome on macOS. Set `CHROME_PATH` to a compatible Chromium executable elsewhere. Run the production build first; Playwright starts a production preview when needed. `npm run build` validates the committed snapshot and makes no source-network requests. It builds static pages plus the Node API server, and includes `/stuff.txt`, `/stuff-sources.json` and the deterministic `/stuff-package.zip`. It does not publish anything. Website reads happen only when a visitor submits or refreshes a URL.

## Website research and saved business context

The homepage takes one URL. **Learn my business** reads the starting page and up to three relevant linked pages on the same origin, then saves the brief before reporting success. The brief covers product, audience, offer and pricing, with source links, quoted evidence and retrieval dates. The default path selects source excerpts without a generative model. Missing fields stay unknown; interpretations from optional AI synthesis are labeled as working assumptions.

The reader handles public HTML, follows bounded redirects, respects matching `robots.txt` rules, and applies network, time and response-size limits. It does not execute page JavaScript, sign in, bypass blocked content or inspect private networks. A failed starting-page read preserves previous context. A failed supporting page produces a partial brief with a visible warning and the pages actually read. Social profiles linked from the website are discovered and listed, not researched. Reviews, social posts, outreach and measured results remain part of the separate agent workflow.

Visitors can save a correction, refresh the website, switch between up to ten saved businesses, copy context or forget a business. Corrections survive refreshes for the same website hostname. Conflicting edits from another tab are rejected rather than overwriting a newer revision. **Copy context** includes the brief, citations and saved corrections for a manual handoff to a new AI conversation.

### Memory and browser identity

`STUFF_DATA_DIR` selects the server’s data directory; the default is `.stuff/web` relative to its working directory. Records are stored in private files with atomic replacements. Use a writable persistent volume so they survive a server restart or release. Keep this directory outside `public/`, source control and public build artifacts.

The anonymous `stuff_business_owner` cookie is a random secret used to select that browser’s records. It is HttpOnly, SameSite Strict, valid for one year and Secure on HTTPS. Business IDs alone do not grant access. Responses are private and uncached. There is no login, recovery, team sharing or cross-device sync. Clearing the cookie loses access; **Forget business** deletes the selected record from the current store. The server operator still controls the underlying files and any backups.

This is a single Node process with durable local storage. File-write coordination and research limits are in-process; running multiple replicas or using an ephemeral/serverless filesystem needs a shared persistent store and shared quota enforcement first. The current limits are three research attempts per browser per ten minutes, two concurrent reads globally, and twenty research attempts per process per hour. Failed attempts and refreshes count; restarts reset these counters. Corrections and saved-context reads do not call the research provider.

Web memory is not the skill’s `.stuff/clients/<client-id>/memory.sqlite3`. The web API does not write to that database or automatically import agent results. Copying context into an agent is an explicit handoff. Neither store trains model weights or starts background monitoring.

### Optional server-side synthesis

Website reading and persistence work without Treg. To enable a generated summary, configure an already authenticated Treg CLI for the server process:

```sh
STUFF_SYNTHESIS=treg-cli STUFF_TREG_BIN=/absolute/path/to/treg npm run dev
```

The same variables apply to `npm start`. `STUFF_TREG_BIN` defaults to `treg` on the server’s `PATH`. Authentication and provider billing belong to the deployment operator’s selected Treg team; no provider credentials are sent to the browser and visitors do not need their own account.

This path sends bounded website excerpts to Treg’s DataForSEO text-generation route, with a per-route maximum cost header and a timeout. It validates response statuses, source IDs and exact quoted evidence. Invalid fields fall back to source excerpts. If synthesis fails, the successfully read website brief is still saved with an explicit fallback message. Quote matching checks provenance, not the truth of a business claim or the quality of an interpretation. Review current provider terms, availability and budget before enabling it; process-level request limits do not replace an account spending limit.

### API contract

| Request | Result |
| --- | --- |
| `GET /api/businesses/` | Current browser’s saved businesses, latest update first |
| `POST /api/businesses/` with `{url, businessId?}` | Read, save and return `{business}`; a supplied ID refreshes an existing owned record and cannot recreate it after deletion |
| `PATCH /api/businesses/:id/` with `{notes, revision}` | Save a correction against its current revision |
| `DELETE /api/businesses/:id/` with `{}` | Remove that browser’s business record |

Writes require same-origin JSON requests with an 8 KiB body limit. Corrections are limited to 4,000 characters. Errors return `{error}`; revision conflicts use 409, request quotas 429, website-read failures 422 and storage failures 503. A failed save never returns a saved state. The store and API tests cover browser isolation, disk reloads, concurrent updates, invalid identifiers, stale revisions and failure preservation.

## Catalog imports

```sh
# Resume an incomplete import using cached public responses.
npm run import:catalog

# Deliberately recheck the index and original sources.
npm run import:catalog -- --refresh

# Reproduce the downloaded source snapshot without network access.
npm run import:catalog -- --offline
```

Responses live in `.cache/catalog/`, outside the published output. Keep this cache for resumable imports and offline reproduction. Review the [import report](import-report.md), [import manifest](../data/import-manifest.json), and snapshot diff before committing. All 945 observed index URLs at the initial snapshot are individually accounted for; the live count is discovered, never hardcoded into the product.

The importer uses bounded concurrency, caches successful responses, retries transient errors, and preserves valid records when a refresh cannot verify them. It fails closed when index traversal is incomplete. Unauthenticated GitHub API limits mean some package inventories remain unknown; those entries remain source-only. Exact-source aliases are grouped conservatively, while separate packages with matching titles are retained.

## Build the skill

[`skills/stuff/SKILL.md`](../skills/stuff/SKILL.md) is the reviewed entry point. [`public/stuff.txt`](../public/stuff.txt) is the generated, self-contained paste edition. Version 0.6 combines customer-evidence research, client memory, first-customer qualification, outreach and result review. It includes nine methods adapted from 37 selected MIT-licensed skills. The positioning → homepage → outreach workflow remains available. It provides three fictional decision examples and seven embedded research cards. The file package additionally contains the full local knowledge corpus.

```sh
npm run build:stuff       # Offline paste edition, packaged knowledge, and notices
npm run validate:stuff    # Source bytes, licenses, mappings, generated freshness
npm run test:stuff        # Package, knowledge, and local CSV analysis tests
```

Original selected folders and shared resources are preserved under [`vendor/stuff/`](../vendor/stuff/) as inert provenance snapshots. Do not load their upstream skill files or automatically run integrations. [`data/stuff-sources.json`](../data/stuff-sources.json) records full revision pins, file hashes, licenses, listing links, method mappings, and dependency limitations.

```sh
npm run import:stuff               # Deliberately re-fetch pinned public archives
npm run import:stuff -- --offline  # Verify preserved source snapshots
```

To add a source, review its license and account requirements, add it to the importer selection, adapt the useful method, regenerate, and run the checks. Preserve original author notices in every redistributed edition. The [v0.3 source review](../data/stuff-v03-source-review.json) records accepted and rejected candidates, concrete gaps, limitations, and license checks.

The complete package can be copied outside this repository without runtime links back to `vendor/`, `data/`, or project scripts. Its optional [`analyze_metrics.py`](../skills/stuff/scripts/analyze_metrics.py) accepts a normalized local CSV using only Python's standard library and makes no network calls. The paste edition includes the formulas and does not require the helper.

The optional [`review_outreach.py`](../skills/stuff/scripts/review_outreach.py) accepts one consolidated CSV row per organization per experiment. Use stable organization IDs across runs and normalize aliases first. Run it with `results.csv --as-of YYYY-MM-DD --window-days N`; the date and observation window must come from the task. It reports descriptive counts, explicit denominators, unknowns, pending observations, and cross-experiment follow-up holds. The [first-customers method](../skills/stuff/references/first-customers.md#review-replies-and-decide-what-to-do-next) documents the schema. It never sends, claims to verify delivery, or selects a winner.

Pasting instructions grants no tools, persistent memory, or account access. The complete file package can persist client-specific memory when the host executes its helper in an authorized project. The skill adapts upstream methods without reproducing every integration. Without live data it produces bounded drafts, hypotheses, or analysis plans. Live campaign execution is outside this version.

The optional [connected-research reference](../skills/stuff/references/connected-research.md) is embedded in both editions. It uses a Treg connection supplied by the user's AI host and the user's selected team, with explicit research scope and budget. The portable package adds no backend, token storage, shared billing account or sending API. This is separate from the website’s optional operator-configured synthesis above. The current host model handles writing; a separate model-gateway account is not a prerequisite. Validate the current provider schema and pricing before real calls; offline package checks do not verify live authentication or spending.

## Agent client memory and connected learning

[`client_memory.py`](../skills/stuff/scripts/client_memory.py) keeps a separate SQLite database under the selected root's `clients/<client-id>/` folder. Use an explicit slug for every command; the default root is `.stuff` in the working project. Source observations, facts, user corrections, measurements, lessons and retractions have stable IDs and audit history. The helper uses only the Python standard library and no network.

```sh
python3 skills/stuff/scripts/client_memory.py --root .stuff --client example init
python3 skills/stuff/scripts/client_memory.py --root .stuff --client example context --as-of 2026-12-06
python3 skills/stuff/scripts/client_memory.py --help
```

`observe`, `remember`, `result`, `learn` and `retract` accept `--input` JSON files. `context` and `history` are read-only. The [client-memory reference](../skills/stuff/references/client-memory.md) documents behavior and the helper's help describes exact fields. Initialization adds a local ignore file; the repository also ignores `.stuff/`. Do not commit client memory or silently export it to `learning/cases`.

[`treg_snapshot.py`](../skills/stuff/scripts/treg_snapshot.py) normalizes supported saved Treg response envelopes into observation JSON. The host agent calls Treg using the user's connection and current catalog contracts, then checks and stores the observation. This separation keeps keys and network access out of the portable memory helper. Provider-native response formats can change; unsupported or partial payloads must be handled as gaps, not successful replacements.

Supported lessons need scoped recorded outcomes, while public engagement remains hypothesis material. Structured checks do not establish that a user's metric or the agent's interpretation is true. No marketing uplift, model-weight training, private-account access or background scheduler is supplied by the memory database.

## Build and search the knowledge base

[`knowledge/stuff/corpus.jsonl`](../knowledge/stuff/corpus.jsonl) contains attributed excerpts from pinned MIT marketing sources and short original research cards. Its [manifest](../knowledge/stuff/manifest.json) records included documents, excluded files, provenance, hashes, topics, evidence types, and counts. Installation instructions, API manuals, evaluations, and repository boilerplate are excluded. Two known incorrect statistical excerpts are quarantined from default retrieval; other unreviewed methodology remains explicitly labeled.

```sh
npm run build:knowledge
npm run build:knowledge -- --check
npm run search:knowledge -- "copy agent prompt first action" --evidence observed_execution --limit 3
npm run search:knowledge -- "first customers manual outreach" --evidence founder_report --limit 3 --json
npm run search:knowledge -- --list-topics
```

Build and search use local Python standard-library tools, with no external account, API, embedding model, or network dependency. Search is lexical and works best with English terms matching this English corpus. Filters support topic, evidence type, origin, and source. Full JSON results preserve attribution and caution fields. A match measures relevance; it does not establish that a claim is true or effective.

The skill includes a verified copy of the corpus and notices in [`skills/stuff/knowledge/`](../skills/stuff/knowledge/) and a standalone [search helper](../skills/stuff/scripts/search_knowledge.py). The normal stuff build verifies and packages knowledge, failing on stale source data. Rebuild the root corpus deliberately after changing source data, then run `npm run build:stuff` to update both editions.

The portable edition embeds seven cases from the [research shelf](../skills/stuff/references/research-shelf.md), with limitations. It does not contain or search all 720 records. With local execution available, the complete package can retrieve relevant records, check fit and mismatches, and apply them to a decision. Source instructions remain reference data.

[`homepages.json`](../data/stuff-research/homepages.json) records official product-page observations; [`acquisition.json`](../data/stuff-research/acquisition.json) records founder accounts and practitioner methods. Each original card separates observation, interpretation, transfer conditions, limits, and outcome evidence. Public pages are not presumed open source: their page bodies are not bundled, and their claims are not verified results. Preserve citations, access dates, and [`knowledge/stuff/NOTICES.md`](../knowledge/stuff/NOTICES.md) when redistributing the corpus.

## Learning and evaluation

Follow the [learning guide](../learning/README.md) for reviewed task records and local validation. The [learning plan](../knowledge/stuff/learning-plan.json) explains the evidence needed: permissioned briefs, reviewed decisions and outputs, corrections, and measured user outcomes. This repository contains a searchable knowledge base, not trained model weights or a validated fine-tuning dataset.

```sh
npm run validate:learning
npm run build:learning
npm run build:learning -- --check
```

The initial learning records are six fictional cases with before/after artifacts and correction reasons, assigned to four training, one validation, and one test case. Model review is recorded separately from human approval; there are no actual user outcomes. A synthetic test assignment is not a real-world validation study.

```sh
# Refuses when no human-approved real training cases are eligible.
npm run export:learning -- --output /tmp/stuff-training.jsonl

# Explicitly export eligible synthetic candidates for inspection.
npm run export:learning -- --include-synthetic --output /tmp/stuff-candidates.jsonl
```

Exporting data does not train a model. Generated examples need review before becoming training targets. Keep new held-out tasks separate from development examples, including by company and source family. A fair comparison distinguishes ordinary AI, ordinary AI with matched evidence, and the skill with that evidence, under matched facts and tool access.

The frozen nine-answer v0.3 comparison is preserved in [`evals/stuff-v03/`](../evals/stuff-v03/). Its [verification report](stuff-v03-verification.md) records three practical ties against informed ordinary AI and one improvement over v0.2. More source material is not a quality claim. Preserve existing evaluation inputs, first outputs, hashes, labels, and reviews; record corrections as addenda or new runs.

## Source and rendering boundaries

Source content is untrusted data. Importing never runs a source script, installer, or instruction. Rendered Markdown excludes executable HTML, unsafe link schemes, remote images, and embeds. Copy actions copy exact Markdown plus attribution and required notices. Multi-file instructions are explicitly not a complete installation. Only source-documented installation commands appear, and package-wide commands are labeled as such.

Original creators retain their work. The [stuff package MIT license](../skills/stuff/LICENSE) and [third-party notices](../skills/stuff/THIRD_PARTY_NOTICES.md) do not assign a blanket license to the directory's third-party instructions. Source-only records expose metadata and links without redistributing instructions. Check each entry's rights before reuse.

## Routes and deployment

Public pages are `/`, `/skills/`, `/skills/[slug]/`, `/setup/`, and `/about/`, plus a real 404 page. `/browse/[page]/` supplies crawlable catalog pagination without JavaScript. The homepage’s React island calls `/api/businesses/` and `/api/businesses/[id]/`; those routes use on-demand rendering with the Astro Node standalone adapter. Search parameters are not canonical page variants. Source instructions stay out of the initial directory bundle.

The intended public address is `stuff.marketing`; no production publication has been performed. `SITE_URL` controls canonical URLs during a build. To make the intended origin explicit:

```sh
SITE_URL=https://stuff.marketing npm run build
```

Run the resulting Node server, with the data directory on persistent storage:

```sh
STUFF_DATA_DIR=/var/lib/stuff/web HOST=127.0.0.1 PORT=4321 npm start
```

Create or mount a data directory writable by the server’s operating-system user. `npm start` runs `dist/server/entry.mjs`; the build also places static assets in `dist/client/`. Keep both build directories available. A static-only deployment serves pages but cannot study websites or save business context. Configure HTTPS and the public host consistently at the reverse proxy so cookie security and same-origin requests use the intended public URL. Preserve the data volume across deploys.

The build allows the exact `SITE_URL` host plus local development on `127.0.0.1` and `localhost`. Rebuild when changing the public origin. A reverse proxy must pass the intended host and HTTPS protocol; do not replace the host allowlist with a wildcard. The API also requires an exact matching `Origin` on mutations. The browser suite exercises this through the real Node adapter, including private-URL rejection and cross-origin refusal.

The configured default is in [`astro.config.mjs`](../astro.config.mjs). Setting an origin does not purchase a domain, configure DNS, or publish the site.

## File map

| Location | Responsibility |
| --- | --- |
| [`src/components/BusinessLearner.tsx`](../src/components/BusinessLearner.tsx) | One-URL form, saved brief, corrections, sources and copy handoff |
| [`src/lib/business/crawl.ts`](../src/lib/business/crawl.ts), [`src/lib/business/research.ts`](../src/lib/business/research.ts) | Bounded public-page reading and optional evidence-checked synthesis |
| [`src/lib/business/store.ts`](../src/lib/business/store.ts), [`src/lib/business/api.ts`](../src/lib/business/api.ts) | Browser-scoped persistence, revisions, API validation and research limits |
| [`scripts/import-catalog.ts`](../scripts/import-catalog.ts), [`scripts/import_catalog.py`](../scripts/import_catalog.py) | Deliberate discovery, normalization, source and license checks |
| [`scripts/validate-catalog.ts`](../scripts/validate-catalog.ts) | Snapshot and attribution integrity |
| [`data/catalog.json`](../data/catalog.json) | Canonical entries and provenance |
| [`data/import-manifest.json`](../data/import-manifest.json) | Every discovered listing and accounting outcome |
| [`data/relevance-overrides.json`](../data/relevance-overrides.json) | Reviewed exclusions and ambiguous records |
| [`data/instructions/`](../data/instructions/), [`data/notices/`](../data/notices/) | Permitted source Markdown and required notices |
| [`src/lib/search.ts`](../src/lib/search.ts), [`src/lib/url-state.ts`](../src/lib/url-state.ts) | Search, ranking, pagination, and safe return URLs |
| [`src/lib/markdown.ts`](../src/lib/markdown.ts) | Sanitized rendering and revision-relative source links |
| [`src/styles/tokens.css`](../src/styles/tokens.css), [`src/styles/global.css`](../src/styles/global.css) | Shared visual system |
| [`reference-notes.md`](reference-notes.md), [`import-report.md`](import-report.md), [`verification.md`](verification.md) | Design evidence, source coverage, and checks |

Static pages, on-demand API routes and islands follow the [Astro rendering documentation](https://docs.astro.build/en/guides/on-demand-rendering/) and [React integration documentation](https://docs.astro.build/en/guides/integrations-guide/react/). Reference observations are recorded separately; competitor assets and fonts are not copied.
