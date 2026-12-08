# R-04 heuristic review: the tutorial site, v0.4.0

4 pass, 12 partial, 0 fail

Inputs: `before/report.md`, `before/round.json`, `before/screen-user.log` and `screen-user.json`,
the 150 viewport shots (15 pages x 5 viewports x 2 themes, each looked at on a per-page contact
sheet of all 10 frames), the full-page shots in `before/shots/full/` (cropped where cited), the
site's files (`site/`, v0.4.0, commit ed09245). Probes in a browser (file:// pages, the round's
Playwright, no reduced-motion preference unless named), each saved as `shots/review-*.png`:
search (words, questions, a hit opened, Back), the menu at 390x844 opened mid-page, mid-page at
1280x800 and 390x844, "On this page" followed at both sizes, Tab and Shift+Tab walks on four pages
(waiting for each scroll to settle), Copy, the runner (run, a scenario opened, five steps) at all
five widths, "Play the counterexample", and running animations at load on all 15 pages. No
recordings, scenario cards, survey or operator notes exist in this round. Paths below are
relative to this round dir; `site/` is the site's own source.

Not a regression: `before/shots/full/index--1280x800--*.png` are 1872 px wide, as in R-03, but
`round.json` gives `scroll_width` 1280 and `user_scroll_x` 0 for every index run.

## 1. Heuristics

