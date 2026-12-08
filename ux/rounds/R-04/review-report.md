# R-04 before: report review

Verdict: fit to send, with the caveats of § 4. Default action: send it; put F1 (the runner's names
under its results on a phone) and F2 (the making-of page grew to 21 screens, UXF-017) into triage;
fix T9, T12 and T13 before the after measure, so the screen-only counts per task, the page heights
and axe's undecided contrast are held or named.

Inputs read: `before/report.md`, `round.json`, `round.log`, `screen-user.json`, `screen-user.log`,
`shots/`, `AGENTS.md`, `ux/README.md`, `ux/tool/round.mjs`, `ux/tool/screen-user.mjs`,
`ux/scenarios/*/task.json`, `ux/baseline.json`, `ux/findings/`, `rounds/trend.md`, R-03
`after/report.md`, `after/round.json`, `after/screen-user.json`, `review-report.md`, `triage.md`,
`site/style.css`, `site/nav.js`, `site/copy.js`. No recordings, survey or operator notes exist.
Probes ran in Chromium's headless shell through `slot` from the session's scratch directory
(scripts `recompute.mjs`, `probe.mjs`, `runner.mjs`, `axeinc.mjs`; not in the repository); their
shots are `shots/review-report-*.png`.

## 1. Are the numbers right and meaningful?

Recomputed from the 150 per-run records of `round.json`: every summary value matches. `gate_fails`
0, `user_scroll_x` 0, `layout_wider` 0, `hscroll` 0, `past_viewport` 0, `header_not_visible` 0,
`small_text_runs` 0, `min_font_px` 14, `axe_serious_or_critical` 0, `axe_nodes` 0 (60 axe runs),
`axe_best_practice` 0 (15 runs), `max_cls` 0, 150 runs, 15 pages. The screen-only user, recomputed
from the 48 runs of `screen-user.json`: 48 completed, `actions_max` 49, `looks_max` 10,
`hidden_focus` 0, no run over its limit. No number differs.

Every key of `ux/baseline.json` equals its value (11 keys of `all-runs`; `not_completed` 0,
`actions_max` 49, `looks_max` 10): the ratchet passes. Neither `report.md` nor `round.log` says so
(T7).

Against R-03 `after/`, run by run: 0 differences in 150 runs (every field, page heights and axe
included) and 0 in 48 screen-only runs (completion, actions, looks, path, steps, limit). R-03 after
measured 15b6f84 with 148 uncommitted files; R-04 before measures ed09245 (tag v0.4.0, the R-03
commit), with the same `style.css` hash `732f264d739a2b6a`. This round's before is R-03's
after; no change is attributed to it. Its "uncommitted files 1" is the round's own output,
`?? ux/rounds/R-04/` (T11).

| metric | this round | meaning holds? |
|---|---|---|
| `small_text_runs`, `min_font_px` | 0, 14 | Yes for the closed page: the T2 fix holds (every element with text, SVG text at its scale on screen). The state graphs keep 14 px labels at 390x844 in a canvas that scrolls (496 px in 348 px) and takes ArrowRight. Open states are outside the scan (T3); probed: menu open (16 states), search results, "On this page" open, the graph playing: least text 14 px everywhere. |
| `gate_fails`, `hscroll`, `past_viewport` | 0 | For the closed page at load (T3) and the right edge of the viewport only (T6). Probe of every element's own box at 390, 768 and 1280: past their box only the hero's decorative grid (`.hero::before`, clipped by `html { overflow-x: clip }`) and the chapter title of the bar's "Chapter" line on 2 pages at 390 (cut with an ellipsis, by design). The runner after a run draws text over its controls at 390 (F1), which no gate can see. |
| `header_not_visible` | 0 | It cannot fail for a header at the top of the document (T5). Probe: the header stays at top 0 mid-page on 15 pages at 1280, 768 and 390; `scroll-padding-top` 88 and 120 px against a bar of 63 and 99 px, so all 67 heading anchors land below the bar at each size. |
| `axe_*` | 0 | Violations only, for the closed page at the gating sizes. Axe leaves `color-contrast` undecided ("incomplete") on 2,242 elements at 1280 light, against 2,660 it passes: 2,043 in code blocks and 118 table cells (the scroll cues are background gradients), 41 in the state graphs, 28 list items, the start page's hero (a pseudo-element under it) and the runner's header; 8,226 element-runs in 54 of 60 axe runs. The round drops incomplete results (T13), so 0 holds no contrast verdict for code and tables; the production's rule `low-contrast` holds their declared colour pairs instead. Probes: 0 WCAG violations in 90 runs at 1440, 1024 and 768, in the open menu (16 states), open search, open "On this page", the graph playing, and the runner after a run at 5 sizes; 0 best-practice violations at 390 light and 1280 dark. |
| `max_cls` | 0 | Taken 400 ms after load, with reduced motion and no interaction; it cannot move. |
| screen-only 48 of 48 | completed | 24 distinct runs shown twice: light and dark are equal by construction (0 of 24 pairs differ). Zero headroom: `next-chapter` by pointer 1 of 1 and `search` by pointer 14 of 14, 4 runs each. The keyboard never takes the skip link: `next-chapter` at 1280 spends 49 of 60 on the bar (7), 14 rail links, 5 heading anchors, 18 stops of 9 code blocks (Copy and the block), 2 links in the text, the pager and Enter. Keyboard runs scroll by looks that cost no action (`install` keyboard: 3 actions and 4 or 8 looks, T14). |
| `actions_max`, `looks_max` | 49, 10 | Maxima over 48 runs, each held by one task (`next-chapter` keyboard at 1280; `next-chapter` pointer at 390). Any other task can take more actions up to its limit, and more looks without bound, and the baseline does not move (T9). |
| `hidden_focus` | 0 | It means "the focused control is in view and not covered", not "a ring is drawn" (T10). Probe: 48 Tab and Shift+Tab walks over 6 pages at 1280 and 390, both themes, 1,752 stops: every stop draws an outline; least contrast with the ground behind it 3.03:1 (light), 8.54:1 (dark); no stop hidden; none under the bar but code blocks taller than the screen, whose sides stay in view. |
| `page_height` | not reported | In each run of `round.json`, in no summary line, column, trend row or baseline key (T12). `how-this-site-is-made` at 1280: 15,415 px (R-01 before), 16,085 (R-02 after), 16,808 (R-03 after, R-04 before), 21.0 screens; at 390: 18,336 px, 21.7 screens. |

