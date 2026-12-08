# R-06 heuristic review: the tutorial site, v0.4.0 with the R-04 and R-05 changes

2 pass, 14 partial, 0 fail

Inputs: `before/`: `report.md`, `round.json`, `screen-user.log` and `screen-user.json`; the 150
viewport shots, each looked at on a per-page contact sheet of its 10 frames (5 viewports, light and
dark), and the full-page shots of what-changed. Probes in Chromium's headless shell (file:// pages
of `site/`, the round's Playwright, no reduced-motion preference unless named; clicks at
coordinates), saved as `shots/review-*.png`: the Menu opened mid-page at 390 and 768 by pointer and
at 390 by keyboard; search mid-page at 1280 and 390 (results, Enter, the landing sampled every
150 ms, Back, the next Tab), 11 one-word queries and 22 newcomer questions; Copy at 1280 and 390
with the clipboard read back; the runner at 1280, 768 and 390 (run, a scenario opened, four
check-outs, Start again) and by keyboard; "Play the counterexample" with and without reduced
motion; running animations at load on 15 pages; Tab walks on five pages and widths, then 25
Shift+Tab each; "On this page" at 390; the release boxes of what-changed; the open Menu's fade on
15 pages at two heights and two widths. No recordings, scenario cards, survey or operator notes
exist in this round. `shots/` also holds other reviewers' files; none was opened. Paths are
relative to this round dir.

## 1. Heuristics