| # | heuristic | verdict | evidence |
|---|---|---|---|
| 1 | One next thing | pass | One "Start reading" in the hero, the chapters next (`before/shots/index--1280x800--light.png`, `before/shots/index--390x844--light.png`). Chapters end on Previous and Next (`before/shots/full/a-first-system--1280x800--light.png`, bottom); screen-only user next-chapter 1 of 1 pointer action (`before/screen-user.log`:17). The last chapter's end is under 14. |
| 2 | State in words | partial | Before a run each row says "passes on the command line" and the line under it "The rows show what the command line computed. Run them here to confirm each."; after it "passed · same as the command line" per row and "3 / 3 same as the command line · 953 ms" (`shots/review-runner-ran--1280x800--light.png`). Steps say "accepted", "refused none-free", "refused no-card" (`shots/review-runner-steps--1280x800--light.png`). Search says "4 sections match", "12 sections match, showing the first 10" (`shots/review-search-question--1280x800--light.png`). Gaps: opening a scenario rewrites the run's verdict to "Interpreter ready · 6.4 MB · in a worker" (`shots/review-runner-scenario-open--1280x800--light.png`; UXF-041); "Play the counterexample step by step" marks no step in words (`shots/review-graph-play-a--1280x800--light.png`, `-b-`, `-c-`; UXF-044); the scenario names still have no expanded state (`aria-expanded` absent after opening; UXF-027, open). |
| 3 | Nothing required hidden | partial | Code and tables cut at 390x844 show the edge cue (`before/shots/full/how-this-site-is-made--390x844--light.png`, the table under "Content apart from structure"; the UXF-022 fix holds). The graph at 390x844 scrolls in its canvas behind a cue; the broken state (3,2) is past the right edge until scrolled (`shots/review-onpage-landed--390x844--light.png`). After a run at 390x844 the result text covers the scenario names (`shots/review-runner-ran--390x844--light.png`; UXF-039). The tutorial's own releases v0.3.0 and v0.4.0 are recorded but not shown (`before/shots/full/what-changed--1280x800--light.png`; UXF-040). The check-out and check-in hints are `title` tooltips; the text below the runner says the same, so not counted. |
| 4 | Stable layout | partial | CLS 0 in 150 of 150 runs (`before/report.md`:21), measured at load with reduced motion. The search panel lies over the page and moves nothing (`shots/review-search-found--1280x800--light.png`). After Run at 390x844 each row grows from one line of name to four or five as its result arrives, one row every 220 ms (`before/shots/run-it-in-your-browser--390x844--light.png` before, `shots/review-runner-ran--390x844--light.png` after; UXF-039). No row moves at 768 px and wider (`shots/review-runner-ran--768x1024--light.png`). |
| 5 | Provenance of every value | partial | Footer on every page: "Written in content/a-first-system.md sha256 0adbade68bb5 · Produced by tutorial/Production" (`before/shots/full/a-first-system--1280x800--light.png`, bottom). Runner rows: "passes on the command line", then "passed · same as the command line" (`shots/review-runner-ran--1280x800--light.png`). Graphs: "REACHABLE STATES library/Branch with keep = 0, 12 states, 27 moves between them" (`shots/review-mid--1280x800--light.png`). But the page made to show what changed in each release stops at v0.2.0 on the v0.4.0 site, and no page names the release a reader is on (`before/shots/full/what-changed--1280x800--light.png`; UXF-040). |
| 6 | Errors cheap (a fix in at most 2 actions) | partial | Wrong chapter: one click in the sidebar at 1024 px and up (`shots/review-mid--1280x800--light.png`), Menu then the chapter at 390x844 (`shots/review-menu--390x844--light.png`). Runner: "Start again", one action (`shots/review-runner-steps--1280x800--light.png`). A wrong search hit: Back brings the query back (`shots/review-search-back--1280x800--light.png`, the UXF-025 fix holds), but the panel is closed and the field not focused, so the next hit costs Back, the field and the hit: 3 actions. |
| 7 | Words the user can say | partial | Controls are plain words: "Start reading", "Search", "Menu", "Copy", "Run them in this page", "Start again", "Previous", "Next". One-word queries work: "install" and "download" find "Before you start" first, "derive-suite" its section, "scenario", "contract", "refusal" the explaining section. A question does not: "what is a scenario" puts "What entaxis does instead" (Entaxis and Lean) first and neither scenario section among the 10 shown; "how does the model checker work" finds nothing (`shots/review-search-question--1280x800--light.png`; UXF-043). |
| 8 | The reader's time respected | partial | "4 min read · 756 words" under every title. Costs: how-this-site-is-made is 16808 px at 1280x800, 21 screens (`before/round.json`, `page_height`; UXF-017, open; 16085 in R-03 before), a-page-and-two-containers 13454 px. A search hit or a section link sweeps through 4100 to 6100 px for 1.2 to 2 s before the section stands still (`shots/review-search-landed--1280x800--light.png`, `--390x844--`, at rest; UXF-042). By keyboard, 32 to 53 Tab presses from the top to Next on five chapters at 1280x800. |
| 9 | Keyboard and pointer parity | pass | Tab and Shift+Tab walks with each scroll settled, a-first-system (1280x800 light, 75 and 30 stops; 390x844 dark, 45 and 30), the-state-space (1280x800 dark, 70 and 30), run-it-in-your-browser (1280x800 light, 40 and 30): "Skip to the text" first, no stop under the bar on top, every stop with a 2 px solid accent ring (`shots/review-tab-copy--1280x800--dark.png`) except the runner's 9 controls, which show the browser's own ring (see UXF-033). Graph canvases and code blocks take focus. Screen-only user: 48 of 48 runs, 24 of them by keyboard, `hidden_focus` 0 (`before/screen-user.log`:49). |
| 10 | Recognition over recall | pass | Sidebar and menu list all 14 chapters by number and title under their parts, the current one marked (`shots/review-menu--390x844--light.png`); search hits show heading and chapter (`shots/review-search-found--390x844--dark.png`); start-page cards show number, title, summary and read time (`before/shots/index--1280x800--light.png`). |
| 11 | Calm by default | pass | No banner, modal, toast or alert in any of the 150 shots. With no reduced-motion preference, 0 animations run at load on 15 of 15 pages (the UXF-024 fix holds). The graph's motion starts only when the reader ticks "Play the counterexample" and stops when it is unticked (`shots/review-graph-play-a--1280x800--light.png`); the LIVE dot pulses only while the runner is busy (`site/style.css`:734). The scroll sweep of UXF-042 is started by the reader; it is judged under 8 and 16. |
| 12 | One state vocabulary | partial | Part names match in header, sidebar, menu and eyebrow ("PART III · CHECK", `before/shots/the-state-space--1280x800--light.png`). Runner and graphs share "passes", "holds", "violated", "refused". Each runner row carries both "passes on the command line" and "passed · same as the command line" (`shots/review-runner-ran--1280x800--light.png`). Colour: teal for both lend-north and the start state (`shots/review-graph-play-b--1280x800--light.png`; UXF-015, open). |
| 13 | A wrong cue recovered in one action (navigation, search) | partial | Header with search stays in view mid-page at every width, Menu below 1024 px (`shots/review-mid--1280x800--light.png`, `shots/review-mid--390x844--light.png`). A question in the search opens the wrong section on Enter (UXF-043); back from a wrong hit costs 3 actions (heuristic 6). |
| 14 | Unmistakable end state | partial | Copy: "Copied" beside the button (`shots/review-copy--1280x800--light.png`, `shots/review-copy--390x844--dark.png`). Runner: "3 / 3 same as the command line · 953 ms" (`shots/review-runner-ran--1280x800--light.png`), lost when a scenario is opened (UXF-041). The last chapter still ends on Previous only, "How this tutorial is made" (`before/shots/full/what-changed--1280x800--light.png`, bottom; UXF-010, open). |
| 15 | Readable in every theme; key data at 14 px or more | partial | `min_font_px` 14 and `small_text_runs` 0 in 150 runs, SVG text included; axe 0 serious or critical (`before/report.md`:18-20). Short of a pass: at 390x844 after a run the result is printed over the scenario names (`shots/review-runner-ran--390x844--dark.png`; UXF-039); dark code panels barely stand out from the page (`shots/review-tab-copy--1280x800--dark.png`; UXF-019, open); in dark the LIVE dot vanishes into its pill (`shots/review-runner-scenario-open--390x844--dark.png`; UXF-037, open); at 390x844 the search field shows "ive-suite" of "derive-suite" (`shots/review-search-found--390x844--dark.png`; UXF-035, open). |
| 16 | Focus follows the work (navigation) | partial | A search hit lands with its heading 88 px from the top under a 63 px bar at 1280x800, and at 120 px under 99 px of bars at 390x844 (`shots/review-search-landed--1280x800--light.png`, `--390x844--`); "On this page" at 390x844 lands the same way (`shots/review-onpage-landed--390x844--light.png`). The menu opens scrolled to the current chapter with focus on it (`shots/review-menu--390x844--light.png`). Gaps: "On this page" marks no section, neither mid-page nor after a search hit (`shots/review-mid--1280x800--light.png`, `shots/review-search-landed--1280x800--light.png`; UXF-026, open); before the heading is reached the page sweeps 1.2 to 2 s through other sections (UXF-042). |

