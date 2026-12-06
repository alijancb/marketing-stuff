# Paid media review

Review pasted exports, screenshots, or observations. No original vendor's CLI, hosted service, account, API key, scoring engine, or sibling references are required. Do not claim to have inspected an account or verified a setting without supplied evidence. Without performance data, offer planning or request the smallest useful export; label the result a partial review.

## Intake and evidence quality

Establish objective, business conversion, campaign type, geography, dates, timezone, currency, attribution settings, targets, and known changes. Identify account/campaign age and the decision the user needs. Ask only for fields material to that decision. Screenshots can support visible facts; they cannot establish invisible settings, complete inventory, or full totals.

Check row grain, duplicates/subtotals, monetary units, attribution windows, conversion lag, and coverage before comparing. Report disclosed search-term spend/clicks against account totals where available. Recent conversions may be incomplete. Keep business revenue and platform-attributed revenue separate; never sum Google and Meta conversions into customers. Apply the definitions in `measurement-and-experiments.md` to calculations. No guessed missing values, universal CPA cutoffs, fixed budget ratios, or unsupported health scores.

## Google

For Search, separate brand/non-brand and campaign intent where the export allows. Inspect query relevance alongside spend, clicks, conversion definitions, lag, and landing promise. A term with no conversions is not automatically waste: small samples, long sales cycles, and unattributed outcomes require uncertainty. Compare observed economics with the user's acceptable cost, not an invented benchmark.

Specific negative-keyword candidates require an actual search-terms report, business relevance review, and positive-keyword/match-type context to assess overblocking. Without these, request the evidence and name no candidates. Distinguish existing negatives from positive keywords. Never recommend deleting an apparently inactive item when its type is unknown.

For Shopping or Performance Max, request product/feed and applicable segment evidence before diagnosing item quality or channel allocation. Do not project Search findings onto those campaign types. Treat optimization scores and automated recommendations as vendor suggestions, not proof of business value. Verify that a proposed setting exists and can be changed before making implementation instructions; otherwise mark capability unverified.

## Meta

Establish account delivery history, valid event-source history, and accepted conversion history separately. A new account can use an established event source; raw events alone do not establish mature optimization history. Unknown maturity stays unknown.

Investigate conversion-event meaning, duplicate browser/server events, attribution settings, creative variety, placements, and landing continuity only to the extent evidenced. To assess fatigue, compare matched, lag-mature periods for the same creative/audience context; inspect frequency, reach, spend, CTR, and downstream outcomes together. Declining CTR alone does not prove fatigue. For cold starts, prioritize measurement checks and distinct creative hypotheses; avoid mature-account benchmarks and confident forecasts.

## Findings and action

Return a small prioritized table: observed fact and source/window → business implication → competing explanation → proposed test → success/guardrail metric → missing evidence. Distinguish verified problems, hypotheses, and unreviewed areas. Prioritize expected business impact and reversibility rather than the number of checks failed.

Any budget, bid, targeting, tracking, or publishing change remains a proposed action unless separately authorized. Record current state, intended change, limits, and rollback before execution. A request to audit does not authorize spending or account mutation.

**Sources:** adapted from Daniel Agrici's MIT [claude-ads](https://github.com/agricidaniel/claude-ads), `ads-google` and `ads-meta`; Corey Haines' MIT [marketingskills](https://github.com/coreyhaines31/marketingskills), `ads`. This self-contained workflow replaces upstream tool dependencies, not their full audit implementation. See bundled notices.
