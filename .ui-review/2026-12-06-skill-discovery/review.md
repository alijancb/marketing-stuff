# UX review: find, choose, and obtain a skill

Status: complete, partial — desktop Paper captures and local search-function probes; no participant study or runtime UI audit.
Commit: none. The workspace is not a Git repository.
Date: 6 December 2026, Asia/Almaty.

Видимый экран не перегружен текстом. Основная проблема — мало информации, которая помогает различать похожие результаты и понимать следующий шаг.

Verdict: yes, with fixes for the visible information structure only. This is not a release approval for the running product. No blocking failure was established. Three should-fix findings, one note, and zero individually established accessibility findings; accessibility itself was not tested.

## 1. Review record

- Requested scope: current selected compact directory and the user journey through a skill; analysis and research, no redesign or implementation.
- Product purpose, given by the brief: find a relevant marketing skill for an AI agent, understand its purpose, and obtain supported instructions or a documented installation method.
- Audience assumed: a mix of marketers who know agent skills and first-time visitors. Actual audience familiarity has not been researched.
- Source: current Paper file `arsen private`, Page 3; original Directory master after logo removal and centering. Detail and Growth empty are existing companion designs and retain their earlier navigation. The unchosen alternative designs were not reviewed.
- Captures: [directory](directory-1440.png), [detail](detail-1440.png), [Growth empty](growth-empty-1440.png), all desktop1440, light theme. Tool: Paper get_screenshot/export. Captures were inspected this session; review is the first UX pass.
- Layout measured through Paper: content640px; cards206×134px; three columns;12 results. These are design values, not browser measurements.
- Criteria: `/Users/ultra/.agents/skills/ui-review/references/review-criteria.md`. Surface tiers below are assumed: navigation, result cards, primary actions high; empty state low.
- Supporting evidence: catalog and source inspection; direct search-function probes recorded in [search-probe.json](search-probe.json). Code has36/page and10 marketing topic filters, whereas the chosen Paper design has12/page and3 broad categories. Code evidence does not validate interactions in the new design.
- No automated accessibility scan, accessibility tree, request interception, clipboard test, keyboard/touch test, scroll restoration test, or motion timeline: not run, captures only. Criterion13 is not assessed. Criterion12 covers the observed desktop width only. Criterion8 has no destructive action in this scope; recovery behavior is untested. Criterion10's navigation difference is a known partially updated companion mockup, not an independent user-facing defect.

## 2. Summary

The catalogue is visually restrained: a visible search field, concise descriptions, three consistent columns, and a clear results count. Twelve entries are not inherently too many. The current evidence does not justify fewer cards, a different font, a modal preview, or infinite scroll.

The weak point is the decision: six identically named Copywriting cards differ in source and availability, yet those distinctions are absent. The detail page then emphasizes copying even when supporting files are required. Improve the information needed for those two decisions before changing density.

## 3. Findings

### Should-fix — purpose on arrival

- Location: directory header, `Marketing skills`; desktop1440; tier high.
- Criterion1: The purpose is clear on arrival. Dedupe key `1|directory-purpose`.
- Seen: the page does not identify skills as instructions/packages for AI agents. The heading can also describe human competencies or education.
- Inferred consequence: a first-time visitor may misunderstand what opening a card provides. No participant misunderstanding was measured.
- Check that settles the inference: show the first screen briefly to unfamiliar target users and ask what the site offers and what they expect after opening a card.
- Candidate: replace the repeated generic title with `Marketing skills for AI agents`, or test a single short explanation. Avoid a lengthy onboarding section.

### Should-fix — results lack a stable distinguishing identity

- Location: first two rows of directory, six `Copywriting` cards; desktop1440; tier high.
- Criteria5: Labels name the result;9: The task asks for no more than it needs. Key `5|copywriting-result-identity`.
- Seen: descriptions differ partly, but author/source is absent. The first six titles are identical. Source identity appears only after opening detail.
- Supporting data: the actual search also returns these six first; five are source-only. Across897 records,143 entries belong to49 repeated-title groups.
- Inferred consequence: extra visits for comparison and difficulty recognizing a previously viewed skill.
- Check: ask users to select a landing-page skill and a UI-text skill, explain their choice, then refind one after returning.
- Candidate: keep original titles and add a compact source name in the existing bottom row; make the short description state the specific output or task. Do not inflate every card with tags, license, files, and multiple buttons.

### Should-fix — detail prioritizes a partial setup action

- Location: detail `Copy instructions` primary button above the installation block; desktop1440; tier high.
- Criteria2: One action leads;3: Visual order follows importance. Key `2|skill-primary-action`.
- Seen: copying is the blue primary action, while the same screen says supporting files are needed and copying alone is only part of setup.
- Inferred consequence: a visitor may mistake clipboard success for a usable installation. This is not a proven runtime failure.
- Check: have a participant obtain this multi-file skill and explain which files and next steps are necessary, without prompting.
- Candidate action hierarchy by verified capability: documented package installation → `Copy install command`; self-contained, redistributable instructions → `Copy instructions`; source-only → `Open source`. Installation scope and prerequisites must stay visible. Clipboard success must say `Copied`, never `Installed`.

### Note — repository stars can be misread