## 2. Findings filed

| id | title | severity | class | sessions (runs) | cost |
|---|---|---|---|---|---|
| UXF-039 | At 390 px a run prints "passed · same as the command line" over the scenario names, which break at every hyphen, and a tap on a name's centre opens nothing | S2 | layout | run-it-in-your-browser at 390x844, both themes, after Run; 0 of 150 measured runs | 1 |
| UXF-040 | "What changed in each release of this tutorial" stops at v0.2.0 on the v0.4.0 site, and no page names the release a reader is on | S2 | engine | what-changed, 10 of 150 runs; no version on 150 of 150 | 1 |
| UXF-041 | Opening a scenario or taking a step replaces the run's verdict "3 / 3 same as the command line" with "Interpreter ready · 6.4 MB · in a worker" | S3 | copy | run-it-in-your-browser, every width, after a run; 0 of 150 measured runs | 1 |
| UXF-042 | Without reduced motion, a search hit or an "On this page" link scrolls the reader through up to 6100 px for 1.2 to 2 s before the section stands still | S3 | noise | every search hit and section link, 15 pages, readers without reduced motion; 0 of 150 measured runs | 1 |
| UXF-043 | A question typed into the search ranks headings that start with "What" first: "what is a scenario" opens the Lean chapter, "how does the model checker work" finds nothing | S3 | engine | search on all 15 pages, queries written as questions; 0 of 150 measured runs | 1 |
| UXF-044 | "Play the counterexample step by step" names no step: the path under the graph marks none while the edges pulse | S3 | cue | the-state-space, readers without reduced motion who turn Play on; 0 of 150 measured runs | 1 |

Records: `../../findings/UXF-039.md` to `UXF-044.md`. Cost is 1 on every record: this repository
gives no effort-size estimates. "Sessions" are page runs: this round had no sessions.

Open findings seen again, not filed: UXF-010 (last chapter), UXF-015 (teal), UXF-017 (making-of
length), UXF-019 (dark code panels), UXF-026 ("On this page" marks nothing), UXF-027 (scenario
names without expanded state), UXF-033 (runner controls: the browser's font and focus ring),
UXF-035 (search field at 390 px), UXF-036 (a comma opens a line after a chip in a table cell at
390 px, `before/shots/full/how-this-site-is-made--390x844--light.png`), UXF-037 (dark LIVE dot),
UXF-038 (release hashes wrap mid-hash, `before/shots/full/what-changed--1280x800--light.png`).
UXF-016, UXF-018, UXF-020, UXF-032 and UXF-034 were not looked at again beyond the shots. The
fixes of R-03 hold in the shots and probes: UXF-022 (table cue), UXF-023 and UXF-025 (install,
download, Back), UXF-024 (no motion at load), UXF-028 (graph labels at 14 px, the canvas
scrolls), UXF-029 and UXF-030 ("On this page" disclosure and the chapter line below 64rem),
UXF-031 (axe best practice 0).

## 3. Decision

No decision this round: the round dir holds no measurements of an A and a B.

Decision: no view, no design decision is open in R-04 and there are no A and B measurements to compare.

## 4. Not observed

No recordings, scenario cards, survey or operator notes exist in R-04. Replaying recordings around
their worst moments (step 1) was not done. Every verdict rests on the still shots, `round.json`,
`screen-user.log` and the probes above. These parts of the heuristics are not observed:

- 8 The reader's time: no reader's time on a task. Next round: timed sessions on scenario cards
  (install, find a command, read one chapter to its end, open a scenario in the runner on a phone).
- 2, 14 and 16 for a screen reader: the live regions and names were read from the markup, never
  heard. Next round: one screen-reader pass of search, Copy and the runner.
- 3, 9 and 15 on a real phone: touch was Playwright's emulation at 390x844; the overlap of
  UXF-039 and the tap targets of UXF-032 were not tried with a finger. Next round: a session on a
  phone, or a screen-only task that opens a scenario after a run.
- 11 and 16 over time on a real display: the playback and the scroll sweep were sampled by
  probes, not recorded; the translucent bar on top (blur under 84% opacity) is drawn by the
  headless shell, which may not blur as a browser does. Next round: a recording of a search hit,
  the runner and the playback with no reduced-motion preference.
- 14 at the end of a real reading path: not observed. Next round: a session that reads to the last
  chapter.
- 15 for the colours of the graphs: axe does not check SVG edge colours. Next round: a contrast
  check of the graph's edge and node colours at 1:1 in both themes.
- Survey: none, so no second source for any verdict.
