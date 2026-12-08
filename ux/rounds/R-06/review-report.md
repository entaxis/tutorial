# R-06 before: report review

Verdict: not fit to send as is. Every number is right, and R-06 before is R-05 after run for run;
but the tool changed after it measured (two keys of this round, `small_targets_390` and
`table_cut_390`, have no before value), `side_cut_1024` 13 reads as 13 cut chapters where 2 are cut,
and the measure misses one S2 the Menu has had since R-04 (F1). Default action: measure `before/`
again with the `round.mjs` now on disk (as R-05 did), then send with the caveats of § 4 and F1.

Inputs read: `AGENTS.md`, `ux/README.md`, `ux/tool/round.mjs`, `ux/tool/screen-user.mjs`,
`ux/scenarios/*/task.json`, `ux/baseline.json`, `ux/findings/` (UXF-001 to UXF-058; UXF-059 to
UXF-061 were filed at 09:56, during this round, and not read), `rounds/trend.md`; R-06 `before/`
(`report.md`, `round.json`, `round.log`, `screen-user.json`, `screen-user.log`, `shots/`); R-05
`after/`, `triage.md`, `decision.md`, `review-report.md`; R-04 `review-report.md`; `site/` (`nav.js`,
`style.css`). No recordings, survey or operator notes exist. Probes ran in Chromium's headless shell
through `slot` (`recompute.py`, `jumps.mjs`, `focus.mjs`, `probe.mjs`, `side.mjs`, `search.mjs`,
`open.mjs` in the session's scratch directory, not in the repository); their shots are
`shots/review-report-*.png`. Clicks were made at coordinates, not by `page.click()`.

## 1. Are the numbers right and meaningful?

Recomputed from the per-run records (150 runs of `round.json`, 48 of `screen-user.json`): all 23
numeric summary keys and all 7 screen-only keys match. No number differs.

- Against R-05 `after/`, run by run: 0 differences in 150 runs (every field but `shot`) and 0 in 48
  screen-only runs; `report.md` differs in its title, the baseline line and `uncommitted files` only.
  Same commit `ed09245`, same `style.css` hash `59d3ce291f849d73`. The count 55 → 56 is not the
  site: every file of `site/` was last written at 09:35:44, before both measures (R-05 after 09:40,
  R-06 before 09:46); a tracked record first changed in between (`ux/findings/UXF-035.md`, closed
  at 09:41). No change is attributed between R-05 after and R-06 before.
- Ratchet against `ux/baseline.json` (R-05 after values): every key at its value; `report.md` says
  "every key holds", and so does my comparison.
- Gates: `gate_fails` 0; `axe_serious_or_critical` 0 and `axe_nodes` 0 over 60 axe runs;
  `axe_best_practice` 0 over 15 runs; `small_text_runs` 0, `min_font_px` 14; `max_cls` 0; screen-only
  48 of 48 completed, `hidden_focus` 0, no run over its limit.

The keys, judged against what their names say for this round:

| key | value | means what its name says? |
|---|---|---|
| `side_cut_1024` | 13 | No. It counts a chapter link whose box (with its .17rem padding) reaches the top of the 36 px fade (`round.mjs` lines 128 to 136). On 10 of the 13 pages chapter 14's text ends 2.1 px above the fade (its box 0.8 px into it), on developer-tools 0.3 px into it (box 3.2 px), each in a column that does not scroll: 11 readable. Chapter 14 is cut on 2 pages: how-this-site-is-made (text 44 px past the fade's top, the column scrolls) and the-state-space (15 px). `side.mjs`; `shots/review-report-side-1024x768-light.png` (a-first-system, whole) |
| `weak_edges` | 56 | Yes, for what it reads; two kinds of box. 42 at 390x844: "On this page" (`details.page-toc`, 1.23:1 light, 1.48:1 dark) on 14 chapters and the 7 package boxes of what-changed (`details.rel-pkg`, 1.28:1, 1.37:1), per theme; 14 at 1280x800: the package boxes. A run lists at most 6 (line 162): on what-changed 1 of 7 (1280) and 2 of 8 (390) go unnamed in `report.md`. Boxes drawn by links (the pager, the start page's cards: UXF-019) are outside its selector (line 112). |
| `focus_unseen` | 0 | Partly. Counted by stop since R-05. A ring cut by a scrolling ancestor counts as drawn (line 224): 260 stops at 1280x800, 16 to 21 per chapter on 14 chapters, have the left and right sides of their ring cut by `aside.side` or `aside.toc`; at 1024x768 260 too, by `aside.side` (`focus.mjs`). The walk runs at 1280 only; my walk at 390x844 (335 stops) finds 0 unseen, 0 cut, 0 under the bar. |
| `section_unmarked` | 0 | No, below 1024 px. True when any `a[aria-current][href^="#"]` is in the DOM (line 201). Halfway down, at 390x844 and 768x1024, 0 of 14 chapters show a marked link on screen (the marks sit in the closed Menu, the closed "On this page" at the chapter head, the hidden side column and the hidden "On this page" column); at 1024x768 and 1280x800, 14 of 14. R-05's F6 (what-changed at 1024, mark below the column's fold) no longer shows: `shots/review-report-mid-what-changed-1024x768-light.png`. |
| `typing_scroll` | 0 | Yes. Also checked: Escape from the open Menu mid-chapter at 390 keeps scrollY (2244 → 2244, Menu opened by tap or by Enter), and Back from a search hit lands at the scrollY left (2500): UXF-052's other two paths hold. |
| `code_cut_390` | 65 | Yes, at 390 light. 45 blocks scroll sideways at each of 768, 1024, 1280 and 1440, both themes (`code_cut` of those runs), in no key. |
| `pages_390_px` | 133,062 | Yes, as a sum. Its tolerance (5 %, 6,653 px) is more than the whole height at 390 of 4 of the 15 pages (functions-and-unknowns 3,882, what-is-entaxis 5,638, entaxis-and-lean 5,831, run-it-in-your-browser 6,092): one page may grow by that much and the key holds. |
| `longest_page_px` | 16,906 | Yes, at 1280 (how-this-site-is-made); the same page is 18,434 px at 390. |
| screen-only `actions_max`, `looks_max` | 49, 10 | Maxima over 48 runs (T9): 49 is next-chapter by keyboard at 1280, 10 next-chapter by pointer at 390. The pointer runs of `search` (14 of 14) and `next-chapter` (1 of 1) sit at their limit; the keyboard runs of `search` (17, 21) could rise to 49 with the key unmoved. |
| `small_targets_390`, `table_cut_390` | absent | Not in this measure (T22). The rules of the `round.mjs` on disk, run by me on the same site at 390x844 light: 93 controls under 44 px (the search field 185x40 on 15 pages, Copy buttons 63x28, the runner's scenario names 16 px tall), and 2 tables that scroll (how-this-site-is-made 590 px in a 348 px box; the-state-space 354 px in 348 px). Their meaning: T23, T24. |

## 2. Findings the report misses

| # | finding | open record | class, severity (suggested), found_on | evidence | metric it would move |
|---|---|---|---|---|---|
| F1 | At 390x844 and 768x1024 a tap on a section row of the open Menu scrolls the page to that section behind the Menu and leaves the Menu open over it: the reader sees the same list with the bold mark moved to the row tapped, and the section only after a second tap on the Menu button. Escape then does nothing: the tap left focus on the page body, and nav.js closes on Escape only from inside the Menu. Under the Menu the heading lands right (top 120 px, bar bottom 99 px). Since R-04 (UXF-047 put the sections in the Menu); nav.js closes the Menu on Escape, the button, a focus or a tap outside it, never on a link inside it. | none | navigation, S2, A | `jumps.mjs`; `shots/review-report-menu-section-jump-390x844-light.png`, `review-report-menu-section-jump-768x1024-light.png` | none: no measured state opens the Menu, and no screen-only task goes to a section (T27) |
| F2 | At 1024x768 chapter 14 is cut on 2 pages, not 13: on how-this-site-is-made its text ends 44 px past the fade's top (the column scrolls), on the-state-space 15 px. | none (UXF-056 closed) | layout, S3, A | `side.mjs`; `shots/review-report-side-how-this-site-is-made-1024x768-light.png`, `review-report-side-the-state-space-1024x768-light.png` | `side_cut_1024`, once read by text (T25) |
| F3 | Seen again: the side column and the "On this page" column cut the left and right sides of the focus ring of their links, 260 stops at 1280 and 260 at 1024 (16 to 21 per chapter, 14 chapters). | UXF-058 | as recorded | `focus.mjs` | `focus_unseen`, once it checks clipping (T17) |
| F4 | Targets at 390 the new key does not read: the Menu's rows (244 of 334 rows on 15 pages under 44 px: chapter rows 40 px, section rows 34 px), the "On this page" rows (64 rows of 37 px), the home link "entaxis tutorial" (102x31, the cue of two screen-only tasks), the skip link (120x29). | UXF-032 (Copy and search field); the Menu and "On this page" rows in no record | affordance, S3, A | `probe.mjs` | `small_targets_390`, once it reads them (T23) |
| F5 | Tables at 390 squeeze more than they scroll: entaxis-and-lean in three columns of 106, 111 and 132 px with a row 438 px tall; what-changed 106, 130 and 112 px with a 162 px row; the sources table of how-this-site-is-made 590 px wide in a 348 px box. No word breaks inside a cell but two hyphenated ones in what-you-can-do ("one-change", "long-running"). | UXF-018 | as recorded | `probe.mjs` | `table_cut_390` sees the last only (T24) |
| F6 | "how does the model checker work", named in the title of UXF-043 (closed in R-05), still says "No section matches": "how", "does" and "the" are dropped as common words, and "work" must then match too. The subject alone, "model checker", puts "Where each is ahead" (the Lean chapter) first, not the state-space chapter, whose lead explains it. The other 7 questions of UXF-043's metric now put the subject's first section first. | none (UXF-043 closed) | engine, S3, A | `search.mjs` at 1280x800 | none: the examples of `search_firsts` hold 2 questions |
| F7 | Still as recorded: Back from a search hit puts "derive-suite" back in the field with its results closed and focus on the page body (UXF-054); what-changed lists v0.2.0 and v0.1.0 while `records/releases/` holds v0.3.0 and v0.4.0 (UXF-040). | UXF-054, UXF-040 | as recorded | `probe.mjs`; `shots/review-report-search-back-1280x800-light.png`; `site/what-changed.html` | none |

## 3. Tool defects

R-05's defects, against the tools that measured R-06 before:

| id | state | evidence |
|---|---|---|
| T3 closed page at load | holds | the halfway scroll, the Tab walk and the typing probe are the only states past load (`round.mjs` lines 173 to 238); the open Menu, the open search panel, "On this page" open, the runner after a run and a playing graph are never measured; new input: F1, and F4's rows, which have no box when `small_targets_390` reads the page. Probed by me in those states (Menu open, search panel open with 10 hits, "On this page" open; 390x844 both themes, the panel at 1280x800 too): axe 0 violations, 0 texts under 14 px, the panel inside the window (`open.mjs`) |
| T5 header at scroll 0 | holds | lines 82 to 89 run before any scroll |
| T6 right edge only | holds | line 55 |
| T7 report contents | partly fixed | the baseline verdict is in `report.md` now (line 353); still no section for `typing_scroll` and `side_cut_1024` though README says `report.md` names "the runs behind each key" (the 13 runs of `side_cut_1024` are in `round.json` only); no screen-only numbers, no baseline or last-round column, no per-run column for the keys added since R-04 |
| T9 screen-only maxima | holds | `screen-user.mjs` lines 354, 355; input: § 1, the keyboard runs of `search` |
| T13 axe incomplete dropped | holds | lines 271 to 273 keep `violations` only |
| T14 keyboard looks free | holds | `screen-user.mjs` line 299; input: `install` by keyboard at 390, 3 actions and 8 looks |
| T16 build line | partly fixed | the site directory is named (line 292), printed "site site" (line 345); the site is still identified by `style.css` alone (line 293): a change to a page, `nav.js` or `search-index.js` leaves commit, hash and the count of uncommitted files unchanged (`site/` files are among the 56 already), and the count moved 55 → 56 here for a finding record |
| T17 focus walk | partly fixed | counted by stop (line 229); a ring cut by a scrolling ancestor still counts as drawn (line 224; input F3); 1280 only (line 264) |
| T18 section mark | holds | line 201; README now says "seen or not"; input: § 1, 0 of 14 chapters with a mark on screen at 390 and 768 |
| T19 weak edges | fixed, one gap | both gating sizes (line 311), a summary by its details (line 113), no-box controls left out (line 120); links drawn as boxes still outside (line 112: pager, cards, UXF-019); each run names 6 boxes at most (line 162) |
| T20 code cut | holds | line 95 and line 310: 390 light only; 45 blocks at each other width in no key |
| T21 page height | fixed | `pages_390_px` (line 313); its tolerance is in § 1 |

New:

- T22. `ux/tool/round.mjs` and `ux/README.md` changed after this measure (09:46:51 and 09:46:55;
  `report.md` and `round.json` written at 09:46:00): the keys `small_targets_390` and
  `table_cut_390` (lines 137 to 147, 164 to 166, 318, 319, 397 to 403) are in the tool and the README
  and in neither `before/round.json`, `before/report.md` nor `ux/baseline.json`, and the measure
  records no version or hash of the tool that wrote it. Input: `R-06/before/round.json` `summary`
  against `round.mjs` lines 288 to 320. An after measured with the tool on disk has nothing to
  compare these two keys with unless before is measured again.
- T23. `ux/tool/round.mjs` lines 137 to 145: `small_targets_390` reads buttons, fields, summaries,
  the pager and the cards; its comment says a link inside a line of text is left out, but it leaves
  out every other link too: the Menu's chapter and section rows (40 and 34 px), the "On this page"
  rows (37 px), the home link (31 px), the skip link (29 px); and it reads the closed page, where the
  Menu's and "On this page"'s rows have no box (T3). It reads the height only; WCAG 2.5.5 asks 44 by
  44 (no control of its selector differs by width on this site). Input: F4, a-first-system at
  390x844 light.
- T24. `ux/tool/round.mjs` line 147: `table_cut_390` counts tables wider than their box. UXF-018,
  the record it is named for, is about tables squeezed into narrow columns; a squeezed table counts
  0, and a fix that gives the columns a floor (and so a sideways scroll) raises the key. Input: F5,
  entaxis-and-lean (0, a 438 px row) and the-state-space (1, 6 px).
- T25. `ux/tool/round.mjs` lines 128 to 136: `side_cut_1024` takes a link's box, padding included,
  for its text. Input: § 1 and F2; 11 of its 13 are readable. UXF-056's closing note ("chapter 14
  ends inside the bottom 36 px fade on 13 pages") repeats the key's reading.
- T26. `ux/tool/round.mjs` line 345 prints the build as "site site": the label and the value of the
  site's path. Cosmetic; it reads as a doubled word in every `report.md` since R-05.
- T27. `ux/scenarios/`: no task goes to a section within a chapter (by the Menu's section rows, "On
  this page" or the column), the navigation UXF-026, UXF-029 and UXF-047 added. Input: F1, which
  a task "from mid-chapter at 390, open a section by the Menu" would fail (the target is covered at
  its centre, `screen-user.mjs` line 109).

## 4. Caveats to send with the round

- No recordings, sessions, survey or operator notes, and no L4 or L5.
- R-06 before is R-05 after, run for run: no change is attributed between them.
- `before/` lacks `small_targets_390` and `table_cut_390`; measure it again with the current tool
  before an after is compared on them (T22). On this site by the current rules: 93 and 2.
- `side_cut_1024` 13 is 2 chapters cut and 11 readable (T25).
- `section_unmarked` 0 says the DOM marks a section; below 1024 px no mark is on screen mid-chapter
  unless the reader opens the Menu.
- `focus_unseen` 0 is at 1280 only and takes a cut ring as drawn (260 cut stops).
- `weak_edges` 56 is the R-05 reading of the R-05 after site, not comparable with R-04's 20.
- Every measured state is a closed page at load, plus the halfway scroll, the Tab walk at 1280 and
  the typing probe; the open Menu, where F1 is, is in none.
- UXF-059 to UXF-061 were filed during this round; the records named here are those before it.

## 5. Decision

No decision this round: `before/` holds one version, R-05 after run for run, and no A or B was
measured.

Decision: no view, no decision is open in R-06: before/ holds one version (R-05 after, 0 of 150 runs and 0 of 48 screen-only runs differ) and no B was measured.
