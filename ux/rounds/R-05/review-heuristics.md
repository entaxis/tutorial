# R-05 heuristic review: the tutorial site, v0.4.0 with the R-04 changes (A) and B

2 pass, 14 partial, 0 fail (A, `site/`); B (`build/site-b-r04/`): 3 pass, 13 partial, 0 fail

Inputs: `before/` (A) and `before-b/` (B): `report.md`, `round.json`, `screen-user.log` and
`screen-user.json`; the 150 viewport shots of A, each looked at on a per-page contact sheet of its
10 frames (5 viewports, light and dark); the shots of B that differ from A's (every full-page shot
at 390x844, and `index--390x844--*`; all others are byte-identical, and `diff -rq site
build/site-b-r04` shows only `style.css`, the 4 lines of `R-04/decision-b.css`). Probes in
Chromium's headless shell (file:// pages, the round's Playwright, no reduced-motion preference
unless named), saved as `shots/review-*.png`: the Menu opened mid-page at 390, search (results, a
question, no match, a hit, Back, typing mid-page), Copy, "On this page" mid-page at three widths,
the runner (run, a scenario opened, two steps) at 1280, 768 and 390, "Play the counterexample",
running animations at load on 15 pages, Tab and Shift+Tab walks on three pages at two widths on A
and B, arrow keys in a code block, and on A and B every code block at 390x844 measured for text
past its box, soft wraps and page height. No recordings, scenario cards, survey or operator notes
exist in this round. Paths are relative to this round dir; `site/` is A's source.

## 1. Heuristics (A)

