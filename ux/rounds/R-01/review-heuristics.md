# R-01 heuristic review: the tutorial site

9 pass, 5 partial, 2 fail

Inputs: `report.md`, `round.json`, the 150 viewport shots (15 pages x 5 viewports x 2 themes) and
the 60 full-page shots in `shots/full/`. Extra shots: `shots/review-index-hscroll-1280.png`,
`shots/review-cut-390.png`, `shots/review-how-publish-twice.png` (crops of the full-page shots).
Paths below are relative to this round dir.

## 1. Heuristics

| # | heuristic | verdict | evidence |
|---|---|---|---|
| 1 | One next thing | pass | `shots/index--1280x800--light.png`: one filled "Start reading" beside an outlined "Chapters". Every chapter but the last ends on Previous and Next cards (`shots/full/a-first-system--1280x800--light.png`, bottom). |
| 2 | State in words | pass | `shots/a-first-system--1280x800--light.png`: eyebrow "PART II · WRITE", current chapter bold with a bar, "Write" underlined in the header. Runner rows say "passes on the command line" (`shots/run-it-in-your-browser--1280x800--light.png`). State graphs say "holds as expected" / "violated as expected" beside the colour (`shots/full/the-state-space--390x844--light.png`). Releases say MAJOR / MINOR. |
| 3 | Nothing required hidden | fail | Start page wider than the viewport in all 10 runs (`shots/review-index-hscroll-1280.png`, `report.md`:78-213). Code lines and table columns cut with no cue (`shots/review-cut-390.png`, `shots/deploy-a-web-service--1280x800--light.png`). Sidebar item 14 cut at 1280x800 (`shots/a-first-system--1280x800--light.png`). The "…" on start-page card summaries cuts only a teaser of each chapter's lead; not counted. |
| 4 | Stable layout | pass | CLS 0 in all 150 runs (`report.md`:16). Measured at load only. |
| 5 | Provenance of every value | pass | Footer on every page: "Written in content/<page>.md sha256 … Produced by tutorial/Production" (`shots/full/a-first-system--1280x800--light.png`). Runner: "Runs in this page, on the interpreter compiled to WebAssembly", rows "passes on the command line". Graphs: "check-model library/Shelf built this graph" (`shots/full/the-state-space--390x844--light.png`). Releases: "Computed by entaxis-systems 0.3.0 (commit …)" (`shots/full/what-changed--1280x800--light.png`). |
| 6 | Errors cheap (fix in at most 2 actions) | pass | Wrong chapter: any other is one click in the desktop sidebar (`shots/a-first-system--1280x800--light.png`), two below 1024 px ("Chapters", then the chapter; `shots/a-first-system--390x844--light.png`). Runner: "Start again" resets in one action (`shots/full/run-it-in-your-browser--390x844--light.png`). |
| 7 | Words the user can say | pass | Controls are plain words: "Start reading", "Chapters", "Previous", "Next", "Run them in this page", "Start again", "check-out", "check-in" (`shots/full/run-it-in-your-browser--1280x800--dark.png`). Header part names match the sidebar part headings. |
| 8 | The reader's time respected | partial | Good: "3 min read · 535 words" under every title, read time on every start-page card. Costs: the same 55-line `publish()` shown twice on how-this-site-is-made (`shots/review-how-publish-twice.png`), whose "6 min read" counts prose only on a page 19 screens tall at 1280x800 (`round.json` page_height 15415). No copy control on any code block in any shot (`shots/a-first-system--1280x800--light.png`). |
| 9 | Keyboard and pointer parity | fail | axe `scrollable-region-focusable`: 38 gating runs, 155 nodes; scrolling code blocks and tables take no focus (`report.md`:241-284). axe `aria-hidden-focus`: 30 runs, 128 nodes; hidden heading anchors in the tab order (`report.md`:241-270). Gate 5 fails on 44 of the 45 runs axe checked (all but entaxis-and-lean at 390x844, `report.md`:105). |
| 10 | Recognition over recall | pass | Desktop sidebar lists all 14 chapters by number and title, by part, on every chapter page; "On this page" lists the sections at 1280 and 1440 (`shots/deploy-a-web-service--1280x800--light.png`). Start page cards show number, title, summary, read time (`shots/full/index--1280x800--light.png`). Cross-links name the chapter ("A first system"). |
| 11 | Calm by default | pass | No banner, modal, toast or alert in any of the 210 shots. Admonitions (TIP, NOTE, IMPORTANT, WARNING) sit where the text needs them; "LIVE" labels the runner. Motion cannot be seen in still shots (see § 4). |
| 12 | One state vocabulary | pass | "Understand / Write / Check / Use" is the same in header, sidebar and eyebrow ("PART IV · USE") on every page. Runner and graphs share "passes", "holds", "violated", "refused". Small drift, not filed: JSON output is labelled "TEXT" (`shots/full/the-state-space--390x844--light.png`, "Part of its answer") while YAML is labelled "YAML". |
| 13 | A wrong cue recovered in one action (navigation, search) | partial | Desktop: one click from the sidebar. At 768x1024 and 390x844 the header drops the part links and the chapter list sits in the "Chapters" box at the page top (`shots/a-first-system--768x1024--dark.png`): two actions plus the way back to the top. No search on any page at any size. |
| 14 | Unmistakable end state | partial | Chapters end on Previous / Next. The last chapter ends on Previous only, with no sign the path is over and no way back to the chapters but the logo (`shots/full/what-changed--1280x800--light.png`). The runner's state after "Run them in this page" is in no shot. |
| 15 | Readable in every theme; key data at 14 px or more | partial | Light and dark read cleanly in every shot; axe found no contrast violation in either theme at 1280x800. But text under 14 px in 150 of 150 runs (`report.md`:13): code at 13.76 px (`report.md`:231), the release page's "Computed by" line near the 10.46 px minimum (`report.md`:82). |
| 16 | Focus follows the work (navigation) | partial | The current chapter is marked in the sidebar and the header. At 1024x768 on chapter 14 the marked item lies below the sidebar's own fold (`shots/what-changed--1024x768--light.png`); at 1280x800 item 14 is cut in half on every chapter (`shots/a-first-system--1280x800--light.png`). |

