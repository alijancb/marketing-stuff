![stuff — Marketing engineering for your first customers.](docs/assets/stuff-header.svg)

# stuff

**Marketing engineering for your first customers.**

Give stuff your product facts, customer evidence, and constraints. Find a reachable segment, prepare useful outreach, and use the replies to decide what to do next. Keep the buyer, evidence, offer, and results connected across attempts.

Copy it into a conversation with your AI and start with the task you need done. No terminal, upstream signup, or marketing account required.

**v0.4** · 37 selected MIT source skills · 9 methods · 720 local knowledge records · 7 research cards in the paste edition

[Copy the skill](public/stuff.txt) · [Complete package](skills/stuff/) · [Source manifest](data/stuff-sources.json) · [Changelog](CHANGELOG.md)

## Try it

1. Open [stuff.txt](public/stuff.txt), choose **Raw**, and copy the entire file.
2. Paste it into a new conversation with your AI.
3. Add your brief. Start with this:

```text
Use stuff to help me find my first customers.

Product: [what it actually does, and what it cannot do]
Customer: [who it is for and the situation they are in]
Current alternative: [what they do today]
Evidence: [customer words, observations, or results I can support]
Offer: [price, trial, and the action I want someone to take]
Constraints: [time, budget, access, and anything I cannot promise]

Choose one reachable segment and explain the tradeoff. Qualify the
candidates I provide, or research them if browsing is available.
Write a message and a small useful sample within my capacity.
Define what we should learn and when to review the results.
Label assumptions; never invent prospects or verified contact details.
```

Come back with the replies: “Here are the results and the messages we sent. What should I continue, change, or stop? Write the next useful message.” Small edits work too.

For a file-capable agent, copy the complete [`skills/stuff/`](skills/stuff/) folder and have it read [`SKILL.md`](skills/stuff/SKILL.md). Keep the references, knowledge, license, and notices together. The package includes local search; the paste edition contains its seven selected cards. Both depend on your AI host's available tools and context capacity.

## What it can help with

| Work | Useful output |
| --- | --- |
| [First customers](skills/stuff/references/first-customers.md) | Qualified shortlist, executable offer, outreach drafts, and an evidence-based next decision |
| [Positioning and research](skills/stuff/references/context-and-strategy.md) | A buyer, current alternative, supported promise, and clear tradeoff |
| [Copy and conversion](skills/stuff/references/writing-and-conversion.md) | Homepage sections, landing pages, and focused edits |
| [Content and search](skills/stuff/references/content-and-search.md) | Content briefs, SEO recommendations, and AI-search hypotheses |
| [Voice](skills/stuff/references/voice.md) | Voice guidance applied to actual copy |
| [Acquisition](skills/stuff/references/acquisition.md) | Prospecting plans, outreach drafts, and creative concepts |
| [Lifecycle and growth](skills/stuff/references/lifecycle-and-growth.md) | Launch, onboarding, email, and retention work |
| [Measurement](skills/stuff/references/measurement-and-experiments.md) | Defined metrics, experiment plans, and qualified conclusions |
| [Paid audits](skills/stuff/references/paid-audits.md) | Analysis of supplied Google or Meta exports |

The [first-customers workflow](skills/stuff/references/first-customers.md) keeps evidence, qualification, message versions, observations, and next decisions together. It supports manual runs and user-provided lists without a CRM. The [positioning → homepage → outreach workflow](skills/stuff/references/positioning-to-outreach.md) remains available when the task calls for it.

The complete package also includes an optional offline [outreach reviewer](skills/stuff/scripts/review_outreach.py). It reconciles a normalized CSV with explicit denominators, unknown statuses, observation windows, and organization-level follow-up holds. It does not read inboxes or declare an experiment winner. [Schema and usage](skills/stuff/references/first-customers.md#review-replies-and-decide-what-to-do-next).

## A small example

**Fictional input:** A tool turns pasted meeting notes into draft client updates. The founder can make two samples this week; there is no automatic sending or customer proof yet. A supplied studio owner says they rewrite notes every Friday. Another requires an integration the product does not offer.

An illustrative result:

- **Select:** Start with the studio whose stated workflow fits; exclude the integration-dependent prospect. Keep the evidence attached to that decision.
- **Make:** Draft a short message with an example using invented notes, so the recipient need not share confidential data to see the output.
- **Review:** When replies arrive, distinguish requests for samples, missing capabilities, opt-outs, and silence. Keep follow-ups out of existing conversations and respect the two-sample limit.
- **Continue:** Revise the qualification rule or message based on the actual replies, retaining what was tried and why.

This illustrates the process. It is not evidence that the tool gets customers, or that a skill outperforms ordinary chat.

## What backs it

The methods adapt **37 selected skills from four revision-pinned MIT repositories**. The complete package includes **720 attributed knowledge records**; the portable edition embeds **seven original research cards**. Sources, dates, limits, hashes, and required notices are preserved. [Inspect the sources](data/stuff-sources.json) or [the corpus manifest](knowledge/stuff/manifest.json).

The v0.3 comparison used three cases and nine first answers. It found **no decisive practical advantage over ordinary AI given the same evidence**. It did identify one support-limit correction relative to v0.2. [Read the protocol, results, and limits](docs/stuff-v03-verification.md).

The v0.4 development check used two fresh fictional tasks: first-customer outreach and reply review. Both conditions met the practical checklist, with no clear advantage established. The new offline helper has 12 tests; it adds repeatable computation without promising better marketing outcomes. [See the first outputs and verification](docs/stuff-v04-verification.md).

Without browsing or supplied data, stuff works from your context. It does not gain account access, send campaigns, or verify unavailable results just because you paste it into a chat.

## How it learns

The local pipeline starts with six fictional before/after cases: four training candidates, one validation case, and one test case. It records correction reasons and keeps the splits separate. Real work needs permission and review; model-reviewed examples are candidates, not expert ground truth or measured outcomes. See the [learning guide](learning/README.md) for checks and explicit exports. **No model weights have been trained.**

## Work on the project

This repository also contains a static directory of marketing skills, built with Astro, TypeScript, and React. The intended public address is **stuff.marketing**; the project has not been published there.

```sh
npm ci
npm run dev
```

Open `http://127.0.0.1:4321`. See the [development guide](docs/development.md) for setup, imports, builds, checks, and source handling; [contributing](CONTRIBUTING.md) for changes; and [design notes](docs/reference-notes.md) for interface decisions.

## License and attribution

The stuff skill package is [MIT licensed](skills/stuff/LICENSE), with [third-party notices](skills/stuff/THIRD_PARTY_NOTICES.md) that must travel with redistributed copies. That license does **not** cover every third-party item in the directory. Check each source's license and notices before reuse.
