# R-03 heuristic review: the tutorial site, v0.3.0

5 pass, 11 partial, 0 fail

Inputs: `report.md`, `round.json`, `screen-user.log`, the 150 viewport shots (15 pages x 5
viewports x 2 themes, each looked at on a per-page contact sheet of all 10 frames), the 60
full-page shots in `shots/full/`, the site's files (`site/`). Probes in a browser (file:// pages,
the round's Playwright), each saved as `shots/review-*.png`: search (found, none, the words of an
install, landing, Back), the menu at 390x844 opened mid-page, mid-page at 1280x800 and 390x844, a
40-stop Tab walk, the runner (run, four check-outs, a scenario opened), Copy, motion with no
reduced-motion preference, and the tables cut at 390x844. No recordings, scenario cards, survey or
operator notes exist in this round. Paths below are relative to this round dir; `site/` is the
site's own source.

Not a regression: `shots/full/index--1280x800--*.png` are 1872 px wide, the width of UXF-002 in
R-01, but `round.json` gives `scroll_width` 1280 and `user_scroll_x` 0 for every index run. `html`
has `overflow-x: clip` (`site/style.css`:16), so a reader cannot pan; the full-page capture
includes the clipped glow of the hero.

## 1. Heuristics

| # | heuristic | verdict | evidence |
|---|---|---|---|
| 1 | One next thing | pass | `shots/index--1280x800--light.png`, `shots/index--390x844--light.png`: one "Start reading" in the hero, the chapters next. Chapters end on Previous and Next (`shots/full/a-first-system--1280x800--light.png`, bottom); screen-only user next-chapter 1 of 1 pointer action (`screen-user.log`:17, 21). The last chapter's end is under 14. |
| 2 | State in words | partial | After a run: "passed · same as the command line" per row, "3 / 3 same as the command line · 76 ms" (`shots/review-runner-ran--1280x800--light.png`). Steps: "4 desk.check-out … refused none-free", "accepted" (`shots/review-runner-steps--1280x800--light.png`). Graph: "violated as expected" (`shots/review-motion-a.png`). Search: "12 sections match, showing the first 10", "No section matches" (`shots/review-search-none--1280x800--light.png`). Gaps: the runner's scenario names open and close their steps with no state said (UXF-027); before a run each row has a grey dot and no state (UXF-016, open). |
| 3 | Nothing required hidden | partial | Code blocks cut at 390x844 (62 of 65) now show a light edge where they scroll (`shots/index--390x844--light.png`, right edge of the code). Tables do not: 3 of 10 at 390x844 cut columns mid-word with no cue, "Written in" wholly off screen on how-this-site-is-made (`shots/review-table-cut-how-this-site-is-made--390x844--light.png`; UXF-022, regression of UXF-003). The check-out and check-in hints are `title` tooltips, hover only; the text below the runner says the same, so not counted. |
| 4 | Stable layout | pass | CLS 0 in 150 of 150 runs (`report.md`:21, `max_cls`). The search panel lies over the page and moves nothing (`shots/review-search-found--1280x800--light.png`, `shots/review-search-none--1280x800--light.png`). The pulsing node scales in place with no shift (`shots/review-motion-a.png`, `-b.png`). Measured at load, with reduced motion. |
| 5 | Provenance of every value | pass | Footer on every page: "Written in content/a-first-system.md sha256 8560d45b8887 · Produced by tutorial/Production" (`shots/full/a-first-system--1280x800--light.png`, bottom). Runner rows: "passes on the command line", then "same as the command line" (`shots/review-runner-ran--1280x800--light.png`). Graphs: "REACHABLE STATES library/Branch with keep = 0, 12 states, 27 moves" (`shots/review-motion-a.png`); "check-model library/Shelf built this graph" (`shots/the-state-space--768x1024--light.png`). |
| 6 | Errors cheap (a fix in at most 2 actions) | partial | Wrong chapter: one click in the sidebar at 1024 px and up (`shots/a-first-system--1280x800--light.png`), Menu then the chapter at 390x844 (`shots/review-menu--390x844--light.png`; `screen-user.log`:13, 2 of 4). Runner: "Start again", one action. A wrong first search hit: Back returns an empty field and a closed panel (`shots/review-search-back--1280x800--light.png`), so the second hit costs Back, the field, the query again and the hit (UXF-025). |
| 7 | Words the user can say | partial | Controls are plain words: "Start reading", "Search", "Menu", "Copy", "Run them in this page", "Start again", "Previous", "Next"; the header link is "entaxis tutorial" at every width (screen-only user install task 8 of 8, `screen-user.log`:1-8). The search does not know a newcomer's words for the install steps: "download" finds nothing, "install" three other sections, "release" ranks "Before you start" 16th of 20 (`shots/review-search-download--1280x800--light.png`, `-install-`, `-release-`; UXF-023). |
| 8 | The reader's time respected | partial | "4 min read · 652 words" under every title; a Copy button in every code block's bar, which says "Copied" (`shots/review-copy--1280x800--light.png`). Costs: how-this-site-is-made is 16085 px at 1280x800, 20 screens (`round.json`, `page_height`; UXF-017, open; 15415 px in R-01). Two places loop motion beside the text (UXF-024). |
| 9 | Keyboard and pointer parity | pass | Tab walk of a-first-system at 1280x800, 40 stops: "Skip to the text" first, every stop with a 2 px solid ring, code blocks reachable (`shots/review-tab-first--1280x800--light.png`, `shots/review-tab-pre--1280x800--light.png`). Screen-only user by keyboard: 20 of 20 runs completed, `hidden_focus` 0 (`screen-user.log`:41). Escape closes the menu and gives focus back to its button. Keyboard paths are long (49 Tab presses to "Next" at 1280x800, `screen-user.log`:18), within the task's limit. |
| 10 | Recognition over recall | pass | Sidebar and menu list all 14 chapters by number and title under their parts (`shots/review-menu--390x844--light.png`); search hits show heading and chapter (`shots/review-search-found--390x844--dark.png`); start-page cards show number, title, summary and read time (`shots/full/index--1280x800--light.png`). |
| 11 | Calm by default | partial | No banner, modal, toast or alert in any of the 150 shots. With no reduced-motion preference, the counterexample in the state graph marches, fades and pulses without end, and the LIVE dot pulses while nothing runs; nothing on the page stops them (`shots/review-motion-a.png` and `-b.png`, 0.7 s apart; UXF-024). |
| 12 | One state vocabulary | partial | Part names match in header, sidebar, menu and eyebrow ("PART III · CHECK", `shots/the-state-space--1280x800--light.png`). Runner and graphs share "passes", "holds", "violated", "refused". Colour does not: teal for both lend-north and the start state (`shots/review-motion-a.png`; UXF-015, open), red for a broken invariant and for MAJOR (UXF-020, open). |
| 13 | A wrong cue recovered in one action (navigation, search) | partial | Header and sidebar stay in view mid-page (`shots/review-mid--1280x800--light.png`); at 390x844 the header with Menu is sticky (`shots/review-mid--390x844--light.png`). Search misses the install steps (UXF-023), ranks passing mentions first and loses the query on Back (UXF-025). |
| 14 | Unmistakable end state | partial | Runner: "3 / 3 same as the command line · 76 ms" (`shots/review-runner-ran--1280x800--light.png`); Copy: "Copied" (`shots/review-copy--1280x800--light.png`). The last chapter still ends on Previous only, "How this tutorial is made" (`shots/full/what-changed--1280x800--light.png`; UXF-010, open). |
| 15 | Readable in every theme; key data at 14 px or more | partial | `min_font_px` 14 and `small_text_runs` 0 in 150 runs; axe 0 serious or critical in both themes at the gating viewports (`report.md`:18-20). Short of a pass: the state graph's labels scale to about 9.5 px at 390x844 (`shots/review-mid--390x844--light.png`; accepted in UXF-005), dark code panel and card edges (UXF-019, open), table text cut mid-word at 390x844 (UXF-022). |
| 16 | Focus follows the work (navigation) | partial | Current chapter marked in sidebar, header and menu (`shots/review-menu--390x844--light.png`); at 1024x768 the last chapter's item is now in view and marked (`shots/what-changed--1024x768--light.png`: the UXF-009 symptom not seen). A search hit lands with its heading below the sticky bar (heading top 88 px, bar bottom 63 px; `shots/review-search-landed--1280x800--light.png`). "On this page" marks no item: the fourth of six sections is in view (`shots/review-mid--1280x800--light.png`; UXF-026). |

