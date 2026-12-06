![stuff — Your self-learning marketing engineer.](docs/assets/stuff-header.svg)

# stuff

**Your self-learning marketing engineer.**

Start with your website. Stuff reads its public pages and saves a compact business brief: what you do, who it is for, your offer and published pricing, with sources and room for corrections. Come back in the same browser or copy the context into your next AI conversation. No account, connector or skill installation is needed for this website flow.

The optional complete skill goes further inside a file-capable agent: customer research, positioning, outreach, and learning from supplied results. It uses a separate local client workspace and can use your own Treg connection. Web context and agent memory do not sync automatically.

**v0.6** · 37 selected MIT source skills · 9 methods · 720 local knowledge records · 7 research cards in the paste edition

[Copy the skill](public/stuff.txt) · [Complete package](skills/stuff/) · [Source manifest](data/stuff-sources.json) · [Changelog](CHANGELOG.md)

## Try the website

1. Open the homepage, paste your business URL and choose **Learn my business**.
2. Review the brief and its sources. Use **Add a correction** for anything the website gets wrong or leaves out.
3. Use **Copy context** to bring the saved brief into your AI conversation. **Refresh website** reads the pages again while keeping your corrections.

Your context is stored on the server and restored through an anonymous browser cookie. It is available in the same browser, without an account; it does not follow you to another device. Clearing or losing that cookie loses access to the saved context. **Forget business** removes a saved business.

This version reads up to four public pages. By default it extracts source excerpts; optional server-side Treg synthesis can turn them into a shorter brief. Missing information stays explicit. Linked social profiles are listed, but their posts, customer reviews and outcomes are not researched by this web flow. Website claims are evidence of what the business says, not proof that an audience or offer works.

The website can be run locally with the commands below. The intended address is **stuff.marketing**; it has not been published there.

## Use the skill in your agent

Give a file-capable agent the complete [`skills/stuff/`](skills/stuff/) folder and ask it to read [`SKILL.md`](skills/stuff/SKILL.md). Keep the scripts, references, knowledge and notices together. Use a working project for client memory.

```text
Use stuff to learn my business and remember it for future work.

Client: [stable name]
Website: [URL]
X / LinkedIn: [relevant profile or company URLs]
Goal: [the marketing decision or artifact I need]
Constraints: [time, budget, access, product limitations]
Research budget: [maximum for this task, or use supplied material only]

Use my available Treg connection for relevant research. Save sources,
product facts and corrections in this client's local workspace.
Separate observed facts from hypotheses, then make the useful artifact.
```

Return in another session using the same project and client:

```text
Use stuff for [client]. Load its saved context.
Refresh the relevant sources within my research budget.
Here are the results from our last attempt: [replies or measurements].
Record what the evidence supports and what remains uncertain.
Use that learning to draft the next message or choose the next test.
```

To choose an audience and offer from customer evidence:

```text
Use stuff for [client]. Find real user problems and reviews through Treg,
including alternatives and the job people are trying to do. Open original
sources, check contrary evidence and whether our current product fits.
Choose a specific audience and feasible offer, then make a useful sample.
Save reports separately from hypotheses in this client's memory.
Research budget: [maximum for this task].
```

Useful requests include **Learn my business**, **Find customer problems**, **Refresh my context**, and **Learn from these results**. Small tasks still work: “Remember that we no longer offer onboarding calls, then correct this reply.”

Connect your own Treg account through your compatible host's connector settings using `https://treg.to/mcp/`, or use an already configured local Treg CLI. Select the team that pays for research. The host keeps credentials; Stuff does not use a shared author account. Available data depends on the provider and access: public posts do not expose private messages or customer conversions. [Connected research](skills/stuff/references/connected-research.md).

For text-only use, open [`stuff.txt`](public/stuff.txt), choose **Raw**, and paste it into your conversation. Supply the facts or accessible host tools. Pasting instructions alone does not attach the scripts, connect Treg, create durable memory, or start background monitoring.

## How the agent skill learns

| Input | What changes |
| --- | --- |
| Website or social source | Dated observation with source and content history; unavailable refreshes preserve the last usable snapshot |
| User review or discussion | Attributed report of a job, problem or workaround; independent voices and contrary evidence inform a provisional audience and offer |
| Your correction | Client-specific fact or preference, with the prior revision retained |
| Experiment results | Segment, offer, message version, outcome counts and observation window |
| Evidence-backed lesson | A scoped working hypothesis or supported lesson used by the next task, with limitations and retraction history |

The [memory helper](skills/stuff/scripts/client_memory.py) keeps each client in `.stuff/clients/<client-id>/memory.sqlite3`. It uses Python's standard library, works locally, and makes no network calls. The [Treg response adapter](skills/stuff/scripts/treg_snapshot.py) normalizes supported saved responses before storage. Both are optional tools used by the host agent; the host performs research and reasoning.

**Self-learning means updated client memory and decisions.** It does not mean model-weight training, verified performance improvement, or automatic adoption of every popular post. Public engagement can generate a hypothesis; a customer-outcome lesson needs relevant supplied measurements. The script checks evidence structure, while source interpretation still needs the agent and user.