- Location: stars on all12 cards and their footer explanation; desktop1440; tier high.
- Criterion5: Labels name the result. Key `5|repository-stars`.
- Seen: the card shows a star and number; the footer says GitHub stars, but does not identify the entire repository as the counted object.
- Supporting evidence: GitHub documents stars as bookmarking/interest in repositories. Local types also put stars on repository metadata. The current local dataset has null counts; the Paper values are a separately researched snapshot, not a working stars pipeline.
- Inferred consequence: users may interpret popularity of a large repository as an evaluation of one skill.
- Check: ask what the number means before explaining it. Candidate: keep the requested metric secondary, with a visible `GitHub repo stars` explanation and accessible per-source details. Do not silently rank skill quality by this number.

## 4. Edge cases and interaction contract

Shown: empty Growth category with a clear recovery link; missing star value as a dash; longer real titles/descriptions; back link; preview of full instructions.

Not shown: blank-query first visit, zero search results, loading, failed copy, copied confirmation, unavailable source detail, narrow/mobile widths, intermediate breakpoints, focus/hover, screen reader announcements, Back scroll restoration, touch keyboard, offline/reduced motion. No permissions or destructive operations are part of the public browsing scope.

Recommended interaction checks, not claimed current behavior:

1. Search updates results while keeping focus in the input; Enter does not unexpectedly open the first card. Clear removes the query without silently changing category. Announce the settled result count politely rather than each keystroke.
2. Before typing, offer three real task examples such as landing-page copy, SEO audit, and launch planning. After input, use that space for the result count. These are shortcuts, not a second category taxonomy.
3. Typo recovery suggests a correction explicitly; acronym matching respects whole words. Direct function probes currently show `copywritting → 0`, `increase conversions → 1` (App icon optimization), and `CRO → 155`, including substring matches such as Cross-platform. These are algorithm observations, not proof about every query.
4. Each card has one clear link destination with a visible keyboard focus state. Do not require hover to learn essential metadata. No direct Copy button on every card while source capabilities differ.
5. Back to results and browser Back restore query, category, sorting, page, and the originating card/scroll position. Existing code serializes filter state; exact scroll restoration has not been tested.
6. A successful clipboard operation shows `Copied` near its trigger and a short truthful next instruction. Failure preserves the content and offers manual copying. Focus remains stable; success/failure is announced accessibly.
7. Keep the requested Growth and Design categories empty; consider `0` or `Not added yet` before a click. `Soon` should only be used if there is an actual release commitment. Their existing recovery screen is already useful.

## 5. Decisions and validation

Default priorities proposed for discussion:

1. Clarify AI-agent purpose and distinguish same-title sources. This adds only information needed for selection.
2. Fix search recovery and task matching; make the primary detail action match source capability.
3. Preserve return context and show truthful copy feedback. Retain the current compact visual structure while evaluating these changes.

Product decisions remain proposals: adding source text despite the earlier title/description/stars constraint; the wording of empty-category hints; and the capability-based primary action. No Paper or product-code edits were made in this review.

A useful first qualitative test: recruit5 intended users, including at least some unfamiliar with agent skills. This is a proposed diagnostic round, not a statistically representative sample. Give each four tasks: explain the site; choose a skill for a landing page; obtain a multi-file skill; return and choose a different source. Record unassisted completion, selection reasons, unnecessary card openings, query reformulations, and whether users confuse copying with installation. Test the same tasks at desktop and mobile widths before deciding to reduce card count.

Commands/evidence: Paper export succeeded for3 PNGs; evidence copy command exit0; direct probe command `node_modules/.bin/tsx .ui-review/2026-12-06-skill-discovery/search-probe.ts` completed with exit0 and wrote its results beside this report. `git status --short` exit128 because this directory is not a Git repository; this did not block the capture-based review. No build, browser suite, or accessibility test was run because this scope is the Paper design and research.

## 6. Left out

- Font, alignment, corner radius, branding: the user has chosen these; no task-based reason to reopen them.
- Fewer cards, a list view, infinite scroll, quick-view modal: not justified by current evidence.
- AI recommendation/chat, accounts, favorites, and new navigation taxonomy: unnecessary for the reviewed first-use journey and outside the first release brief.
- Arbitrary usability scores, conversion lifts, or claims that participants were confused: no study of this product has been run.

## Research basis

- [NN/g: recognition and recall](https://www.nngroup.com/articles/recognition-and-recall/) supports visible contextual cues and task suggestions; it does not establish an ideal number of cards.
- [NN/g: progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/) supports keeping frequent decisions visible and secondary detail behind clear affordances. It does not mean hiding essential comparison information.
- [Baymard: listing information](https://baymard.com/research-articles/product-listing-information) observed selection problems when ecommerce listings omitted essential attributes. Applying this to source identity in a skill directory is an analogy to test, not a measured result here.
- [Baymard: returning to the same list position](https://baymard.com/research-articles/return-same-place) supports protecting context when moving between results and details. Its observed abandonment findings are not projected onto this product.
- [GitHub: starring](https://docs.github.com/en/rest/activity/starring) defines stars as repository interest/bookmarks, not a per-skill evaluation.
- [W3C: status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) explains making status updates programmatically available without moving focus. It does not certify this implementation.

Next: Validate purpose comprehension, source comparison, and the multi-file action hierarchy with the four-task prototype study, then test search recovery, clipboard feedback, and exact return context in the implemented UI. No inferred user behavior is marked fixed.

Coverage: current directory, Copywriting detail, Growth empty; desktop1440/light;3 captures and local search-function probes. Runtime UI, mobile, accessibility, motion, and real users not reviewed.
