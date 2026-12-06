# First customers: evidence → outreach → next decision

Use when the user wants initial customers, a focused acquisition attempt, or a review of outreach results. Start at the requested stage. This workflow is especially useful for B2B products with identifiable buyers; it does not assume every product needs cold email. A small copy edit still needs only a small edit.

## Establish the actual constraint

Reuse the product brief: actual capability, current alternative, reachable buyer, price or test offer, supported proof, available time, and access to evidence. Find the uncertainty that blocks the next useful action: who needs this, why try it, how to reach them, or why recent attempts failed. Do not commission a full market report before helping someone contact their first plausible buyer.

Choose one initial segment based on need, ability to find evidence of that need, product fit, and the founder's capacity to deliver. Explain a consequential tradeoff. Keep a plausible second segment as an alternative when evidence is weak; do not invent numerical scores to force a ranking. A ten-customer goal describes intent, not a forecast or a required ten-company list.

## Build a short evidence trail

If the audience or offer is still an assumption and the user requests research, follow [Customer evidence](customer-evidence.md) before constructing the prospect list. A segment should correspond to an observed situation the product can address; a reviewer's complaint is not permission to contact them or proof of current buying intent.

Use supplied interviews, replies, reviews, lists, and product facts first. If browsing is available and useful, inspect relevant public sources. Record the source URL or supplied record ID, observed date when known, exact relevant observation, and what it does and does not support. Separate the date of an event from the date you accessed a page. A competitor's current copy can show its promise; it cannot show which channel acquired its customers profitably.

For Treg-backed prospect discovery or page research, follow [Connected research](connected-research.md). Use the current user's connection and spending authorization. Do not turn a message-writing task into paid enrichment when the supplied context already supports a useful draft.

For audience and alternative analysis, use [Context and strategy](context-and-strategy.md). Search the local corpus or embedded research shelf only for an unresolved decision. State how a retrieved example changes the choice and where it differs. A famous company's reported result is not a forecast for this product.

Distinguish company fit from a reason to contact it now. A company having employees, a recent funding round, or a new job posting does not by itself prove the specific pain. Current first-person evidence is stronger than an old directory label; an old signal may justify a verification step. Without research access, work through supplied candidates and mark unsupported ones as unverified. Never substitute invented company names or emails for a factual prospect list.

Use a compact candidate record when prospecting is requested:

| Organization / domain | Fit evidence and source | Current signal / date | Unknown or mismatch | Decision |
| --- | --- | --- | --- | --- |
| Supplied or verified identity | What supports the segment | What supports relevance now, or unknown | What could disqualify it | Contact, verify, or exclude + reason |

Normalize organizations/domains before deduplicating; keep source IDs so the user can check the judgment. An organization is not automatically a verified recipient. Identify the appropriate role and contact route only from available evidence. Respect existing suppression and conversation history across experiments.

## Choose one feasible acquisition attempt

Select a motion that fits access, urgency, proof, and capacity. These are options adapted from `marketing-ideas`, not established winning channels:

| Motion | Useful condition | First deliverable | Limitation to check |
| --- | --- | --- | --- |
| Founder-led outreach | Identifiable organizations with a relevant need | Qualified shortlist + tailored message and useful sample | Reachability, evidence and delivery capacity |
| Community participation | Buyers discuss this problem in a community the founder can access | Helpful answer or demonstration for an actual discussion | Community rules and relevance; permission to participate is not permission to bulk-message members |
| Partner introduction | An existing relationship reaches the buyer | Specific mutual-value pitch and small joint test | Access and incentives; do not assume a partner's agreement |
| Customer referral | Existing users have experienced meaningful value | Contextual request and easy introduction wording | Evidence of satisfaction; no invented customers |
| Search-led content | Repeated questions and enough time to earn discovery | One useful answer or content brief addressing a supported query | Demand evidence and time to feedback; no search-volume estimates without data |

Make a usable artifact now. For outreach, use [Acquisition](acquisition.md): one observed situation, supported benefit, a small useful sample where possible, and one low-effort question. Omit unsupported praise, familiarity, urgency and performance claims. If there is no clear reason to switch, offer a bounded way to test usefulness rather than pretending differentiation exists. Keep product limitations and price consistent with the brief.

Match the batch and offered work to actual capacity. Free audits, concierge work, discounts and custom setup consume resources too. Do not promise ten personalized deliverables when the founder can complete two. Draft follow-ups only if requested or useful; a reply, opt-out, bounce or invalid route stops the generic sequence. Handle an existing conversation in context rather than treating that person as a new lead.