## 2. Findings filed

| id | title | severity | class | sessions (runs) | cost |
|---|---|---|---|---|---|
| UXF-001 | Scrolling code blocks and tables cannot be reached by keyboard | S1 | affordance | 12/15 pages at 1280x800, both themes; 14/15 at 390x844 light | not given |
| UXF-002 | The start page scrolls sideways at every viewport | S2 | layout | index, 10/10 | not given |
| UXF-003 | Code lines and table columns are cut at the block edge, with no sign that the block scrolls | S2 | layout | 12/15 pages at 1280x800, 14/15 at 390x844, both themes | not given |
| UXF-004 | Heading anchor links are hidden from screen readers yet take keyboard focus | S2 | affordance | 15/15 pages at 1280x800, both themes | not given |
| UXF-005 | Code, the tutorial's key data, renders at 13.76 px; provenance and labels go down to 10.46 px | S3 | layout | 150/150 | not given |
| UXF-006 | How this tutorial is made shows the same 55-line publish() operation twice | S3 | noise | how-this-site-is-made, 10/10 | not given |
| UXF-007 | No code block offers a copy control; commands are selected by hand, across clipped lines | S3 | affordance | 14/15 pages, all runs | not given |
| UXF-008 | Below 1024 px the part links leave the header and the chapter list hides in a box at the page top; no search at any size | S3 | affordance | 14 chapters at 768x1024 and 390x844 (56); search absent in 150/150 | not given |
| UXF-009 | The sidebar's current chapter can sit out of view, and its last item is cut in half at 1280x800 | S3 | layout | what-changed at 1024x768 (2); 14 chapters at 1280x800 (28) | not given |
| UXF-010 | The last chapter ends on Previous only: nothing says the tutorial is finished or leads back to the chapters | S3 | cue | what-changed, 10/10 | not given |

Cost: not given on any finding. This repository gives no effort-size estimates; the S/M/L cost the
triage formula needs is set in triage.md. "Sessions" are page runs: this round had no sessions.

## 3. Decision

No decision this round: the round dir holds no measurements of an A and a B.

Decision: no view, no design decision is open in R-01 and there are no A and B measurements to compare.

## 4. Not observed

This round had no recordings, no scenario cards, no survey and no operator notes; every verdict
above rests on `report.md`, `round.json` and the still shots. No heuristic is without evidence, but
these parts of them are:

- 4 Stable layout and 11 Calm: anything that moves after load. The runner says "A value that
  changed flashes"; no shot shows it. Next round: a recording of the runner ("Run them in this page",
  four check-outs, "Start again") at 1280x800 and 390x844 in both themes.
- 13 and 16 on scroll: whether the header and the sidebar stay in view mid-page, and whether
  "On this page" marks the current section. Full-page shots keep sticky elements at the top. Next
  round: one viewport shot scrolled to mid-page per gating viewport.
- 14 for the runner: its end state after a run. Next round: the same runner recording.
- 9 by hand: the tab order and focus ring. Next round: a recorded Tab walk of one chapter.
- 15 in dark at 390x844 and at the three measured-only viewports: axe did not run there
  (`report.md`:115-219, "–"). Next round: axe in every run.
- 13 with a reader's task: no screen-only user ran. Next round: scripted tasks such as "find the
  command that searches the state space" and "copy the command that runs the scenarios".
