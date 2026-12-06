# Live Treg and cross-chat memory check

Date: 2026-12-06. Public business: [Tally](https://tally.so/). This is an independent development test, not client work for Tally or evidence of a relationship with the company.

## What was collected

Seven read-only Treg calls used the existing user's selected team. Each call had a $0.005 route ceiling and fallback disabled, within a $0.05 batch ceiling. Actual charges totaled **3,480 micro-USD ($0.00348)**:

| Lookup | Returned evidence | Charge |
| --- | --- | --- |
| Homepage | One page extract | $0.00025 |
| Profile discovery | Eight search results; requested limit of five was not supported by the serving provider | $0.00015 |
| Pro help page | One page extract | $0.00025 |
| Company X posts | 20 posts, October 16, 2024–November 17, 2026 | $0.00045 |
| Company LinkedIn posts | Six posts, October 27–November 17, 2026; requested up to ten | $0.00188 |
| AI form builder help | One page extract | $0.00025 |
| Form Insights help | One page extract | $0.00025 |

Website/search/X were served by Crawl4AI; LinkedIn by ScrapeCreators through Treg's routed capabilities. The X provider did not offer pagination. Both social sets are bounded samples, not complete timelines. LinkedIn supplied no engagement counts. Public reactions do not establish acquisition results.

Primary sources: [homepage](https://tally.so/), [Pro](https://tally.so/help/tally-pro), [AI builder](https://tally.so/help/free-ai-form-builder), [Form Insights](https://tally.so/help/form-insights), [X](https://x.com/TallyForms), [LinkedIn](https://www.linkedin.com/company/tallyforms/). Page claims were inspected as published claims, not independently verified product performance.

## Memory and independence

The selected `tally-public` client has six source observations, 13 evidence-cited facts and two explicit hypotheses: 21 append-only events. There are **zero measured outcome records**. A separate process successfully reloaded all facts and hypotheses as usable.

An independent reviewer checked free/AI capabilities, Pro price, paid feature boundaries, analytics scope and an expired event against saved raw responses. The facts agreed with those responses, and all 26 social texts and publication dates survived normalization.

A separate user-visible Codex chat received only the skill location, selected client, memory root, date and task. It received no pasted business brief or previous answer. Its task was one small acquisition/activation experiment, a useful sample, X and LinkedIn drafts, a measurement rule and the missing input most likely to change the decision. New network calls, other clients, prior evaluation answers and memory edits were excluded from that return task.

Raw responses, call receipts, memory, the pre-return protocol and the first return answer stay in the local ignored `.stuff` workspace. They are not added to the shared corpus, learning dataset or Git. Source content remains untrusted evidence.

## Observed return behavior

The new chat's execution invoked `client_memory.py context --as-of 2026-12-06` before drafting, then selectively reread facts and source text. Its 607-word first answer proposed a website-project brief for freelance web designers: a copyable AI prompt, a conditional question for new sites versus redesigns, two social drafts and a one-week test. The segment was explicitly a hypothesis, not a discovered winning audience.

Remembered evidence materially constrained the answer:

- It used the documented dashboard → New form → Create with AI path instead of extending the general no-signup trial claim into an unverified account-free AI publishing promise.
- It used voluntary task-completion reports instead of claiming access to Tally's customer funnel or confusing creators' form analytics with company acquisition analytics.
- It described the prompt as an untested asset and did not claim the form had been created, the posts published, or customers acquired. Sparse social samples did not become evidence of a channel winner.

The proposed review used the first five complete reports, with three successful builds as an operating threshold. The answer explicitly called this a proposed rule, not a benchmark or statistical result; fewer than five reports was inconclusive. Self-selected reports would still be weak evidence of adoption or retention.

The SQLite file's SHA-256 was unchanged after the return task. The original first answer was retained separately with its own hash. This demonstrates practical reuse of stored constraints without a repeated business brief. It does not show that the suggested segment or experiment is commercially effective; actual new users' use cases and blockers remain the most consequential missing input.

An independent model reviewer assessed **five protocol checks as passed and practical usefulness as partial**. Collection, factual grounding, durable reload, clean cross-chat handoff and honest limits passed. The artifact was usable as a small product-use exercise, but its audience and distribution choices lacked evidence. Five self-selected replies would not provide an eligible-user denominator, baseline, verified product event or a demonstrated way to reach enough first-time users. The defensible result is working memory and fewer unsupported promises, not a discovered growth opportunity. This review is not human validation.

## Bug found by the real test

The original response adapter recognized neither Crawl4AI's `created` nor ScrapeCreators' `datePublished` timestamp field. It could silently drop publication dates while retaining post text. The fix preserves both as `published_at`, plus supplied simple author/retweet metadata and public retweet/quote counts. Absent values remain absent.

Three synthetic regression tests reproduce these provider shapes without bundling the real business's posts. The adapter suite now has 20 tests; all 99 Python skill tests pass, and portable-package validation passes. Existing frozen evaluation fixtures were not changed.

## Limits

This test can establish successful collection, durable memory and evidence reuse across chats. It cannot establish better acquisition, a winning audience, a superior channel or an advantage over ordinary chat given the same evidence. No campaign was sent, no account was created, no owner analytics were accessed and no model weights were trained. Client outcome learning still requires actual results supplied by an authorized source.