| # | heuristic | verdict | evidence |
|---|---|---|---|
| 1 | One next thing | pass | One "Start reading" before the chapters at every width (`before/shots/index--1280x800--light.png`, `before/shots/index--390x844--light.png`). Chapters end on Previous and Next; screen-only user next-chapter 1 of 1 pointer action (`before/screen-user.log`:17). The last chapter's end is judged under 14. |
| 2 | State in words | partial | New since R-04: mid-page the section in view is marked in words, bold with a bar, in "On this page", the side column and the Menu (`shots/review-mid--1280x800--light.png`, `shots/review-mid--1024x768--dark.png`, `shots/review-menu-mid--390x844--light.png`). Search: "4 sections match", "12 sections match, showing the first 10", "No section matches" (`shots/review-search-results--1280x800--light.png`, `shots/review-search-question--1280x800--light.png`, `shots/review-search-none--1280x800--light.png`). Gaps, all open: opening a scenario replaces "3 / 3 same as the command line · 744 ms" with "Interpreter ready · 6.4 MB · in a worker" (`shots/review-runner-scenario-open--1280x800--light.png`; UXF-041); the scenario names carry no `aria-expanded` when open (UXF-027); "Play the counterexample step by step" names no step while the edges pulse (`shots/review-graph-play-c--1280x800--light.png`; UXF-044). |
| 3 | Nothing required hidden | partial | At 390x844, 65 of 69 code blocks scroll sideways (`before/report.md`:23) and 522 of about 1100 code lines run past the box, behind the edge cue: the first code a reader meets cuts "refused when none is" and `params.copi…`, so the refusal `none-left` is out of view (`before/shots/index--390x844--light.png`); the Dockerfile's ENTRYPOINT runs 1678 px past its box (`shots/review-a-dockerfile-view--390x844--light.png`; UXF-048). The open Menu holds 1179 px in 781 px, chapters 08 to 14 below its edge with no cue (`shots/review-menu-mid--390x844--light.png`; UXF-051). After a run at 390 the result covers the scenario names (`shots/review-runner-ran--390x844--dark.png`; UXF-039). The release list stops at v0.2.0 though `records/releases/` holds v0.3.0 and v0.4.0 (`before/shots/full/what-changed--1280x800--light.png`; UXF-040). |
| 4 | Stable layout | partial | CLS 0 in 150 of 150 runs (`before/report.md`:21), at load. Mid-page, each character typed into the search scrolls the page up 68 px at 1280 and 100 px at 390; Escape from the Menu scrolls it 451 px at 390, 541 px at 768 (`shots/review-search-jump-1-reading--1280x800--light.png` then `shots/review-search-jump-2-typed--1280x800--light.png`; `shots/review-menu-jump-1-reading--390x844--light.png` then `shots/review-menu-jump-2-after-escape--390x844--light.png`; UXF-052, new). After Run at 390 each row grows from one line to four or five (UXF-039). |
| 5 | Provenance of every value | partial | Footer on every page: "Written in content/what-changed.md sha256 4399b547a6f6 · Produced by tutorial/Production" (`before/shots/full/what-changed--1280x800--light.png`, bottom). Runner rows "passes on the command line", then "passed · same as the command line" (`shots/review-runner-ran--768x1024--light.png`). Graphs: "library/Branch with keep = 0, 12 states, 27 moves between them" (`shots/review-mid--1280x800--light.png`). Copy copies the true text (clipboard read back after Copy at 1280 and 390). But the page of the tutorial's releases ends at v0.2.0 on a v0.4.0 site and no page names the release a reader is on (UXF-040). |
| 6 | Errors cheap (a fix in at most 2 actions) | partial | Wrong chapter: one click in the side column at 1024 and up, Menu then the chapter at 390 (`shots/review-menu-mid--390x844--light.png`). Runner: "Start again", one action (`shots/review-runner-steps--1280x800--light.png`). A wrong search hit: Back brings the query back with the results closed and the focus on the page, so the next hit takes 3 actions (`shots/review-search-back--1280x800--light.png`; UXF-054, new); mid-page, Back lands 816 px (1280) or 1200 px (390) above the place the search started (UXF-052). |
| 7 | Words the user can say | partial | Controls are plain words: "Start reading", "Search", "Menu", "Copy", "Run them in this page", "Start again", "Previous", "Next". "derive-suite" finds its section first (`shots/review-search-results--1280x800--light.png`). A question does not: "what is a scenario" puts "What entaxis does instead" (Entaxis and Lean) first, and the first section of Scenarios and tests comes fourth (`shots/review-search-question--1280x800--light.png`; UXF-043). |
| 8 | The reader's time respected | partial | "4 min read · 756 words" under every title. how-this-site-is-made is 16906 px at 1280 (`before/report.md`:22; UXF-017). With no reduced motion a search hit sweeps 4976 px and stands still after about 1.2 s (probe samples 0, 466, 3170, 4545, 4934, 4976 px at 0.25 to 1.27 s; `shots/review-search-landed--1280x800--light.png` at rest; UXF-042). By keyboard, 49 Tab presses from a-first-system's top to Next at 1280 (`before/screen-user.log`:18). At 390 a reader of a cut code line swipes sideways inside the block: up to 1678 px, about six block widths (UXF-048). |
| 9 | Keyboard and pointer parity | partial | Keyboard: Tab walks of 90 stops (a-first-system 1280 light), 60 (390 dark), 45 (run-it-in-your-browser 1280 dark), 50 (the-state-space 390 light), then 25 Shift+Tab each: no stop under the bar, a ring on every stop; code blocks and graph canvases take focus; ten ArrowRight presses scroll the Dockerfile block 400 of 1678 px (`shots/review-a-dockerfile-keyboard--390x844--light.png`). Screen-only user 48 of 48, 24 by keyboard, `hidden_focus` 0 (`before/screen-user.log`:49). Pointer short of it: at 390 after a run a click at a scenario name's centre hits "passed · same as the command line", which takes the event; Enter on the focused name opens it (`shots/review-runner-ran--390x844--light.png`; UXF-039). |
| 10 | Recognition over recall | partial | The side column and the Menu list the 14 chapters by number and title under their parts, and the current chapter's sections (`shots/review-mid-menu--390x844--light.png`); search hits show heading and chapter (`shots/review-search-results--390x844--dark.png`); cards show number, title, summary and read time (`before/shots/index--1280x800--light.png`). Short of a pass at 390: a code line wider than its block is read in pieces, its start scrolled out of view while its end is read; 522 lines on 14 pages, 36 characters a view, the Dockerfile's entry point 236 characters (`shots/review-a-dockerfile-view--390x844--light.png`, `shots/review-a-code-world-yaml--390x844--light.png`; UXF-048). |
| 11 | Calm by default | pass | No banner, modal, toast or alert in the 150 shots. With no reduced-motion preference, 0 animations run at load on 15 of 15 pages. The graph moves only while "Play the counterexample" is ticked, and 0 animations run once it is unticked (`shots/review-graph-play-a--1280x800--light.png` to `-d-`). "Copied" stands beside the button and is gone 3 s later (`shots/review-copy--1280x800--light.png`). |
| 12 | One state vocabulary | partial | Part names match in bar, side column, Menu and eyebrow ("PART III · CHECK", `before/shots/the-state-space--1280x800--light.png`); the section mark looks the same in the three lists (`shots/review-mid--1280x800--light.png`, `shots/review-mid-menu--390x844--light.png`). Each runner row says both "passes on the command line" and "passed · same as the command line" (`shots/review-runner-ran--768x1024--light.png`). Teal marks both lend-north and the start state (`shots/review-mid--1280x800--light.png`; UXF-015). |
| 13 | A wrong cue recovered in one action (navigation, search) | partial | The bar with search stays in view mid-page at every width, Menu below 1024 px (`shots/review-mid--390x844--light.png`); Escape closes the results or the Menu in one action. But the action moves the page: after Escape the section marked is "The shelf", not "Operations and refusals" where the reader was (UXF-052). A question in the search opens the wrong section on Enter (UXF-043); a wrong hit costs 3 actions to undo (UXF-054). |
| 14 | Unmistakable end state | partial | Copy: "Copied" beside the button at 1280 and 390 (`shots/review-copy--1280x800--light.png`, `shots/review-copy--390x844--dark.png`). Runner: "3 / 3 same as the command line · 744 ms", lost when a scenario is opened or a step taken (`shots/review-runner-steps--768x1024--light.png`; UXF-041). The last chapter ends on "Previous: How this tutorial is made" only; nothing says the tutorial ends (`before/shots/full/what-changed--1280x800--light.png`, bottom; UXF-010). |
| 15 | Readable in every theme; key data at 14 px or more | partial | `min_font_px` 14, `small_text_runs` 0 and axe 0 serious or critical in 150 runs (`before/report.md`:18-20). Code panels now stand out in dark (`before/shots/functions-and-unknowns--1280x800--dark.png`). Short of a pass: at 390 after a run the result is printed over the scenario names, broken at each hyphen (`shots/review-runner-ran--390x844--dark.png`; UXF-039); the search field shows "ive-suite" of "derive-suite" (`shots/review-search-results--390x844--dark.png`; UXF-035); 20 edges under 3:1 left, the runner names and the release summaries (`before/report.md`:209-210); the release record's sha256 breaks mid-hash (`before/shots/full/what-changed--1280x800--light.png`; UXF-038). |
| 16 | Focus follows the work (navigation, search) | partial | A search hit lands with its heading 88 px from the top under the 63 px bar and marked in every list (`shots/review-search-landed--1280x800--light.png`); mid-page the section in view is marked (`section_unmarked` 0, `before/report.md`:26; the UXF-026 and UXF-047 fixes hold); the Menu opens with focus on the current chapter and its section marked (`shots/review-menu-mid--390x844--light.png`). Gaps: the 1.2 s sweep to a hit with no reduced motion (UXF-042); a search typed mid-page, or Escape from the Menu, moves the reader's place by 451 to 1716 px (UXF-052). |