## 2. Findings the report misses

| # | finding | open record | class, severity (suggested) | heuristic | evidence | metric it would move |
|---|---|---|---|---|---|---|
| F1 | At 390x844, once "Run them in this page" has run, each row's result "passed · same as the command line" (246 px) takes the row's third column; the scenario names (50 to 76 px wide now) break at their hyphens over 4 to 5 lines, and the result is drawn across them. On the line the result crosses, a tap past the first 24 px of a name hits the result, not the button (a tap at three quarters of the second name leaves its steps as they were; at 1280 the same tap closes them). Both themes. Before the run each name fits on one line; at 768 and wider nothing overlaps. Axe finds 0. | none | layout, S2 | 6, 15 | `runner.json`, `axeinc.json`; `shots/review-report-runner-ran-390x844-light.png` | none: a measured runner state after a run (T3), an overlap check (T6) |
| F2 | The making-of chapter grew again: 16,808 px at 1280 (21.0 screens), 18,336 px at 390 (21.7 screens); the record says 19 screens and 16,085 px. One code block at 390 is 2,132 px tall, 2.5 screens of one listing. | UXF-017 (S2) | noise, S2 | 8 | `round.json` `page_height` of R-01 to R-04; `shots/review-report-making-of-block-focused-390x844-light.png` | `page_height` once reported and held (T12) |
| F3 | A failed copy at 390: "Not copied: the text is selected, copy it with your keys" is drawn over the bar's "SH" label in two lines, and goes after 2.5 s while the text stays selected. At 1280 it fits. | UXF-034 (S3) | copy, S3 | 6, 15 | `shots/review-report-copy-fail-390x844-light.png` | none |
| F4 | Still as recorded, checked this round: the sticky "On this page" at 1280 and 1440 marks no section in view (UXF-026); the search field is 134 px wide at 390 (UXF-035); Copy buttons 28 px tall on 69 blocks, the search field 40 px (UXF-032; the runner's scenario names are 16 px tall at 390, not in that record; axe's `target-size` passes them by spacing); the runner's names have no `aria-expanded` (UXF-027); the last chapter ends on Previous only (UXF-010); a comma opens a line after a chip (UXF-036, `before/shots/the-state-space--390x844--light.png`); in dark the LIVE dot does not show in its pill (UXF-037, `before/shots/run-it-in-your-browser--1280x800--dark.png`). | UXF-010, 026, 027, 032, 035, 036, 037 | as recorded | – | `targets.json`, `toc.json`, `search.json`, `runner.json` | none |

Checked and clean, though the measure cannot see it: the fixes of R-03 hold. No animation runs at load
on any of 15 pages without reduced motion; "Play the counterexample" starts 11 and turning it off
stops all (UXF-024). The open menu at 390 and 768 starts on the current chapter, in view and
focused; Escape returns focus to Menu (R-03 F5). "install" and "download" find "Before you start"
first, "derive-suite" the explaining section first of 4; Enter lands the heading below the bar;
Back brings the query back (UXF-023, UXF-025). "On this page" opens at 390 and 1024 with every
link in view (UXF-029). The publish operation is listed once (UXF-006). No console error at load on
15 pages; the runner confirms 3 of 3 rows at 5 sizes.

