# Stuff v0.4 verification

Date: 2026-12-06. This release implements a first-customer workflow and an offline outreach reviewer. It does not establish better customer acquisition or model superiority.

## What changed

- Connected customer evidence, qualification, a feasible offer, outreach drafts, and review of actual replies in one [method](../skills/stuff/references/first-customers.md). The prior positioning → homepage → outreach method remains available.
- Added complete `marketing-loops` and `marketing-ideas` package directories from the existing Corey Haines pin. There are now 37 source skills across four MIT repositories and 590 preserved source files. [Adaptation review](../data/stuff-v04-source-review.json).
- Rebuilt the local corpus to 720 records from 248 marketing documents plus 28 research cards. Both editions preserve notices; the paste edition embeds nine methods and seven selected research cards. It is 11,569 whitespace-delimited words; the file package loads relevant references progressively.
- Added a standalone Python standard-library [outreach reviewer](../skills/stuff/scripts/review_outreach.py): explicit denominators, unknown coverage, user-chosen maturity window, exclusive outcome states, cross-experiment organization holds and input validation. It does not infer causality or select a winning message. Stable IDs and prior alias normalization are required.

## Behavioral comparison

[Protocol](../evals/stuff-v04/protocol.json), [first answers](../evals/stuff-v04/outputs/), [assessment](../evals/stuff-v04/assessment.json), and [hash manifest](../evals/stuff-v04/run-manifest.json) are preserved. Inputs and outputs are also pinned in the learning pipeline's protected-evaluation manifest. No examples were added to the training candidates.

| Fresh fictional task | Ordinary chat | Stuff v0.4 | Finding |
| --- | --- | --- | --- |
| Qualify six supplied prospect records, choose a segment and produce usable outreach under two-sample/90-minute capacity | Met 5/5 checklist criteria | Met 5/5 | Practical tie |
| Review two nonrandomized cohorts, incomplete observations, a false feature promise and an opt-out under another ID | Met 5/5 checklist criteria | Met 5/5 | Practical tie |

Both conditions received the same scenario facts and a 650-word limit, with no browsing or sending. The skill condition also read the relevant methods. Outputs were generated once and retained without rewrites. The skill probe delegated its second scenario within its branch, while the ordinary probe handled both; this and the unblinded root-agent review limit the comparison. No human scoring or actual customer results are present. The helper-schema documentation paragraph was added while probes were active; substantive method rules did not change. The manifest records the final package snapshot, not exact bytes captured at every agent read.

Stuff included a more explicit review cadence and reconciled totals. Ordinary chat reached the same practical decisions; it also used a slightly ambiguous label for the positive-reply numerator in one sentence. These differences do not support a superiority claim. The concrete gain in this release is a reusable process and tested computation, with real-user usefulness still unmeasured.

## Executable verification

- `npm test`: 81 passing tests (12 TypeScript, 12 importer, 57 skill/knowledge/learning/metrics tests). Includes 12 new outreach tests covering unequal groups, unknown data, incomplete windows, duplicates, contradictory bounce states, shared organizations, and portable execution.
- `npm run typecheck`: zero errors, warnings or hints.
- `npm run build`: 925 static pages built successfully; no publication performed.
- `python3 scripts/build_stuff.py --check`: source hashes, notices, method mappings and generated editions verified offline.
- Skill Creator `quick_validate.py`: valid. Invoked with an isolated `uv --with pyyaml` environment because the system Python lacks PyYAML; no project runtime dependency was added.
- Learning validation preserves historical evaluations and the new first outputs. No model weights were trained.

The helper was also executed against a [ten-organization CSV](../evals/stuff-v04/inputs/outreach.csv); [its JSON output](../evals/stuff-v04/helper-review.json) preserves 6 confirmed agency deliveries, 2 positive replies, 3 pending no-replies, 2 founder deliveries, 1 positive reply, and separate unknown/stop states. The fractions are descriptive 2/6 and 1/2, with no winner inferred.
