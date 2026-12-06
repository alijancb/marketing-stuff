# Customer evidence → audience → offer

Use when choosing an audience or offer requires evidence of what people actually struggle with, try, abandon or value. A company website establishes its published offer; company social posts establish what it says. Neither substitutes for customer research. Reuse saved client evidence and supplied interviews before buying more lookups.

## Search for a decision, not a pile of mentions

Name the unresolved choice: which job to serve, which switching obstacle to address, or which promise the product can fulfill. Keep the product's current capabilities and limits available so complaints do not become promises the product cannot deliver.

Use [Connected research](connected-research.md) for the user's Treg connection, current tool contracts, costs and batch limit. Discover the needed jobs in the catalog: web search, original-page extraction, public discussion search, thread/comments or reviews. Prefer routed capabilities where available. `treg.web.search` can discover sources and `treg.web.extract` can read accessible pages; social search and thread tools depend on the current catalog. Inspect their actual inputs rather than guessing endpoint names or pagination. A blocked source stays an access gap.

Search adaptively across:

- The product name/domain and a concrete job, including support questions, frustrations, workarounds and successful uses. Disambiguate names shared with unrelated products.
- Alternatives people actually mention using or leaving, and the reason for staying or switching.
- The job without the brand, to find people solving it manually or with another category of tool.

Terms such as “I use,” “can't,” “switched,” “looking for,” or “workaround” are discovery aids, not proof of a first-person experience. Include satisfied users and reasons to keep the alternative; complaint-only searches bias the conclusion. Let a found problem sharpen the next query instead of repeating broad review searches.

Open the original review or discussion, including the relevant reply context. Search snippets, generated summaries and listicles are leads, not inspected customer evidence. If only a snippet is accessible, retain its discovery status and exclude it from the evidence supporting the recommendation. Do not quietly turn vendor testimonials, affiliate posts, competitors' promotion or secondhand summaries into independent customer accounts.

## Keep the speaker and the claim together

Retain a small evidence record for each decision-relevant account. A compact JSONL or table is sufficient:

```text
id | source URL/permalink | author key | published date / unknown | fetched date
source kind | product or alternative | stated situation/job | short exact excerpt
reported problem or benefit | attempted workaround | stated consequence
qualifications or counterevidence | duplicate group | observation ID
```

Separate the excerpt from your interpretation. Preserve wording and enough surrounding context to avoid reversing its meaning; paraphrases are not quotes. Keep quotes short, attribute them and link the original. Do not infer occupation, company size, urgency, budget or willingness to pay when the speaker did not state it. A positive review is not proof of retention; a price complaint is not proof that a lower price would convert that person.

Use only the public author identifier needed for attribution and deduplication. First-person wording means a **self-reported experience**, not independently authenticated identity or verified purchase. Note visible vendor, affiliate or incentivized-review context. Unknown relationships remain unknown.

Deduplicate canonical URLs, repeated text and obvious cross-posts. Several comments by one author in one thread are one account of an experience, not several customers. Different authors in the same thread add perspectives but share recruitment/context; keep that dependence visible. Report independent accounts separately from mentions or votes. An anonymous forum sample cannot establish how common a pain is in the market.

For an old complaint, inspect current product documentation or a newer resolution before treating the missing feature as current. A later reply that solves the issue, a successful workaround or a user's reason to stay is material evidence. Preserve the historical report while updating its present implication. Do not diagnose frequency, channel performance or customer conversion from engagement counts.

## Choose a reachable situation and a deliverable offer

Group accounts by the situation and desired progress they describe, not by an invented persona. For each plausible audience, connect:

**observed job/trigger → reported obstacle → current alternative/workaround → capability that can help → remaining mismatch → way to test relevance.**

Compare candidates when the evidence supports more than one. Prefer a clear, consequential problem the current product can address over a large pile of vague complaints. Explain the tradeoff in words, with evidence IDs; avoid weighted scores that manufacture certainty. State who is excluded because the needed capability, affordability, access or switching requirement is unsupported. If no candidate clears that bar, return the strongest unresolved hypothesis and the specific evidence needed rather than forcing an audience selection.

Shape the offer around an achievable change in the reported workflow. Check feature/plan boundaries, migration effort, existing alternatives and the operator's capacity. Produce the useful first asset now: for example a copyable workflow, specific comparison, corrected setup instructions or draft addressing the actual objection. Do not promise concierge work, discounts, integrations or migration that have not been authorized or established.

Where the discussion happened is a possible research or distribution venue, not permission to contact its authors or proof it is the best acquisition channel. Draft for the chosen audience without pretending a new recipient personally made a cited complaint.

Stop research when the evidence supports a defensible provisional choice and its main objection has been examined, when another lookup is unlikely to change it, or when the budget/access limit is reached. No universal review count makes a segment validated. If coverage remains weak, give the bounded result and name the gap.

## Save evidence without promoting it into outcomes

Follow [Client memory](client-memory.md). Store inspected public reviews and discussions as `observe` records with `evidence_type: public_signal`, the actual URL, fetch timestamp and source text. Preserve publication dates per account; use an observation's `event_date` only when it correctly describes that observation. Review the adapter output before saving; website extraction does not make a public review a verified product fact. Unsupported response shapes may be normalized manually from inspected fields.

Use `remember` for a scoped observation such as “these authors reported this obstacle,” citing its observation IDs. Store the proposed audience, mechanism and offer as `learn` records with `status: hypothesis`, evidence IDs and limitations. Do not label public reviewers as the client's supplied `user_report`, create acquisition `result` records from reviews, or upgrade a hypothesis to `supported` because several people agreed. Actual client outcomes are a separate later input.

On return, load this client's memory, check source age and contradictions, and explain which new account changed the proposed audience, exclusion or offer. Re-importing the same reviews is not new learning. Keep client research out of the shared corpus and Git.

## Deliver the decision and its next test

Lead with the chosen audience and offer, then the ready asset. Show the few accounts that materially support the choice, the strongest counterevidence, and what remains inferred. Link sources and retain the fuller record privately.

Define the next observable behavior that would change the decision: for example completing the target workflow, switching a real use case, or declining with a stated blocker. Specify who is eligible, what is counted, the observation window, and a baseline or baseline-collection step. Distinguish reach, voluntary reports, verified use and payment. Public research improves the basis for a test; it does not demonstrate demand, conversion lift or a winning segment by itself.
