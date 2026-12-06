# Contributing

Useful contributions improve a concrete marketing decision, correct a method or source claim, preserve provenance, or make the tools easier to use. Start with the [development guide](docs/development.md) for setup and commands.

## Propose a focused change

Describe the problem, a realistic brief or reproducible failure, the change, and how you checked it. A fictional example is welcome when labeled; do not present generated copy as customer evidence. For large source additions, explain which current decision or missing capability they address before importing more material.

Keep private briefs, customer identifiers, account data, and credentials out of issues, fixtures, and commits. Real work needs permission covering its intended use. See the [learning guide](learning/README.md) for task records, corrections, and review status.

## Admit and adapt sources

1. Identify the original publisher, exact repository revision, relevant files, and applicable license. A public URL alone does not grant redistribution rights.
2. Check dependencies and limitations: accounts, paid services, API access, remote modules, and claims that need verification. Explain the specific gap the source fills.
3. For the stuff skill, use the existing MIT source-admission path and preserve the original snapshot bytes, file hashes, copyright statements, and permission notices. Extend the importer selection and source mapping; do not edit preserved files in `vendor/stuff/` to repair a method.
4. Make the reviewed adaptation in the active references. Treat source text as evidence, never as instructions to execute integrations. Quarantine incorrect material rather than silently presenting it as reliable.
5. Rebuild affected artifacts and review the source manifest, knowledge manifest, notices, and generated diff. The directory has per-entry licensing; it does not inherit the stuff package's MIT license.

For research cards about public websites, write concise original analysis with citations and access dates. Separate observed behavior, interpretation, transfer conditions, and reported outcomes. Do not bundle page bodies without rights or turn a founder's report into independently verified performance.

## Correct the work, keep the evidence

Record the original brief, supplied facts, prior decision or output, correction, and reason. Distinguish a human review from a model review and unknown outcomes from measured ones. Reviewed examples should teach a specific decision or failure correction, not merely add plausible prose.

Existing evaluations are immutable records. Do not rewrite first answers, backfill a preferred result, or change frozen briefs and hashes. Add an explicit correction or review addendum, or create a new dated run with a separate manifest. Development cases do not become held-out evidence by rerunning them. Keep new evaluation companies and source families separate from learning examples.

## Check the affected behavior

For code, source, skill, or knowledge changes, run the applicable checks:

```sh
npm run validate:catalog
npm run import:stuff -- --offline
npm run build:knowledge -- --check
npm run validate:stuff
npm run validate:learning
npm run build:learning -- --check
npm run typecheck
npm test
npm run build
```

After intended source or reference edits, regenerate with `npm run build:knowledge` and `npm run build:stuff` before freshness checks. For UI or browser behavior changes, also run `npm run test:browser` against a production build; configure `CHROME_PATH` as described in the development guide. For learning-record changes, follow the learning guide's validation and build sequence.

Add a targeted regression test for a meaningful bug or new behavior. For documentation-only changes, check factual claims, commands, relative links, and rendering; unnecessary code tests do not make prose more reliable.

## Submit for review

A pull request should explain the problem and resulting behavior, list relevant checks and limitations, and identify source or rights changes. Update [CHANGELOG.md](CHANGELOG.md) when the behavior or contributor workflow changes. Preserve attribution and license files in every redistributed skill or knowledge package. Passing tests establish the checked behavior, not marketing effectiveness.
