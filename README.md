![stuff — Marketing work, connected.](docs/assets/stuff-header.svg)

# stuff

**One marketing skill for your AI. From positioning to homepage to outreach.**

Give stuff your product facts, customer evidence, and constraints. It helps choose a direction and carry the same buyer, promise, offer, and next action through the work—so your homepage and first message tell the same story.

Copy it into a conversation with your AI and start with the task you need done. No terminal, upstream signup, or marketing account required.

**v0.3** · 35 selected MIT source skills · 8 methods · 674 local knowledge records · 7 research cards in the paste edition

[Copy the skill](public/stuff.txt) · [Complete package](skills/stuff/) · [Source manifest](data/stuff-sources.json) · [Changelog](CHANGELOG.md)

## Try it

1. Open [stuff.txt](public/stuff.txt), choose **Raw**, and copy the entire file.
2. Paste it into a new conversation with your AI.
3. Add your brief. Start with this:

```text
Use stuff to connect my positioning, homepage, and first outreach message.

Product: [what it actually does, and what it cannot do]
Customer: [who it is for and the situation they are in]
Current alternative: [what they do today]
Evidence: [customer words, observations, or results I can support]
Offer: [price, trial, and the action I want someone to take]
Constraints: [time, budget, access, and anything I cannot promise]

Choose one direction and explain the tradeoff. Then write a homepage
headline, supporting copy, CTA, and a first outreach message with a
small useful example. Label assumptions and keep every claim within
the facts. Finish with the smallest useful test.
```

Small tasks work too: “Rewrite this headline without promising automatic reporting.”

For a file-capable agent, copy the complete [`skills/stuff/`](skills/stuff/) folder and have it read [`SKILL.md`](skills/stuff/SKILL.md). Keep the references, knowledge, license, and notices together. The package includes local search; the paste edition contains its seven selected cards. Both depend on your AI host's available tools and context capacity.

## What it can help with

| Work | Useful output |
| --- | --- |
| [Positioning and research](skills/stuff/references/context-and-strategy.md) | A buyer, current alternative, supported promise, and clear tradeoff |
| [Copy and conversion](skills/stuff/references/writing-and-conversion.md) | Homepage sections, landing pages, and focused edits |
| [Content and search](skills/stuff/references/content-and-search.md) | Content briefs, SEO recommendations, and AI-search hypotheses |
| [Voice](skills/stuff/references/voice.md) | Voice guidance applied to actual copy |
| [Acquisition](skills/stuff/references/acquisition.md) | Prospecting plans, outreach drafts, and creative concepts |
| [Lifecycle and growth](skills/stuff/references/lifecycle-and-growth.md) | Launch, onboarding, email, and retention work |
| [Measurement](skills/stuff/references/measurement-and-experiments.md) | Defined metrics, experiment plans, and qualified conclusions |
| [Paid audits](skills/stuff/references/paid-audits.md) | Analysis of supplied Google or Meta exports |

The core [connected workflow](skills/stuff/references/positioning-to-outreach.md) passes decisions between these tasks. It asks for a usable artifact and a feasible next step, including when the honest finding is that the product lacks a clear advantage.

## A small example

**Fictional input:** YardNote turns pasted job notes into draft customer updates for solo landscapers who currently write each message from scratch. It costs $9/month. The landscaper reviews and sends each update; there is no automatic delivery. Example note: “Front hedge trimmed. Clippings bagged by gate.”

An illustrative connected result:

- **Positioning:** Customer-update drafting for solo landscapers who currently write each message from scratch.
- **Homepage:** “Job finished. Customer update drafted.” Turn your job notes into a clear message. Review it, then send it yourself. **CTA:** “Draft an update.”
- **Outreach:** “I’m building YardNote for solo landscapers. It turns ‘Front hedge trimmed. Clippings bagged by gate’ into ‘Your front hedge is trimmed, and the clippings are bagged by the gate.’ You review and send it yourself. Would that be useful after your next job?”

The same product limit survives all three artifacts. This example illustrates the workflow; it is not customer evidence or a measured result.

## What backs it

The methods adapt **35 selected skills from four revision-pinned MIT repositories**. The complete package includes **674 attributed knowledge records**; the portable edition embeds **seven original research cards**. Sources, dates, limits, hashes, and required notices are preserved. [Inspect the sources](data/stuff-sources.json) or [the corpus manifest](knowledge/stuff/manifest.json).

The latest comparison used three cases and nine first answers. It found **no decisive practical advantage over ordinary AI given the same evidence**. It did identify one support-limit correction relative to v0.2. [Read the protocol, results, and limits](docs/stuff-v03-verification.md).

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