| # | heuristic | verdict | evidence |
|---|---|---|---|
| 1 | One next thing | pass | One "Start reading" before the chapters at every width (`before/shots/index--1280x800--light.png`, `before/shots/index--390x844--dark.png`); chapters end on Previous and Next, screen-only user next-chapter 1 of 1 pointer action (`before/screen-user.log`:17). The last chapter's end is judged under 14. |
| 2 | State in words | partial | Search says "4 sections match", "46 sections match, showing the first 10", "No section matches" (`shots/review-search-results--1280x800--light.png`, `shots/review-search-none--1280x800--light.png`); the runner's log says "accepted" and "refused none-free" and the state in numbers (`shots/review-runner-steps--1280x800--light.png`); the section in view is marked in every list (`section_unmarked` 0, `before/report.md`:33). Gaps: opening a scenario replaces "3 / 3 same as the command line · 755 ms" with "Interpreter ready · 6.4 MB · in a worker" (`shots/review-runner-scenario-open--1280x800--light.png`; UXF-041); an opened scenario row has no `aria-expanded` (probe, UXF-027); while "Play the counterexample" runs, the path under the graph marks no step (`shots/review-graph-play-b--1280x800--light.png`; UXF-044). The mark lags a heading that sits between a fifth and a half of the window: "The shelf" is marked while "Operations and refusals" fills two thirds of the screen (`shots/review-search-back--1280x800--light.png`, `shots/review-mid--390x844--light.png`). |
| 3 | Nothing required hidden | partial | 65 code blocks scroll sideways at 390 (`before/report.md`:28; UXF-048, answered A in R-05). The 7 package boxes of what-changed hide their changed declarations (7 for tutorial-outline, 462 px) behind a summary with no marker or word that says it opens (`shots/review-release-closed--390x844--dark.png`, `shots/review-release-opened--1280x800--light.png`; UXF-060, new). The release list stops at v0.2.0 (`shots/review-end--390x844--dark-what-changed.png`, `before/shots/full/what-changed--1280x800--light.png`; UXF-040). With reduced motion the Play switch is gone with no word (`shots/review-graph-reduced--1280x800--light.png`; UXF-058). After a run at 390 the result covers the scenario names (`shots/review-runner-ran--390x844--dark.png`; UXF-039). |
| 4 | Stable layout | partial | CLS 0 in 150 of 150 runs (`before/report.md`:26). The R-05 fix holds: mid-page, typing "derive-suite", Escape from the Menu and Back from a hit leave the page where it was (scrollY 2903 → 2903 at 1280, 3616 → 3616 at 390; `typing_scroll` 0, `before/report.md`:34). After Run at 390 the three rows grow from 67 px to 115, 131 and 131 px, so the Run button the reader just pressed moves 176 px down (`shots/review-runner-ran--390x844--dark.png`; UXF-039). |
| 5 | Provenance of every value | partial | Footer on every page: "Written in content/what-changed.md sha256 4399b547a6f6 · Produced by tutorial/Production" (`shots/review-end--390x844--dark-what-changed.png`); runner rows "passes on the command line" (`shots/review-runner-scenario-open--1280x800--light.png`); graph head "library/Branch with keep = 0, 12 states, 27 moves between them" (`shots/review-graph-play-b--1280x800--light.png`); Copy copies the block's text (clipboard read back equal at 1280 and 390). The tutorial's release list ends at v0.2.0 on the v0.4.0 site, and no page names the release a reader is on (UXF-040). |
| 6 | Errors cheap (a fix in at most 2 actions) | partial | Wrong chapter: one click in the side column at 1024 and up, Menu then the chapter at 390 (`shots/review-menu-mid--390x844--light.png`). Runner: Start again, one action, clears the log and the state (probe). Escape closes results or the Menu. A wrong search hit: Back keeps the query but not its results, 3 actions to the next hit (`shots/review-search-back--1280x800--light.png`; UXF-054). A question that finds nothing is rephrased by guess (UXF-059, new). |
| 7 | Words the user can say | partial | Controls are plain words: "Start reading", "Search", "Copy", "Run them in this page", "Start again", "Previous", "Next". Since R-05 the Menu button at 390 shows the three-line mark only; its name "Menu" is for assistive technology alone (`before/shots/a-first-system--390x844--light.png`). Questions: "what is a scenario" now opens Scenarios and tests first (`shots/review-search-question--1280x800--light.png`), but "what is the difference between entaxis and lean", "how does the model checker work" and "how do I see the state space" say "No section matches", 3 of 22 questions (`shots/review-search-question-lean--390x844--dark.png`, `shots/review-search-question-none--1280x800--light.png`; UXF-059, new). |
| 8 | The reader's time respected | partial | "4 min read · 756 words" under every title. how-this-site-is-made is 16906 px at 1280 (`before/report.md`:27; UXF-017). Without reduced motion a search hit sweeps 4976 px at 1280 and 5994 px at 390 before it stands still about 1.2 s later (probe samples 0, 268, 2130, 3668 ... 4976 px); the last "On this page" link of how-this-site-is-made sweeps 15763 px in 1.5 s (UXF-042). 49 Tab presses from a-first-system's top to Next (`before/screen-user.log`:18; UXF-057). |
| 9 | Keyboard and pointer parity | partial | Tab walks of 48 stops to Next (a-first-system 1280 light), 27 (390 dark), 46 (the-state-space 1280 dark), 22 (run-it-in-your-browser 390 light), 11 to the first card (index 1280 light), then 25 Shift+Tab each: a drawn ring on every stop, none covered, none under the bar (`focus_unseen` 0, `focus_browser_ring` 0, `before/report.md`:30-32). The Menu by keyboard opens with focus on the current chapter, Tab walks its sections and chapters, Escape gives focus back to the button and the page stays (`shots/review-menu-keyboard--390x844--light.png`). Runner by keyboard: 4 Tabs to Run, Enter runs. Screen-only user 48 of 48, `hidden_focus` 0 (`before/screen-user.log`:49). Pointer short of it: at 390 after a run a tap at a scenario name's centre hits "passed · same as the command line" and opens nothing (`shots/review-runner-scenario-open--390x844--dark.png`; UXF-039). |
| 10 | Recognition over recall | partial | The side column and the Menu list 14 chapters by number and title under their parts, with the current chapter's sections (`shots/review-menu-mid--768x1024--dark.png`, `before/shots/the-state-space--1024x768--light.png`); hits show heading and chapter (`shots/review-search-results--390x844--dark.png`). Short of it: at 390 a code line wider than its block is read in pieces (UXF-048); what changed in a package is in a box that does not look like it opens (UXF-060). |
| 11 | Calm by default | pass | No banner, modal, toast or alert in the 150 shots. Without reduced motion, 0 animations run at load on 15 of 15 pages (probe). The graph moves only while "Play the counterexample" is ticked (11 animations) and 0 run once it is unticked (`shots/review-graph-play-a--1280x800--light.png` to `-d-`). "Copied" stands beside the button and is gone 2.5 s later (`site/copy.js`:60; empty at 3.8 s in the probe) (`shots/review-copy--1280x800--light.png`, `shots/review-copy--390x844--dark.png`). The scroll sweeps start on the reader's click; judged under 8 and 16. |
| 12 | One state vocabulary | partial | Part names match in bar, side column, Menu and eyebrow ("PART III · CHECK", `before/shots/the-state-space--1280x800--light.png`); the section mark looks alike in the three lists (`shots/review-menu-mid--390x844--light.png`, `shots/review-search-back--1280x800--light.png`). Each runner row says "passes on the command line" and "passed · same as the command line" (`shots/review-runner-scenario-open--1280x800--light.png`). Teal marks lend-north, the start state, holds, passed and MINOR (`shots/review-graph-play-b--1280x800--light.png`, `shots/review-release-closed--1280x800--light.png`; UXF-015); red marks the counterexample and MAJOR (UXF-020). |
| 13 | A wrong cue recovered in one action (navigation, search) | partial | The bar with search stays on top mid-page at every width, Menu below 1024 px (`shots/review-mid--768x1024--dark.png`); Escape closes the results or the Menu in one action and now leaves the page in place (probe). A wrong hit costs 3 actions (UXF-054); a question that finds nothing gives no hit and no hint, and the reader deletes words by guess (UXF-059). |
| 14 | Unmistakable end state | partial | Copy: "Copied" at 1280 and 390 (`shots/review-copy--390x844--dark.png`). Runner: "3 / 3 same as the command line · 755 ms", lost when a scenario is opened or a step taken (`shots/review-runner-steps--1280x800--light.png`; UXF-041). The last chapter ends on "Previous: How this tutorial is made" and the footer; nothing says the tutorial ends (`shots/review-end--390x844--dark-what-changed.png`; UXF-010). |
| 15 | Readable in every theme; key data at 14 px or more | partial | `min_font_px` 14, `small_text_runs` 0, axe 0 serious or critical in 150 runs (`before/report.md`:23-25). Short of it: at 768 dark the open Menu's fade prints "13 How this tutorial is made" over the page's "operation give-back() {", and at 390 a code bar and its Copy button show inside the Menu (`shots/review-menu-fade-crop--768x1024--dark.png`, `shots/review-menu-fade-crop--390x844--light.png`; UXF-061, new, caused by the R-05 fade of UXF-051); at 390 after a run the result is printed over the scenario names, broken at each hyphen (UXF-039); 56 edges under 3:1, "On this page" and the release boxes (`before/report.md`:29; UXF-058, UXF-019); the release record's sha256 breaks mid-hash (`shots/review-end--390x844--dark-what-changed.png`; UXF-038). |
| 16 | Focus follows the work (navigation, search) | partial | A hit lands with its heading 88 px from the top under the 63 px bar at 1280, 120 px under the 98 px chapter line at 390, marked in "On this page" (`shots/review-search-landed--1280x800--light.png`, `shots/review-search-landed--390x844--dark.png`); the next Tab goes to that heading's anchor (probe). "On this page" at 390 lands its section 120 px down, below the chapter line (`shots/review-page-toc-landed--390x844--light.png`). The Menu opens with focus on the current chapter, its section marked (`shots/review-menu-mid--390x844--light.png`). Gaps: the sweeps of 1.2 to 1.5 s before a section stands still (UXF-042); the section mark lags a heading in the upper half (see 2). |