## Define what would change the next decision

Before interpreting results, record the hypothesis, segment, message version, offer, outreach window, meaningful outcome, observation window, effort/budget cap and review trigger. Define qualification in the product's terms. A polite reply, a booked conversation, a held qualified conversation, an activated trial, and a paying customer are distinct outcomes. Silence alone does not distinguish bad delivery, poor fit, weak offer or timing.

Choose a review window appropriate to the buying cycle and available capacity; do not import a universal 48-hour rule. A practical decision can be made with sparse evidence, but label its uncertainty. If comparing variants, record allocation and concurrent changes. Self-selected segments, different send dates, different offers and repeat contacts can confound the comparison. Use [Measurement and experiments](measurement-and-experiments.md) for a genuine controlled test.

## Review replies and decide what to do next

Reconcile attempted organizations, known delivery, unknown delivery, replies and meaningful outcomes before calculating rates. Keep the numerator, denominator and observation window visible; do not average percentages across unequal groups. Show immature observations separately from mature no-reply observations. No reply is an observation, not automatically a rejection. Missing outcome data is not a failed sale.

Group buyer-stated reasons with their record IDs or exact supplied language: wrong fit, absent capability, switching effort, price, timing, unclear value, or interest. Keep seller interpretations separate. A capability gap can require excluding a segment or changing the product rather than rewriting the message. A price objection from one person is not a mandate to cut the price for everyone.

Recommend one next decision: continue a bounded test, change a specific assumption, wait for observations to mature, or stop an unsuitable attempt. Connect it to evidence and name what remains unresolved. Finish the useful next artifact: a corrected qualification rule, revised message, contextual reply, or smaller offer. Do not merely say "iterate and test."

With file and execution tools, the optional `scripts/review_outreach.py` helper reconciles a normalized CSV without a service account. It only computes descriptive counts and follow-up holds; it cannot read inboxes, verify addresses, judge reply meaning, or select a winner. In paste-only use, apply the same denominator and maturity rules to supplied totals; do not claim to have executed the helper.

Run `python3 /path/to/stuff/scripts/review_outreach.py results.csv --as-of YYYY-MM-DD --window-days N`, with the user's actual snapshot date and chosen reply observation window. The CSV columns are `organization_id,experiment_id,segment,message_version,first_sent_at,delivery,reply,outcome`. Use one consolidated row per organization per experiment and stable organization IDs across experiments; reconcile domain aliases before running it. `first_sent_at` is a calendar date, not the last follow-up date. Delivery is `delivered|bounced|unknown`; reply is `no_reply|positive|negative|other|opt_out|unknown`; outcome is `none|qualified_conversation|trial|customer|unknown`. Blank statuses mean unknown. Outcomes are exclusive latest states, not cumulative funnel stages; do not infer a held qualified conversation from a trial. Use compatible definitions and a supplied snapshot that covers the chosen date. The tool counts holds across all supplied experiments, but cannot discover aliases or suppression absent from the input.

## Carry the learning into the next run

Keep one compact experiment record: ID, current segment and exclusions, evidence IDs, approved claims, offer, message version, measurement definition, observation window, results as of a date, buyer-stated reasons, next decision, and unresolved questions. For durable work, use [Client memory](client-memory.md) to store supplied results and scoped lessons, then load that client's context on the next task. In paste-only use, keep the record in conversation; do not claim persistence from a pasted prompt.

On resumption, read the previous record and newer evidence, retain stable organization IDs, check suppression and existing conversations, and identify the material change before drafting another batch. A repeated run with unchanged inputs should not create duplicate outreach. If no new evidence changes the decision, say what input or review date is needed. Manual review is sufficient; background monitoring requires actual tools and a separate user request.

Lead with the decision and requested artifacts. Show only the working records the user needs to assess or continue the work. Evidence logs are not customer-facing copy.

**Sources:** adapted from Corey Haines' MIT `marketing-loops` (state, review triggers, self-checks, repeated-run behavior) and `marketing-ideas` (channel options matched to constraints), with the existing `customer-research`, `competitor-profiling`, `prospecting`, `cold-email`, and `analytics` methods. Full pinned provenance is in SOURCES.json; permission notices accompany both editions. Upstream automation defaults, mandatory software, fixed numeric thresholds and claims that tactics are "proven" are not adopted.
