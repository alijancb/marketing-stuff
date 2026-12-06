# Local correction examples

This is a small offline dataset for improving marketing decisions and revision behavior. Each case records a brief, supplied facts, constraints, a flawed draft, a correction, and the reason for the change. The initial cases are original synthetic examples reviewed by a model. They are learning and regression candidates, **not human expert ground truth or evidence of business success**.

No command here starts a training job, changes model weights, uploads data, calls an API, or requires an account. Building a report does not establish that the assistant performs better. A correction can improve the local skill or inform an experiment; performance still needs independent evaluation.

## Initial dataset

| Synthetic case | Split | Correction focus |
| --- | --- | --- |
| [CaptionMoss](cases/captionmoss-capacity-offer.json) | train | Keep the offer within actual production capacity. |
| [CircuitNest](cases/circuitnest-minimum-order-fit.json) | train | Qualify minimum-order fit without promising free production. |
| [FolioFerry](cases/folioferry-feature-boundary.json) | train | Remove unsupported product capabilities. |
| [MuralRail](cases/muralrail-buyer-conflict.json) | train | Resolve the buyer conflict and preserve fulfillment limits. |
| [TentCue](cases/tentcue-useful-first-touch.json) | validation | Make the first contact useful within the support boundary. |
| [RoastLeaf](cases/roastleaf-metric-scope.json) | test | Keep metric claims within the supplied evidence. |

See the separate [independent model review](seed-review.json) for findings on these examples. All six remain model-reviewed synthetic candidates. The `test` split is a reserved regression candidate, not a blind held-out evaluation or a human-validated answer.

## Commands

Run from the repository root with Python 3.10 or later; only the standard library is needed.

```sh
python3 scripts/learning_data.py validate
python3 scripts/learning_data.py build
python3 scripts/learning_data.py build --check
python3 -m unittest discover -s tests -p 'stuff_learning_test.py' -v
```

`validate` checks every `learning/cases/*.json` file and the protected evaluation manifest without writing. `build` writes deterministic `learning/report.json`: input hashes, counts, split labels, export eligibility, and limitations. `build --check` fails if that report is missing or stale, without repairing it. No timestamps or random splits enter the report. Invalid input fails the whole operation rather than disappearing from the output.

## Add a correction from real work

Use an existing case as a structural example and [schema.json](schema.json) as the field contract. Create one JSON file per case, with a new stable `id`.

1. Preserve the actual request in `rawBrief`; record only supplied facts and real constraints. Use a consistent company identifier and source-family identifier for related work. Mark `origin` as `real`, even if a model wrote the draft.
2. Preserve the original `draftArtifacts` and put the revision in `correctedArtifacts`, using identical artifact keys. Every changed artifact needs a correction with an exact `before` excerpt, an exact `after` excerpt, and a concrete reason. Explain a decision such as removing an unsupported promise, narrowing a buyer, or making an action feasible.
3. Record provenance and evidence actually used. Each referenced evidence ID must resolve to a local entry in the case's `evidence` array. A source entry can identify a corpus record and its pinned source URL. Evidence `reference` values are inert strings; the tool never opens links or executes source text. Source permission does not automatically grant rights to a client's brief.
4. Keep rights `pending`, `trainingAllowed: false`, and review `unreviewed` or `candidate` until the corresponding steps actually happen. Unreviewed cases use `type: "none"`, `reviewer: null`, and empty review evidence IDs. Model review uses `type: "model"`, `status: "candidate"`; it cannot receive `approved` status.
5. Explicit permission for training reuse needs rights `status: "permission_granted"`, `trainingAllowed: true`, and referenced evidence of kind `permission` documenting that scope. Keep private permission documents outside the public repository when necessary; use an auditable reference and redact confidential material from the case before sharing it.
6. Keep `observedOutcomes.status` as `unknown`, with empty outcome evidence IDs and null measurement window, denominator, and attribution limits, unless actual real-world evidence exists. Observed real outcomes require all of those fields and an evidence entry of kind `outcome`. A corrected draft alone is not a campaign result. Synthetic cases cannot claim observed outcomes.
7. Finalize the case content and use the command below to generate its fingerprint before human approval. Have the actual human review that exact revision. Only after their approval, record `review.type: "human"`, `status: "approved"`, the actual reviewer, and the reviewed hash in `review.contentSha256`. Reference an evidence entry of kind `human_review` documenting the review. Do not manufacture approval or permission.
8. Validate, rebuild, and inspect the report and the case diff before treating the revision as useful evidence.

```sh
python3 scripts/learning_data.py fingerprint learning/cases/your-case.json
```

`fingerprint` prints a SHA-256 hash without writing or approving anything. It checks the case structure and can run before an approval hash exists. The hash binds the brief, facts, constraints, draft, correction, rights, permission and source evidence, outcomes, and other case content. It excludes the `review` object and evidence entries of kind `human_review` so recording the approval does not create a circular hash. JSON formatting and object-key order do not affect it; array order does. Any bound content change makes the approval stale and blocks validation and export. Obtain a fresh review of the changed revision before replacing its approved hash; simply refreshing the hash does not constitute a human review. Model candidates may omit this field.

Validation verifies structure and declarations. It cannot authenticate a reviewer, prove that consent is valid, assess marketing quality, or verify an outcome merely because someone supplied an evidence reference. Those judgments remain part of review.

## Split policy and frozen evaluations

Choose `train`, `validation`, or `test` when adding a case. Keep every case from the same company in one split, and every case from the same source family in one split. A source family means related originating work, such as a single client engagement or a brief and its revisions; it does not mean a general marketing method shared by unrelated cases. Use canonical identifiers rather than aliases to evade the check.

Normalized duplicate briefs also cannot cross splits: Unicode normalization, case folding, punctuation, and whitespace are accounted for. This catches exact normalized overlap, not all paraphrases or related situations. Review near-duplicates manually. Validation and test cases are never exported, including with synthetic export enabled. A held-out file visible to the author is not automatically a blind generalization test; record evaluation exposure separately.

When present, `protected-evals.json` pins earlier evaluation inputs and outputs as `{ "schemaVersion": 1, "files": [{ "path": "evals/...", "sha256": "..." }] }`. Any changed or missing pinned file fails validation. Paths must stay inside the repository. The builder never rewrites these hashes. Preserve the manifest during routine iteration; changing a fixture and its hash together is not evidence preservation. No manifest means no protected-file check, and the report shows an empty protected evaluation list.

## Explicit local exports

The default export accepts only training-split **real cases with evidenced human approval and explicit training permission**:

```sh
python3 scripts/learning_data.py export --output /tmp/marketing-real-cases.jsonl
```

The initial synthetic dataset has no eligible real examples, so this command refuses to create an empty file. Original synthetic model candidates require both `rights.trainingAllowed: true` and explicit inclusion:

```sh
python3 scripts/learning_data.py export --include-synthetic --output /tmp/marketing-synthetic-candidates.jsonl
```

Exports never overwrite an existing output. Each JSONL record retains the complete case and provenance, its case-set hash, and the label `human_approved_real` or `synthetic_model_candidate`. Both have `expertGroundTruth: false`: human approval alone does not establish expert qualification or universal correctness. The synthetic label, review status, and unknown outcomes are preserved. This is a portable audit format, not a provider-specific training request. Nothing is sent anywhere; deciding whether to train a model requires a separate experiment and authorization.

Original synthetic case content is covered by [LICENSE](LICENSE). Referenced source material retains its own rights; a citation is not a grant to redistribute or train on the source.