## 2. Findings filed

| id | title | severity | class | sessions (runs) | cost |
|---|---|---|---|---|---|
| UXF-022 | Tables at 390 px cut their columns mid-word, with no sign that they scroll (UXF-003 shows again) | S2 | layout | 3 of 15 pages at 390x844, both themes (6) | 1 |
| UXF-023 | Search does not lead to the install steps: "download" finds nothing, "install" three other sections, "release" ranks them 16th of 20, past the 10 shown | S2 | copy | search on all 15 pages, every run | 1 |
| UXF-024 | The counterexample in the state graph and the runner's LIVE dot move without end, and nothing on the page stops them | S2 | noise | the-state-space, run-it-in-your-browser, readers without reduced motion; 0 of 150 measured runs | 1 |
| UXF-025 | Search breaks ties by page order and Enter opens the first hit, so a passing mention beats the section that explains a term; Back empties the field | S3 | engine | search on all 15 pages, every run | 1 |
| UXF-026 | "On this page" does not mark the section in view | S3 | cue | 14 chapter pages at 1280x800 and 1440x900, both themes (56) | 1 |
| UXF-027 | The runner's scenario names open their steps with no expanded state and no sign that they open | S3 | affordance | run-it-in-your-browser (10) | 1 |

Records: `../findings/UXF-022.md` to `UXF-027.md`. Cost is 1 on every record: this repository
gives no effort-size estimates. "Sessions" are page runs: this round had no sessions.

