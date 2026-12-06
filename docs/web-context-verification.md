# Website context verification — 2026-12-06

This verifies the URL-to-business-context website flow locally. It does not claim a public deployment, model training, or improved marketing outcomes.

## Automated checks

- `npm run typecheck` and `npx tsc --noEmit`: passed.
- `npm test`: 46 TypeScript tests, 12 importer tests, and 106 Python skill/package tests passed.
- `npm run test:browser`: 37 tests passed against the built Node server. Business UI scenarios use stateful mocks; three API tests exercise the real adapter, cookie flags, public-origin validation and rejection of private website URLs.
- `npm run validate:stuff`, `npm run validate:learning`, and `npm run build:learning -- --check`: passed.
- `npm run build`: passed. Static catalog and skill pages are included alongside the Node business API.
- Research regressions cover multiline plan names/prices, free-plan limits, source IDs, exact citations, unsupported billing claims and malformed model output.
- Storage regressions cover owner isolation, concurrent corrections, stale revisions, Unicode notes, failed writes, and deletion during refresh.

## Live end-to-end check

Used the production Node entrypoint with server-side Treg synthesis enabled and [Tally](https://tally.so/) as the public test business.

1. Submitted its website from the browser and read the homepage, pricing, about and features pages through the real crawler.
2. Generated a sourced brief, saved a correction, reloaded the browser and restored the same record.
3. Opened a separate browser context and confirmed it had no access to the first browser's businesses.
4. Restarted the server and restored the saved record and correction from disk.
5. Refreshed the real website and retained the same business ID and correction with an increased revision.
6. Checked the resulting layout at 390, 768 and 1440 pixels, with no horizontal overflow. The final desktop brief had zero axe WCAG A/AA violations in the automated scan; keyboard and mobile interactions also passed the browser suite.

Three generation calls cost $0.004773 in total. One model response combined noncontiguous quotes and used incorrect source IDs; validation rejected it and saved honest source excerpts. The final control call produced a valid generated summary/audience, while invalid individual fields retained the grounded extractive fallback. Source validation is not proof that a business's claims are true.

Test cookies, saved records, source captures and screenshots remain in gitignored local directories. No client context or credentials are committed.

## Scope and limits

The web flow reads up to four public pages, without executing site JavaScript or bypassing access restrictions. Linked social profiles are discovered, not researched. Context belongs to the same anonymous browser cookie; there is no account recovery or cross-device sync. Deployment needs one Node process and durable storage. Web context and the standalone agent skill's local memory are separate; copying context is the explicit handoff.
