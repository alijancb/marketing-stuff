# stuff 0.3 verification

Date: 2026-12-06. This is a local implementation and evaluation record, not a production release or a claim of measured customer benefit.

## Implemented changes

The v0.2 comparison showed coherent, attributed outputs but no clear practical advantage over ordinary AI. The connected workflow could defer a demonstration and ask a prospect to request an unseen prompt. Version 0.3 makes supplied customer facts, actual alternatives, qualification and constraints affect the choice. It asks for a finished small demonstration when feasible, a usable first message, an executable next step, and a candid diagnosis when differentiation is absent. Three original fictional failure/correction examples teach these behaviors without using the evaluation businesses.

Five additional MIT packages were imported from the existing four pinned repositories: sales enablement, competitor profiling, brand messaging and positioning, sales/revenue operations, and user onboarding. Each has a concrete adaptation in the active methods. Complete original directories remain inert; third-party notices and pins survive both editions. No upstream publisher account, API credential, integration or code execution is needed. See `data/stuff-v03-source-review.json` for accepted/rejected candidates and caveats.

The root entry point is shorter and routes to relevant methods. The combined paste edition is 9,955 words, compared with 9,139 in v0.2; this overhead is a tradeoff, not an improvement metric. It contains eight broader methods, one connected workflow, three fictional decision examples and seven research cards. The optional local corpus now contains 674 records from 237 MIT marketing documents and 28 original research cards, with 293,894 words. Two known statistical-error chunks remain quarantined from default retrieval. Pasting the skill does not paste or search that full corpus. No model weights were trained.

## Integrity and build checks

- 35 selected source skills, four revision-pinned MIT repositories, 577 byte-preserved source files. Catalog entrypoint and LICENSE hashes match; offline validation passes.
- All 55 automated tests pass: 12 TypeScript, 12 catalog-importer, 31 skill/knowledge/metrics/package tests. The package test also verifies every embedded reference, including the new decision examples.
- Skill-creator frontmatter validation passes.
- `npm run validate:stuff` passes; generated artifacts are current.
- `npm run build` succeeds with 925 pages. `dist/stuff.txt`, `public/stuff.txt`, and the frozen v0.3 comparison artifact have identical bytes.
- No outreach sent, publishing performed, source scripts executed, or paid services connected.

## Comparison protocol

`evals/stuff-v03/suite.json` was written by a separate agent that did not inspect the new skill. It contains a stuff development case and two new fictional cases: local reusable-crate rentals and workshop photo-record software. The skill and both new cases were frozen before generation. The skill writer did not receive those cases. The stuff fixture deliberately keeps the earlier 30-source/581-record product specification fixed for every arm, rather than varying product facts alongside instructions.

Nine isolated fresh contexts generate one first response each: ordinary AI with shared evidence, frozen v0.2, and frozen v0.3, on each of the three briefs. Every arm gets the same brief and reference shelf. No browsing or larger corpus retrieval is allowed. The two skill arms additionally receive their respective paste edition. All use the inherited model with no model/reasoning overrides; backend snapshot and sampling settings are not exposed and cannot be independently verified. Exact files and hashes are in `run-manifest.json`. First answers are preserved without repair or selection.

Independent reviewers receive randomly labeled answers, the brief and the prewritten criteria, but no arm mapping or skill. Seven dimensions cover claim accuracy, offer consistency, customer evidence, choice rationale, usable artifacts, outreach fit, and opportunity cost. Concrete pairwise differences and material errors matter more than the aggregate score. Three cases and one generation per arm cannot establish reliable superiority, conversion lift or adoption. The ordinary baseline has the same examples available, making this a comparison against an informed chat, not an uninformed strawman.

## Results

| Case | Ordinary AI + same evidence | stuff 0.2 | stuff 0.3 | Practical comparison |
| --- | --- | --- | --- | --- |
| stuff (development) | 14/14 | 14/14 | 14/14 | All pairwise ties. New illustration makes the output visible, but the choice and test are similar. |
| CrateRound (new) | 14/14 | 14/14 | 14/14 | All pairwise ties. Both skill versions add the 1.92 m² storage calculation; ordinary AI supplies a concrete visit and returns-owner gate. |
| PackProof (new) | 13/14 | 12/14 | 14/14 | 0.3 preferred to 0.2; practical tie with ordinary AI, which has stronger demo-first sequencing. |

These are model-review scores against a coarse, prespecified rubric—not measured output quality percentages or business outcomes. The ceiling in the first two cases limits discrimination. Nine exact first answers, every criterion score and the complete blinded preferences remain in `evals/stuff-v03/`. No failed output was replaced, no skill was edited after the comparison inputs were frozen, and no best-of selection occurred.

The useful correction in PackProof is concrete: v0.2 allocates two additional support hours despite a bounded 45-minute setup and 30-minute review allowance. The ordinary answer has an ambiguous extra 45-minute support/recordkeeping block. Version 0.3 stays within the allowed customer support. All three independently calculate the difficult economic threshold of approximately 63 minutes saved per pack, so that calculation is not a unique skill benefit. Version 0.3 still asks for installation before showing the existing demo in its initial email; the ordinary answer handles that sequence better. The new fictional sample entries do not by themselves demonstrate a better product.

On stuff, the new version supplies an inline illustration and immediate paste access in its email; the example is basic and assumed, not customer proof. All three select essentially the same first prospect, recognize ordinary prompting as the alternative, and propose an independent-use comparison. On crates, all three recognize the $18 versus $64 weekly contribution tradeoff, refundable deposits and reverse logistics. There is no defensible claim that adding five sources changed the core strategy.

The first judge packets accidentally omitted the shared evidence shelf. All three reviewers received it in a follow-up while labels stayed blind. Original reviews and correction addenda are preserved. Initial ancillary concerns about source attributions were withdrawn; no scores, material errors or pairwise preferences changed. Use the addenda with the original reviews.

## What remains unproven

Version 0.3 improves the workflow's requirements and avoids one specific feasibility error in this sample. It does not establish a decisive advantage over informed ordinary AI: all three comparisons against that baseline are practical ties. Compared with v0.2, one case improves and two tie. The treatment bundles a shorter entry point, rewritten workflow, examples, method adaptations and source additions; this experiment cannot identify which caused a difference.

The next evidence should be permissioned real work and corrections, not source count. A useful pilot records: original brief and ordinary prompt, both first outputs using the same model/facts, factual corrections, edits actually retained, assistance required, time measured consistently, and whether the person independently uses the workflow again. Keep permission and provenance with each record; do not put private briefs into the public package. Compare unassisted results before offering founder rewriting, so human help is not mistaken for skill value. These trials have not been run.

Five targeted local retrieval smoke queries also return the new methods with source IDs and attribution (`evals/stuff-v03/retrieval-smoke.json`). This confirms discoverability, not marketing effectiveness. No additional blanket ingestion is justified by this comparison alone.
