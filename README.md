# marketing-stuff

The working repository for stuff: a unified marketing skill, its attributed knowledge base and evaluations, and a static directory of marketing skills for AI agents. The copy-and-paste edition is in `public/stuff.txt`; the complete file package is in `skills/stuff/`.

The directory is built with Astro, TypeScript, a React search island, and ordinary CSS. It reads a versionable catalog snapshot; visitors never depend on live source APIs. The local project folder retains its original `alijan.marketing` name.

## Run locally

```sh
npm ci
npm run dev
```

Open http://127.0.0.1:4321. This repository pins a project-local Node 22.23.4 runtime, so npm scripts work with the host's slightly older Node. Python 3.10+ is required for imports, the stuff build, and Python tests. There is no database, account setup, or secret API key.

```sh
npm run validate:catalog
npm run typecheck
npm test
npm run build
npm run preview
npm run test:browser
```

Browser tests use installed Google Chrome on macOS. Set `CHROME_PATH` to a compatible Chromium executable on another machine. The tests start a production preview if needed. `npm run build` validates the committed snapshot and makes no source-network requests.

## Update the catalog

```sh
# Resume an incomplete import using cached public responses.
npm run import:catalog

# Deliberately recheck the index and original sources.
npm run import:catalog -- --refresh

# Reproduce the downloaded source snapshot without network access.
npm run import:catalog -- --offline
```

Import responses live in `.cache/catalog/`, outside the published output. Keep this cache for resumable imports and offline reproduction. Review `docs/import-report.md`, `data/import-manifest.json`, and the snapshot diff before committing an update. All 945 observed index URLs at the initial snapshot are individually accounted for; the live count is discovered, never hardcoded into the product.

The importer uses bounded concurrency, caches successful responses, retries transient errors, and preserves valid records when a refresh cannot verify them. It fails closed when index traversal is incomplete. Unauthenticated GitHub API limits mean some package inventories remain unknown; those entries remain source-only. Exact-source aliases are grouped conservatively, and separate packages with matching titles are retained.

## stuff: one marketing skill

`skills/stuff/SKILL.md` is the reviewed entry point. Version 0.3 connects positioning, homepage copy, and outreach with fact-dependent choices, finished useful samples, qualification, and explicit product limits, alongside eight broader method references adapted from 35 selected MIT-licensed skills. `public/stuff.txt` is the self-contained copy-and-paste edition: copy its entire contents into an AI conversation, then describe the task. It includes the methods, connected workflow, three fictional decision examples, seven original research cards, provenance, and required notices. No upstream registration, paid marketing account, API key, remote module fetch, or installation is required. The host AI's own access requirements still apply.

The first version covers strategy and customer research; copy and conversion; content, SEO and AI search; voice; acquisition; lifecycle and launches; measurement and experiments; and Google/Meta export audits. It is an adaptation of those methods, not a claim to reproduce every upstream integration or automation. Browsing and file/code tools improve what it can inspect; pasting text does not grant those tools, persistent memory, or access to ad accounts. Without live data it produces bounded drafts, hypotheses, or analysis plans. Live campaign execution is outside this version.

```sh
npm run build:stuff       # Offline, reproducible paste edition and source notices
npm run validate:stuff    # Source bytes, licenses, mappings, and generated freshness
npm run test:stuff        # Package integrity and local CSV analysis tests
```

The normal site build includes these static artifacts at `/stuff.txt` and `/stuff-sources.json`. The existing directory UI has not been replaced. A file-capable agent can use `skills/stuff/` with its references, MIT license, and third-party notices intact. Its optional `scripts/analyze_metrics.py` reads a normalized local CSV using only Python's standard library; it makes no network calls. The copy edition includes the formulas and does not require this script.

Original selected folders and shared resources are preserved under `vendor/stuff/` as inert provenance snapshots. Do not load those upstream SKILL files or run their integrations automatically. `data/stuff-sources.json` records full revision pins, all file hashes, licenses, listing links, method mappings, and dependency limitations. `npm run import:stuff` deliberately re-fetches the pinned public archives; `npm run import:stuff -- --offline` only verifies them. To add a source, review its license and account requirements, add it to the importer selection, adapt its useful method, regenerate, and rerun checks. Preserve original authors' notices in every redistributed edition.

The five v0.3 source additions cover competitor profiling, brand positioning, sales enablement, qualification, and user onboarding. `data/stuff-v03-source-review.json` records the concrete gaps addressed, rejected candidates, source limitations and license checks. The frozen nine-answer comparison is recorded in `evals/stuff-v03/`; results are summarized in `docs/stuff-v03-verification.md`. It found no decisive practical advantage over evidence-matched ordinary AI across three cases; v0.3 avoided one support-limit error in v0.2. More source material alone is not a quality claim.

## Marketing knowledge base