## 2. Findings filed

| id | title | severity | class | sessions (runs) | cost |
|---|---|---|---|---|---|
| UXF-059 | A question with one word that no section holds still finds nothing: "what is the difference between entaxis and lean", "how does the model checker work" and "how do I see the state space" say "No section matches" | S2 | engine | 3 of 22 questions, from every page; 0 of 150 measured runs, 0 of 48 screen-only runs | 1 |
| UXF-060 | The package boxes of "What changed" open to their declarations with no sign that they open: no marker, no word, and an edge of 1.28:1 | S3 | affordance | what-changed, every viewport and theme (7 boxes); 0 of 48 screen-only runs | 1 |
| UXF-061 | Below 64rem the open Menu's bottom fade lets the page show through: at 768 "13 How this tutorial is made" is printed over "operation give-back() {", at 390 a code block's Copy button shows inside the Menu | S3 | layout | open-Menu runs with page text under the fade: 29 of 30 at 390x844, 24 of 30 at 768x1024; 0 of 150 measured runs | 1 |

Records: `../../findings/UXF-059.md` to `UXF-061.md`, `found_on: A`, `status: open`,
`regression_asset: "none yet"`. Cost is 1 on every record: this repository gives no effort-size
estimates. "Sessions" are page runs: this round has no sessions.