## 3. Tool defects

R-03's defects, checked against this round's tools and output:

| id | state | evidence |
|---|---|---|
| T1 build line | fixed, holds | `report.md` line 7 names commit, uncommitted count and style hash; but see T11 |
| T2 rendered text size | fixed, holds | `round.mjs` lines 57–81; graph labels 14 px at 390 by probe and by the measure |
| T3 closed page at load only | still holds | lines 114 and 123–124; new inputs: F1, and the graph's Play control, `display: none` under reduced motion (`style.css` lines 922–924), so no shot, axe run or scan ever renders it |
| T4 best-practice list | fixed, holds | lines 205–207; the section reads "none" |
| T5 header at scroll 0 | still holds | lines 82–89 |
| T6 right edge only | still holds | lines 51–56; inputs: F1 and F3 (text over text inside the viewport) |
| T7 report contents | partly fixed | empty sections now say "none" (line 176); still no baseline or last-round column, no baseline verdict (lines 212–234 print problems to stderr only), no worst moments, no contact sheet, no missing inputs, no open findings; the title names the subdirectory, "# before measure" (line 179), not the round |
| T8 Menu and search in tasks | fixed, holds | Menu used in 12 runs, search in 8 |
| T9 screen-only counts | partly fixed | the baseline holds `not_completed`, `actions_max`, `looks_max`, but as maxima over 48 runs (`screen-user.mjs` lines 354–355); no value per task, no `hidden_focus` key, no limit on looks (a task's `limit` has `pointer` and `keyboard` only, lines 34–35) |
| T10 focus indicator | still holds | lines 199–209 |

New:

- T11. `ux/tool/round.mjs` line 155 counts the lines of `git status --porcelain` for the whole
  worktree. Input: this round, where the only line is `?? ux/rounds/R-04/`: the measure counts its
  own output as 1 uncommitted file (a directory is one line, whatever it holds: 399 files now), and
  a change to `site/` cannot be told from round files (R-03 after: 148).
- T12. `ux/tool/round.mjs` line 99 records `page_height`, but no summary key (lines 152–172), no
  report column (line 193), no trend column and no baseline key carry it. Input:
  `how-this-site-is-made` grew 15,415 → 16,808 px across four rounds with every check green, while
  closed UXF-006 names "page_height of how-this-site-is-made in the round measure" as its asset.
- T13. `ux/tool/round.mjs` lines 135–137 keep axe's `violations` and drop its `incomplete`
  results, which name nothing in the report or the summary. Input: `how-this-site-is-made.html` at
  1280x800 light: `color-contrast` undecided on 869 elements, passed on 215 ("background color could
  not be determined due to a background gradient", the code blocks' scroll cues); 2,242 elements over
  the 15 pages. Beside it: on `file://` axe's style-sheet preload is refused (origin `null`) and
  logs 2 console errors per axe run; no rule of the round's tags needs it (`css-orientation-lock`
  is `experimental`), but a console check of the measured pages would count axe's errors.
- T14. `ux/tool/screen-user.mjs` line 299 takes a look toward the target in keyboard mode too, at no
  action. A keyboard-only reader scrolls with keys. Input: task `install` by keyboard, 3 actions and
  8 looks at 390x844; the 8 screens of the start page cost no action.
- T15. `ux/README.md` line 117 says task `search` lists the section second of 4 results ("on
  v0.3.0"); since R-03 it is first of 4 (`search.json`). Not a code defect; a stale fact a
  reviewer reads as the expected value.

## 4. Caveats to send with the round

- No recordings, sessions, survey or operator notes, and no L4 or L5: the round is the measure and
  the bot alone.
- R-04 before is R-03 after, run for run, on the committed v0.4.0 tree. No change is attributed to
  it; "uncommitted files 1" is the round dir itself.
- Every measured state is a closed page at load with reduced motion. The menu, search, "On this
  page", Copy, the graph's Play and the runner after a run were checked only by this review's
  probes; F1 lives there.
- Screen-only 48 of 48 is 24 distinct runs. Two tasks have no headroom by pointer. Keyboard counts
  pass over the skip link and scroll for free. Only the maxima are ratcheted.
- Axe's 0 is violations only: its contrast check stays undecided for every code block and table
  (2,242 elements at 1280 light), held by the production's `low-contrast` rule, not by the measure.
- Page heights are measured and held by nothing: the making-of chapter is 21 screens.

## 5. Decision

No decision this round: the round dir holds one version, measured once.

Decision: no view, no A/B measurement is open in this round.
