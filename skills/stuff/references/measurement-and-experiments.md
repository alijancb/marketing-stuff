# Measurement and experiments

## Establish what the numbers mean

Before calculation, identify the decision, event definition, unit of analysis, time window, attribution window, timezone, currency, and eligible population. Use supplied rows or summaries; never imply access to an analytics account. Unknown is not zero. Mature cohorts only enter completed-window comparisons; report pending cohorts separately. Do not add overlapping totals, users counted in multiple segments, or conversions from different attribution models.

For a tracking plan, return event → exact trigger → required properties → deduplication/counting rule → decision supported. Test successful, failed, repeated, and consent-dependent paths. Avoid personal data in campaign URLs and event properties. A proposed event name does not mean collection is already implemented.

Calculate aggregate rates from summed numerators and denominators, not averages of row rates. State each denominator: clicks/impressions; purchases/eligible sessions; unique activated users/eligible signups. Conversion events/clicks may exceed one and is not a unique-person conversion rate. CPA is spend/conversion events. Paid acquisition cost per new customer uses new customers, not all customers; fully loaded CAC also needs the agreed acquisition costs. Revenue/spend is revenue ROAS, not profit or incrementality. Keep platform attribution separate from business revenue reconciliation.

The optional local `scripts/analyze_metrics.py` computes descriptive totals and ratios from a user-provided CSV. It needs only Python's standard library, never a vendor account; chat calculations do not require it. Canonical columns: `impressions,clicks,conversions,new_customers,spend,revenue`; missing columns/cells remain unknown. Monetary columns require one `currency`; optional `money_unit` must be `major`. Use nonnegative plain decimal numbers, without symbols, percentages, or thousands separators. Rows must have compatible definitions/windows and be nonoverlapping. The helper cannot verify these semantics or infer attribution. It reports no significance, forecasts, or profit.

## Experiments

Write a falsifiable hypothesis tied to one primary metric. Define the randomization unit, stable assignment, eligibility, control/change, smallest worthwhile effect, observation window, guardrails, allocation, and stopping rule before launch. Account-level outcomes need account-level randomization/analysis; repeated sessions are not independent users. Plan sample size from the actual baseline, effect, power, and statistical method; do not copy a generic traffic table.

Check instrumentation and allocation imbalance before interpreting effects. With a fixed-horizon design, do not repeatedly test significance and stop on the first favorable result; sequential monitoring needs a prespecified valid method. Treat exploratory segments and multiple metrics as exploratory unless multiplicity is addressed. Small or unfinished samples yield descriptive observations, not a winner.

A p-value is the probability, under the null model and its assumptions, of data at least as extreme as observed; it is not the probability that the null is true. Report counts, effect size, uncertainty, maturity, and practical impact. Inconclusive does not mean equivalent. Without calculation tools, give the design and required inputs rather than manufacture confidence intervals.

## Product-market fit

Assess a named segment and job using retained behavior, repeated value, willingness to pay, customer pull, and qualitative explanations. Record survey eligibility, responses, nonresponse, and sample size. A “very disappointed” survey and a 40% heuristic are contextual signals, not a pass/fail guarantee. Separate organic demand from discounts and launch attention; inspect mature retention by cohort. Recommend one next learning step before broad scaling claims.

**Output:** decision, definitions, calculated evidence, uncertainty, and next action; separate facts from hypotheses.

**Sources:** MIT [marketingskills](https://github.com/coreyhaines31/marketingskills) `analytics`; MIT [claude-gtm-plugin](https://github.com/manojbajaj95/claude-gtm-plugin) `ab-test-setup`, `product-market-fit-analysis`. Adapted with corrected statistical interpretation; see bundled notices.
