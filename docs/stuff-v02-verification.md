# stuff 0.2 integration verification

Checked on 2026-12-06. This version connects source retrieval to positioning, homepage copy, and outreach. It does not train model weights or claim measured marketing lift.

## Shipped behavior

The standalone skill package includes 581 attributed knowledge records and their complete notices. Its Python standard-library search works after copying the package outside the repository. The connected workflow selects examples for an open decision, checks applicability and mismatches, and carries the same audience, alternative, supported claim, offer, and next action through each artifact.

The copyable edition is self-contained and includes seven selected research cards, all eight prior marketing methods, and the new connected workflow. It is 9,139 words. It explicitly does not contain or search the entire local corpus. A text-only host uses the embedded shelf; a compatible file-capable host can search the full package. No upstream platform signup or API credential is required.

## Mechanical checks

- All 55 automated tests pass: 12 TypeScript tests, 12 catalog importer tests, and 31 stuff tests.
- Six standalone-package checks cover relocation, full corpus and notice preservation, tampering, missing manifests/notices, default quarantine, and root-wrapper compatibility.
- The portable artifact retains each selected card's limitations, outcome status, source links, and matching corpus IDs.
- Skill frontmatter validation, deterministic build/freshness checks, and the Astro production build pass. The generated public paste artifact matches the production output.
- The two known incorrect statistical excerpts remain quarantined from default retrieval. Other prescriptive sources remain labeled unreviewed; this is not a full factual audit of all methods.

## Development comparison

The frozen task and facts are in `evals/stuff-connected-marketing-v02/experiment.json`. Three fresh agents receive the same product brief and task, with a target of 900 words: ordinary model, connected skill, and ordinary model with exactly the evidence seen by the skill. Model and task are matched; context size necessarily differs. The third condition helps distinguish data value from workflow-instruction value.

The skill made three real searches and received nine records. All recorded source fields match the packaged corpus. Its final answer used Dunford's alternatives framework, Clerk's copy-to-agent example, and Tally's founder acquisition account, each tied to a concrete decision with a limitation. It read the connected-workflow reference and no additional case shelf, so the evidence-only condition receives the same nine records, including unused results.

Raw responses and retrieval trace are preserved without editorial rewriting. This is one run per condition on a familiar development task; it is not a held-out benchmark, human preference study, or evidence of acquisition performance.

The label-hidden independent review found the three answers essentially tied in practical value, with no material factual errors. The skill was modestly clearer about source-transfer conditions; the evidence-only answer supplied a stronger miniature demonstration; the ordinary answer was direct and usable. All three selected substantially the same audience, offer, and workflow. Sources added traceability and caveats, without establishing a material improvement in the homepage or outreach. The complete review is `evals/stuff-connected-marketing-v02/review.txt`; conditions and preserved output hashes are in `experiment.json`.

The observed improvement is functional: the skill searches the library and explicitly applies relevant records. This run does not establish that its artifacts outperform ordinary AI. A later evaluation should use unfamiliar real briefs and measure factual corrections, editing effort, adoption, and voluntary reuse rather than treating citations as a quality score.

## Portable behavior check

A separate fresh agent read only the paste edition, then answered a text-only task for an invoice-reminder drafting tool. It corrected an unsupported automatic-collection promise, retained the €9 monthly price and seven-day no-card trial, kept manual sending and payment verification explicit, and marked an illustrative example. It did not claim full-corpus search or live source access. The exact answer is saved as `portable-check.txt` in the comparison directory.