- UXF-059 is the half of UXF-043 (closed R-05) that the R-05 fix left: the common words are now
  dropped, but a section must still hold every word left.
- UXF-061 was caused by R-05: the fade that closed UXF-051 is a mask on the Menu, so the page shows
  through it.

Open findings seen again, not filed: UXF-010, UXF-015, UXF-017, UXF-019, UXF-020, UXF-027,
UXF-038, UXF-039, UXF-040, UXF-041, UXF-042, UXF-044, UXF-048, UXF-054, UXF-057, UXF-058.

The R-05 fixes hold in the shots and probes: UXF-055 (a ring the site draws on every Tab stop,
the runner's buttons included), UXF-052 (typing, Escape and Back keep the reader's place),
UXF-043 for "what is a scenario", UXF-056 (`side_cut_1024` 13: chapter 14 in the fade at
1024x768), UXF-051 and UXF-035 (at 390 "derive-suite" shows whole in the field; the chapter line
wraps a long title).

## 3. Decision

No decision this round: the round dir holds one measure (`before/`) of one site.

Decision: no view, no A and B were measured in R-06.

## 4. Not observed

No recordings, scenario cards, survey or operator notes exist in R-06; step 1's replay around the
worst moments was not done. Every verdict rests on the shots, `report.md`, `round.json`,
`screen-user.log` and the probes above; no heuristic is left without evidence.

- 8 The reader's time: no reader was timed on a task. Next round: timed sessions on cards (find
  how entaxis differs from Lean by the search, read a long code block on a phone, read a chapter
  to its end).
- 4, 13, 16 outside Chromium: the place kept after typing and Escape, and the sweep, were measured
  in Chromium's headless shell only. Next round: the same probes in Firefox and WebKit.
- 2, 14, 16 by screen reader: live regions, the Menu's name at 390 and the section marks were read
  from the markup, never heard. Next round: one screen-reader pass of search, Copy, the Menu, the
  runner and the release boxes.
- 3, 9, 15 on a real phone: touch was Playwright's emulation; the runner tap (UXF-039) and the
  Menu's fade (UXF-061) were not tried by hand. Next round: a phone session opening the Menu and
  running the runner.
- 7, 13 with real questions: the 22 questions are the reviewer's own. Next round: the queries
  newcomers type, from a session or the walkthrough's readers.
- 11 and 16 over time on a real display: the playback and the sweeps were sampled, not recorded.
- Survey: none, so no second source for any verdict.
