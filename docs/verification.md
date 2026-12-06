# First-version verification

Verified locally on 5 December 2026 (Asia/Almaty). No production publication or domain changes were performed.

## Catalog and import

- Full public index traversal: 945 unique listing URLs, matching both the declared JSON-LD count and rendered index links. No additional pagination was advertised.
- 897 canonical skills: 466 with permitted original Markdown and notices, 431 source-only. All ten display categories contain actual entries.
- 48 evidence-backed exclusions, 0 duplicate aliases, 0 unresolved listings. Every discovered URL has one terminal accounting record.
- 219 entries have exact, source-documented repository installation commands. Package-wide commands are identified as such.
- 36 original files were unavailable; 308 package inventories remain unknown. These are visible source-only states, not silently removed records. 35 ambiguous marketing-adjacent entries remain available and flagged in the manifest for review.
- Complete trees were verified for 47 of 224 repositories within the unauthenticated GitHub API budget. Source files and reuse terms were checked separately; unknown metrics and update dates remain null.
- All 513 data files were byte-identical after offline replay of the fixed response cache. Catalog SHA-256: `f4f078b4914ef1fa8ee2db1cca7358da96d04008fb7fbf68ed54513fa19a3794`.
- The validator checks listing accounting, IDs, slugs, aliases, categories, source URLs, package paths, content hashes, license notices, installation evidence, and search-index coverage.
- Twelve importer regression tests pass, including transient failures, permanent 404s, fixed-snapshot replay, path safety, license conflicts, ancestor NOTICE handling, and preserving previous valid records.

## Application checks

- `npm run build`: passed, generating 925 static HTML pages. A full internal-link scan found zero broken local links. The built manifest matches the frozen source snapshot.
- `npm run typecheck`: zero errors, warnings, or hints.
- `npm test`: 12 TypeScript tests plus 12 importer tests passed.
- `npm run test:browser`: 17 production-browser tests passed.
- `npm audit --omit=dev`: zero known production dependency vulnerabilities at verification time.

Browser tests cover search beyond the first 36 records, relevance and explicit A–Z sorting, combined query/category filters, result counts, pagination, reload/Back/Forward restoration, validated detail return links, no-results recovery, source-only/single-file/multi-file actions, exact clipboard command text, exact raw Markdown plus notices, clipboard rejection, keyboard and visible focus, canonical paths, About, reports, real HTTP 404, and meaningful HTML with JavaScript disabled.

Markdown safety tests confirm executable HTML, unsafe schemes, handlers, remote images, and embeds cannot render. Relative source links retain the correct revision and directory. Importing never executes a skill, its scripts, or installation commands.

## Rendered design

Live references were inspected at desktop and mobile sizes; see `reference-notes.md`. Following the user's later clarification, the final UI uses a centered 736px directory column, a 608px reading column, modest 24px headings, unboxed text rows, and pale selected navigation and filters. The original wide card-grid direction was replaced. English product copy is preserved.

Screenshots at 390, 768, 1440, and 1728px confirm readable typography, wrapping titles and controls, and zero page-level horizontal overflow. Detail views with long source text, commands, and supporting-file links were checked. System fonts load correctly. The before/after directory screenshots document the reference refinement.

A 390px touch viewport was also checked with cache disabled, 2-second network latency and 50,000 bytes/second throughput. Search plus the Email & Lifecycle filter returned 70 real results; there were no JavaScript errors, horizontal overflow, or primary controls smaller than 44px. Evidence is in `screenshots/mobile-network-observations.json`.

Better Design comprehension checks pass for the directory, skill setup, source-only flow, About, empty results, and 404. Rendered spacing inspection completed at 390/1440/1728 for the directory and setup panel with zero critical or serious findings. Minor scale/density suggestions remain judgment calls within the reference-led design.

The mechanical code reviewer also suggested replacing native controls with shadcn components, changing Tailwind-generated classes, and replacing the literal values inside token definitions. These are inapplicable: this project intentionally uses the brief's ordinary CSS and native accessible controls, has no installed shadcn/Tailwind system, and defines its palette in the token file. Applicable issues were fixed: rem-based sizing, mobile control targets, intentional right alignment, unclipped text previews, clear multi-file copy, and the wordmark's accessible name. This is a reviewed build, not a claim of exhaustive accessibility certification.

## Reproduction

```sh
npm ci
npm run validate:catalog
npm run typecheck
npm test
npm run build
npm run test:browser
npm run preview
```

Browser tests use local Chrome; override `CHROME_PATH` on another platform. `scripts/capture-ui.mjs` regenerates screenshots against the local production preview. Offline source reproduction additionally requires the ignored `.cache/catalog` response cache; clean-clone builds need only the included data snapshot.