This agent memory is separate from the website’s saved briefs; copying context is a manual handoff, not automatic sync. Client memory stays outside the shared skill, is Git-ignored by default, and is not automatically exported into training data. Read-only context loading, source-change detection, corrections and retractions are documented in [Client memory](skills/stuff/references/client-memory.md).

## What it can help with

| Work | Useful output |
| --- | --- |
| [Client memory](skills/stuff/references/client-memory.md) | A business brief that persists, evidence changes, remembered corrections and lessons from previous results |
| [Customer evidence](skills/stuff/references/customer-evidence.md) | Inspected user reports, a reason to choose an audience, current-fit checks and an offer tied to an observed problem |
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

**Fictional example:** A founder's pricing page changes from $29 to $49. They correct the preferred voice to short, direct sentences. An outreach export records two interested replies among twenty delivered messages, with no customers yet.

Stuff stores the new published price and voice correction with their history, records the experiment separately from sales, and uses those facts when the founder returns. A viral LinkedIn post may suggest a topic to test; it does not turn the two replies into revenue or erase the founder's product constraints.

A blocked LinkedIn refresh remains an access gap. An incorrect lesson can be retracted. The next draft uses the selected client's current context, with stale or conflicting evidence made visible.

This illustrates the workflow, not measured customer benefit.

## What backs it

The methods adapt **37 selected skills from four revision-pinned MIT repositories**. The complete package includes **720 attributed knowledge records**; the portable edition embeds **seven original research cards**. Sources, dates, limits, hashes, and required notices are preserved. [Inspect the sources](data/stuff-sources.json) or [the corpus manifest](knowledge/stuff/manifest.json).

The v0.3 comparison used three cases and nine first answers. It found **no decisive practical advantage over ordinary AI given the same evidence**. It did identify one support-limit correction relative to v0.2. [Read the protocol, results, and limits](docs/stuff-v03-verification.md).

The v0.4 development check used two fresh fictional tasks: first-customer outreach and reply review. Both conditions met the practical checklist, with no clear advantage established. The new offline helper has 12 tests; it adds repeatable computation without promising better marketing outcomes. [See the first outputs and verification](docs/stuff-v04-verification.md).

The initial v0.5 checks covered client memory, corrections, source refreshes and using saved results in a new session, with 120 passing tests. [Verification and limits](docs/stuff-v05-verification.md).

A follow-up public-business test collected Tally's website, 20 X posts and six LinkedIn posts through Treg, saved evidence-cited client memory and tested its use in a separate chat. It exposed and fixed dropped social publication dates. This tests context continuity, not marketing uplift or superiority over ordinary chat. [Live test and limitations](docs/stuff-live-tally-verification.md).

The v0.6 live test added original reviews and discussions. A fresh agent selected a specific event-enquiry use case, rejected weaker switching claims using contrary evidence, and produced a branching starter with route checks. The strongest matching account was one historical review, so audience validation remains partial. No campaign or customer outcome was measured. [Customer-evidence test](docs/stuff-v06-verification.md).

Without browsing or supplied data, stuff works from your context. It does not gain account access, send campaigns, or verify unavailable results just because you paste it into a chat.

## Separate correction-data pipeline

The repository also contains an offline dataset workflow, distinct from client memory. It starts with six fictional before/after cases: four training candidates, one validation case, and one test case. It records correction reasons and keeps the splits separate. Real work needs permission and review; model-reviewed examples are candidates, not expert ground truth or measured outcomes. See the [learning guide](learning/README.md) for checks and explicit exports. **No model weights have been trained.**

## Work on the project

The Astro, TypeScript and React website starts with **Learn my business** on the homepage. The individual skill library is secondary at `/skills/`; `/setup/` explains the optional complete agent package. The compact interface uses a centered column, source details and corrections that expand when needed.

`npm run build` also creates the deterministic `public/stuff-package.zip`, so complete setup does not require access to this repository. It includes only reviewed skill files and their notices, never local client memory. The paste edition is fetched only when someone clicks Copy Stuff.

```sh
npm ci
npm run dev
```

Open `http://127.0.0.1:4321`. For the production build:

```sh
npm run build
HOST=127.0.0.1 PORT=4321 npm start
```

The website needs a Node server for research and memory. Set `STUFF_DATA_DIR` to a writable persistent directory when deploying; the default is `.stuff/web` in the server’s working directory. A static-only host cannot run this flow. Optional server-side synthesis uses `STUFF_SYNTHESIS=treg-cli` and an authenticated Treg CLI; `STUFF_TREG_BIN` can select its executable. Visitors do not configure Treg.

See the [development guide](docs/development.md) for runtime configuration, persistence, checks, imports, and source handling; [contributing](CONTRIBUTING.md) for changes; and [design notes](docs/reference-notes.md) for interface decisions.

## License and attribution

The stuff skill package is [MIT licensed](skills/stuff/LICENSE), with [third-party notices](skills/stuff/THIRD_PARTY_NOTICES.md) that must travel with redistributed copies. That license does **not** cover every third-party item in the directory. Check each source's license and notices before reuse.