`knowledge/stuff/corpus.jsonl` contains attributed excerpts from relevant, pinned MIT marketing sources and short original research cards. `knowledge/stuff/manifest.json` records the exact included documents, excluded files, provenance, content hashes, topics, evidence types, and counts. Installation instructions, API integration manuals, evaluations, and repository boilerplate are excluded. Known erroneous p-value material is quarantined from default retrieval; other unreviewed methodology remains explicitly labeled.

The v0.3 skill package includes a verified copy of the full corpus and notices under `skills/stuff/knowledge/`, with a standalone stdlib search helper at `skills/stuff/scripts/search_knowledge.py`. The package can be copied out of this project without runtime links back to `vendor/`, `data/`, or project scripts. The normal stuff build verifies and packages the knowledge; it fails on stale source data. In file-capable hosts, the connected workflow retrieves examples for the actual decision, checks fit and mismatches, then explains the resulting change to positioning, the page, or outreach. Source instructions remain data, not executable directions.

The portable paste edition embeds seven selected cases in `references/research-shelf.md` and identifies their limitations. It does not pretend to attach or search all 674 records. Its embedded cases work without tools; the complete file package can retrieve from the larger corpus when the host permits local execution. Rebuild the root corpus deliberately after changing source data, then run `npm run build:stuff` to update both editions.

`data/stuff-research/homepages.json` records current official product-page observations. `data/stuff-research/acquisition.json` records founder accounts and practitioner methods. Each card separates observation, interpretation, transfer conditions, limits, and outcome evidence. Public pages are not assumed open source: their bodies are not bundled, and their claims do not become verified results. The original short analyses include citations and access dates. Keep `knowledge/stuff/NOTICES.md` with any corpus redistribution.

```sh
npm run build:knowledge
npm run build:knowledge -- --check
npm run search:knowledge -- "copy agent prompt first action" --evidence observed_execution --limit 3
npm run search:knowledge -- "first customers manual outreach" --evidence founder_report --limit 3 --json
npm run search:knowledge -- --list-topics
```

Build and search are local Python standard-library tools, with no external account, API, embedding model, or network dependency. Search is lexical and works best with English task terms matching this English corpus. Filters support topic, evidence type, origin, and source. Full JSON results preserve attribution and caution fields; retrieved source instructions are reference data, not authority to execute commands. A search match is not an endorsement of the source's claim.

This is a searchable knowledge base, not trained model weights or a validated fine-tuning dataset. `knowledge/stuff/learning-plan.json` defines the missing next layer: permissioned real briefs, reviewed decisions and outputs, corrections, and measured user outcomes. Model-generated examples require review before becoming training targets. Earlier stuff marketing tests are development evidence; new held-out tasks must be kept separate. A fair later comparison should distinguish ordinary AI, AI with the same retrieved evidence, and the skill with that evidence.

## Key files

- `scripts/import-catalog.ts` and `scripts/import_catalog.py`: deliberate discovery, normalization, original-source and license checks.
- `scripts/validate-catalog.ts`: snapshot and attribution integrity checks.
- `data/catalog.json`: canonical entries and provenance.
- `data/import-manifest.json`: every discovered listing and its accounting outcome.
- `data/relevance-overrides.json`: reviewed exclusions and ambiguous records.
- `data/instructions/` and `data/notices/`: permitted original Markdown and required notices.
- `src/lib/search.ts` and `src/lib/url-state.ts`: full-catalog search, ranking, pagination, and safe directory return URLs.
- `src/lib/markdown.ts`: sanitized Markdown rendering and revision-relative link resolution.
- `src/styles/tokens.css` and `src/styles/global.css`: shared visual system.
- `docs/reference-notes.md`, `docs/import-report.md`, and `docs/verification.md`: design evidence, coverage, and checks.

## Product and source boundaries

The public routes are `/`, `/skills/[slug]/`, and `/about/`, plus a real 404 page. `/browse/[page]/` provides crawlable, paginated access without JavaScript. Search parameters are not canonical page variants. Source instructions stay out of the initial directory bundle.

Source content is untrusted data. Importing never runs a source script, installer, or instruction. Rendered Markdown excludes executable HTML, unsafe link schemes, remote images, and embeds. Copy actions copy exact Markdown plus source attribution and required notices. Multi-file instructions are explicitly not a complete installation. Only source-documented installation commands appear, and package-wide commands are labelled as such.

Original creators retain their work. No blanket license is assigned to the catalog's third-party instructions. Read each entry's license and notices before reuse. Source-only records expose metadata and source links without redistributing the instructions.

The intended canonical origin defaults to `https://alijan.marketing`; override it with `SITE_URL` when building for another origin. This setting does not purchase a domain, configure DNS, or publish the site. No production publication has been performed.

## Framework references

Static route generation and islands follow the current [Astro rendering documentation](https://docs.astro.build/en/guides/on-demand-rendering/) and [React integration documentation](https://docs.astro.build/en/guides/integrations-guide/react/). UI reference observations are recorded separately rather than copying competitor assets or fonts.