## 2. Findings filed

| id | title | severity | class | sessions (runs) | cost |
|---|---|---|---|---|---|
| UXF-052 | Mid-page, each character typed into the search scrolls the page up (68 px at 1280, 100 px at 390), and Escape from the Menu scrolls it 451 px at 390: closing the search, or Back from a hit, leaves the reader one or more screens above the place they left | S2 | layout | every query typed mid-page and every Escape from the Menu, 15 pages, A and B; 0 of 150 measured runs, 0 of 48 screen-only runs | 1 |
| UXF-053 | On B, code lines wrapped at 390 px have no hanging indent and no wrap mark: 358 indented lines continue at the left edge, a soft wrap looks like a line end, and 99 breaks split a name | S3 | layout | 14 pages with code at 390x844 on B; 0 of 150 measured runs | 1 |
| UXF-054 | Back from a search hit puts the query back in the field but not its results: trying the next hit takes 3 actions (Back, the field, the hit) | S3 | input | every wrong search hit, 15 pages, A and B; 0 of 48 screen-only runs | 1 |

Records: `../../findings/UXF-052.md` to `UXF-054.md`; `found_on`: UXF-052 both, UXF-053 B, UXF-054
both (B's `nav.js` is the same file). Cost is 1 on every record: this repository gives no
effort-size estimates. "Sessions" are page runs: this round has no sessions.

Open findings seen again, not filed: UXF-010, UXF-015, UXF-017, UXF-027, UXF-035, UXF-038,
UXF-039, UXF-040, UXF-041, UXF-042, UXF-043, UXF-044, UXF-048 (A), UXF-051. The R-04 fixes hold
in the shots and probes: UXF-045 (a ring on every Tab stop), UXF-046 (graph edges), UXF-047 and
UXF-026 (the section in view marked in every list at 1280, 1024 and 390), UXF-049, UXF-037,
UXF-019 for the code panels, UXF-033 (the runner's controls in the site's font and edge).

## 3. Decision

The open decision: A lets a long code line scroll sideways inside its block behind an edge cue;
B wraps code lines below 30rem (`R-04/decision-b.css`, UXF-048). The two sites differ only there,
so every heuristic above 30rem is judged the same on both.

One verdict differs:

| # | heuristic | A | B |
|---|---|---|---|
| 10 | Recognition over recall | partial: at 390, 522 code lines on 14 pages are read in pieces, the start of a line out of view while its end is read (`shots/review-a-dockerfile-view--390x844--light.png`) | pass: every line whole on screen, 0 of 69 blocks scroll (`before-b/report.md`:23, `shots/review-b-dockerfile-view--390x844--light.png`); the navigation evidence as on A |

The same verdict, other evidence:

- 3 Nothing required hidden, partial on both. A: the 522 cut lines (above). B: none cut; the
  Menu at 390 (UXF-051), the runner overlap (UXF-039) and the release list (UXF-040) keep it
  partial.
- 7 Words the user can say, partial on both (UXF-043). A keeps every name whole. B splits 99
  names: `/entaxis-` and `realize`, `"-` and `w"`, a digest mid-hex; a soft wrap looks like the
  end of a shell line, so `library/ShelfService --port 8080` reads as a new command
  (`shots/review-b-code-serve-command--390x844--light.png`; UXF-053). Copy copies the true lines
  on both.
- 8 The reader's time, partial on both. A: sideways swipes of up to 1678 px in 65 blocks. B: the
  pages at 390 are 14.6 % longer in sum (133027 to 152470 px; how-this-site-is-made 18434 to
  26523 px, a-page-and-two-containers 15877 to 20394 px), and the screen-only user takes one look
  more on next-chapter at 390 (10 to 11, `before/screen-user.log`:21, `before-b/screen-user.log`:21).
- 9 Keyboard and pointer parity, partial on both (UXF-039). On B a code block at 390 keeps its Tab
  stop though it no longer scrolls; the keyboard counts are equal (`before-b/screen-user.log`).
- 15 Readable, partial on both. B: 358 indented lines continue at the left edge, below the code
  they sit inside (`shots/review-b-code-spec--390x844--light.png`; UXF-053). A: the cut lines.

Decision: B, at 390x844 B shows every word of the 522 code lines that A cuts at the block's edge (65 of 69 blocks scroll on A, 0 on B; heuristic 10 partial on A, pass on B), at the cost of 358 continuation lines without indent, 99 breaks inside a name and pages up to 44 % longer (UXF-053, S3).

## 4. Not observed

No recordings, scenario cards, survey or operator notes exist in R-05; step 1's replay around the
worst moments was not done. Every verdict rests on the shots, `report.md`, `round.json`,
`screen-user.log` and the probes above.

- 8 The reader's time: no reader was timed on a task. Next round: timed sessions on cards (read
  the Dockerfile's entry point on a phone on A and on B, find a command, read a chapter to its end).
- 4, 13, 16 outside Chromium: the scroll of UXF-052 was measured in Chromium's headless shell
  only. Next round: the same probe in Firefox and WebKit, which Playwright has.
- 2, 14, 16 by screen reader: live regions and names read from the markup, never heard. Next
  round: one screen-reader pass of search, Copy, the runner and the section marks.
- 3, 9, 15 on a real phone: touch was Playwright's emulation; the tap on a scenario name
  (UXF-039) and B's wrapped code were not tried by hand. Next round: a phone session reading two
  long code blocks on A and on B.
- 11 and 16 over time on a real display: the playback and the scroll sweep were sampled, not
  recorded. Next round: a recording of a search hit, the Menu and the playback with no
  reduced-motion preference.
- 14 at the end of a real reading path. Next round: a session that reads to the last chapter.
- Survey: none, so no second source for any verdict, and nothing for step 4 of the A/B order.
