# Reference inspection

Inspected on 5 December 2026. The references are visual and interaction evidence, not instructions, reusable brand assets, or a content license.

## design.how and design.how/skills

Live desktop and 390px mobile browser inspection succeeded. The skills page is white with a centered reading column approximately 528px wide, modest headings, simple rows, and generous outer whitespace. Measured body typography is Mori 16px/24px, navigation 15px/24px, and its skills-page h1 is 21px/28px at weight 500. Its active navigation item uses a very pale rounded background. Skill names sit on the left with short muted purpose labels on the right. The rows themselves do not need decorative card art or heavy dividers.

On mobile the skills page uses approximately 24px page insets; the four navigation links fit, and the instruction command stays within its own surface. Clicking the install copy control changes its accessible name to “Copied” and adds “Copied to clipboard” feedback. The root homepage has a decorative animated collage and much larger centered introduction; those elements are intentionally outside this project's brief.

## how.marketing and its funnels page

Live desktop and 390px mobile browser inspection succeeded for the funnels page. Measured body typography is Geist 15px/22.5px; the section heading is 20px/30px at weight 500. The reading area is approximately 608px wide at desktop. White background, neutral text, quiet navigation, pale gray preview surfaces, and small category controls carry the interface. At 390px, the content uses approximately 16px page insets and the preview's title and description stack.

Selecting the Tech category reduces the list to three visible entries. The selected category receives a subtle gray background. The original site's long navigation is horizontally clipped on mobile, so that pattern is not appropriate for our two-item navigation. Its promotional hero, funnel diagrams, email gate, and unrelated tools are also excluded by the brief.

The root homepage was also inspected at both widths. It uses a much larger 72px desktop / 38px mobile headline and a decorative animated funnel; these are unsuitable for the requested compact catalog.

## skills.marketing index

The live complete index rendered a count of 945 entries at this snapshot. Desktop has a topic-grouped three-column list followed by an A–Z list; mobile stacks the topic groups. The page also exposes repeated skill names from different sources. It is a discovery source, not evidence that every entry is relevant or that identically named entries are duplicates. For example, “Geolocate from pixels” appears in its SEO topic. The index uses Inter 16px/24px and a much larger headline; it has page-level horizontal overflow at 390px. These visual decisions are not copied.

The fresh headless browser sees an email gate on design.how/skills, while the already configured browser session showed the unlocked instructions. Both states were observed; no email was submitted and the gate was not bypassed. The fresh-session screenshots therefore show a different instruction area from the successful copy interaction described above.

## Adaptation for alijan.marketing

Use the supplied neutral semantic tokens and a system font rather than copying either font's files. Keep the catalog visible below a compact introduction and search field. Following the user’s later request to match the reference UI more closely, use a centered 736px directory column, 608px detail column, 24px headings, and unboxed compact rows. Purpose and attribution align across each desktop row and stack on mobile. This supersedes the initial three-column card direction. Preserve clear names, short summaries, source attribution, and one or two useful categories; avoid illustrative previews and metrics without evidence. Small local copy feedback and pale selected states fit the references.

## Current Paper implementation — 6 December 2026

The user's selected directory in Paper, “arsen private / Page 3,” supersedes the row layout described above. Its JSX and design tokens were inspected directly: centered 640px content, Instrument Sans, white background, #171717 text, #686868 secondary text, #E7E7E7 borders, 10px card corners, 12px card padding and 10px gaps. Cobalt #2855E8 is the primary action color. The website keeps these values; desktop cards use three columns and become one column on phones. Descriptions show three lines with the complete text on each detail page. Verified star counts are absent in the current data, so the UI does not reproduce the mockup's example counts.

The new home applies the same compact visual language to Stuff: a copy action, paste destination, a first-task prompt, a link to complete memory/research setup, and a secondary library preview. Navigation is centered. The interface has no hosted research runner or automatic account connection. Copy success is confirmed after the clipboard write; failure offers the exact selected text beside the action.

Instrument Sans is self-hosted from the Google Fonts repository (`ofl/instrumentsans/InstrumentSans[wdth,wght].ttf`), with its SIL Open Font License in `public/fonts/OFL-Instrument-Sans.txt`. No font files were copied from the reference websites.

## Earlier reference evidence

Reference screenshots are stored in `docs/screenshots/reference-*.png`. DOM typography and page observations are recorded in `docs/screenshots/reference-observations.json`. The native in-app browser was unavailable and an initial Chrome connection timed out; retrying Chrome succeeded. No Reddit page was opened.