Known findings seen again, not filed: UXF-010 (last chapter), UXF-015 (teal), UXF-016 (runner rows
before a run, step controls), UXF-017 (how-this-site-is-made length), UXF-018 (what-changed table
cells wrap over 6 lines at 390x844, `shots/review-table-cut-what-changed--390x844--light.png`),
UXF-020 (red). UXF-009: its symptom is not in this round's shots. The other closed findings
(UXF-001, 002, 004 to 008, 011 to 014, 021) show no regression in the shots, the Tab walk or
`screen-user.log`. The table half of UXF-003 does: UXF-022.

## 3. Decision

No decision this round: the round dir holds no measurements of an A and a B.

Decision: no view, no design decision is open in R-03 and there are no A and B measurements to compare.

## 4. Not observed

No recordings, scenario cards, survey or operator notes exist in R-03. Replaying recordings around
their worst moments (step 1) was not done. Every verdict rests on the still shots, `round.json`,
`screen-user.log` and the probes above. These parts of the heuristics are not observed:

- 8 The reader's time: no reader's time on a task. Next round: timed sessions on scenario cards
  (install, find a command, read one chapter to its end).
- 4 and 11 over time: motion was seen only as two shots 0.7 s apart, at load. Next round: a
  recording of the-state-space and the runner with no reduced-motion preference.
- 13 and 16 with a reader's task: only the screen-only user's five tasks, none of which uses the
  search. Next round: a search task (install, derive-suite) for the screen-only user and a session.
- 14 at the end of a real reading path: not observed. Next round: a session that reads to the last
  chapter.
- 15 for SVG text and colour in the graphs: axe does not check the SVG labels or the colours of the
  edges. Next round: a contrast check of the graph colours at 1:1 in both themes.
- Survey: none, so no second source for any verdict.
