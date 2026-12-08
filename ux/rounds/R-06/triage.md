# R-06 triage

priority = severity weight (S1 9, S2 3, S3 1) × frequency (pages affected ÷ 15) × confidence (2 when
two sources agree) ÷ cost (1 for every finding: this repository gives no effort-size estimates).

## Caveats

- No recordings, sessions or survey. Sources: the round measure and the screen-only user
  (`before/`, R-05 after: every baseline key holds), five screeners (`screeners/`), the heuristic
  reviewer (2 pass, 14 partial, 0 fail; UXF-059 to UXF-061) and the report reviewer ("not fit to
  send as is": measure `before/` again with the tool on disk, T22). `before/` was measured again
  with the tool that measures `after/`; `menu_stays_open` was added after that, and its value before
  (28) was taken by a probe with the same steps (`probe-menu-open.mjs` in the session's scratch,
  not kept).
- Two findings come from the round's own earlier changes: the Menu's fade let the page show through
  (UXF-061, from R-05), and a section followed from the Menu left it open (UXF-062, from R-04).
- No decision is open; UXF-048 was answered A in R-05.

## Ranking

| id | severity | pages | confidence | priority | set |
|---|---|---|---|---|---|
| UXF-061 the open Menu lets the page show through its foot | S2 | 15 | 2 (heuristic reviewer, typography) | 6.0 | yes |
| UXF-062 a section followed from the Menu leaves it open | S2 | 14 | 1 | 2.8 | yes, with UXF-061 (one change: the Menu) |
| UXF-059 a question with a word no section holds finds nothing | S2 | 15 | 2 (navigation, heuristic reviewer; report reviewer F6) | 6.0 | yes |
| UXF-019, UXF-060 disclosure boxes at 1.23 to 1.48:1, the package boxes with no mark that they open | S3 | 15 | 2 (colour, heuristic reviewer) | 2.0 | yes |
| UXF-032 controls under 44 px on a phone | S3 | 15 | 2 (mobile, blocks) | 2.0 | yes |
| UXF-018 tables squeezed or cut at 390 | S2 | 4 | 2 (mobile, blocks, report reviewer F5) | 1.6 | yes (the last of five) |
| UXF-054 Back from a hit shows no results | S3 | 15 | 2 | 2.0 | after R-06 (tie, the tables are S2) |
| UXF-063 short multi-word chips break | S2 | 9 | 1 | 1.8 | after R-06 |
| UXF-057 48 Tab stops to Next | S3 | 14 | 2 | 1.9 | after R-06 |
| UXF-039, 016, 027, 041 the runner | S2, S3 | 1 | 2 | 0.4 | after R-06 |
| UXF-040 the release list stops at v0.2.0 | S2 | 1 | 2 | 0.4 | after R-06 |
| UXF-064, 065, 066, 015, 020, 036, 050, 058 | S2, S3 | – | 1 to 2 | under 2 | after R-06 |

## Change set R-06 (five changes)

| finding | change | asset (refused the site before the fix: `red/test-before-fix.log`) | metric, before → after |
|---|---|---|---|
| UXF-061, 062 | the open Menu's cues are shadows of a scrolling box over its own ground, at top and foot; a link followed from it closes it | layout guard `menu-cue` (now asks for the shadows); round key `menu_stays_open` | `menu_stays_open` 28 → 0 |
| UXF-059 | when no section holds every word asked, the sections that hold the most of them, ranked by `search_part_score`; nav.js the same, with a line that says so | example 3 of `search_firsts` ("how fast is a world checked"), red without the fallback | first hit of "how fast is a world checked": none → the section |
| UXF-019, 060 | "On this page" and the release package boxes edged in the `edge` token; a package box shows a mark that it opens | layout guards `disclosure-edge` (2), `disclosure-mark` | `weak_edges` 56 → 0 |
| UXF-032 | below 30rem the Copy button, the search field, every button, the runner's field and the package summaries are 44 px tall | layout guard `tap-size`; round key `small_targets_390` | `small_targets_390` 93 → 0 |
| UXF-018 | each table cell carries its column's name; below 30rem a row stands as its cells, each under that name | rule `table-labels` (examples of `table_label_findings`), layout guard `table-stack` | `table_cut_390` 2 → 0 (pages at 390: 133062 → 137563 px, +3.4 %, the stacked tables) |

## Did the last change sets move their metrics?

| change | metric | moved |
|---|---|---|
| R-05 UXF-055 button ring | `focus_browser_ring` 0; the ring on the runner's controls (colour screener) | yes, holds |
| R-05 UXF-052 the bar keeps the place | `typing_scroll` 0 | yes, holds |
| R-05 UXF-043 questions | the R-04 questions first hit the right section (report reviewer F6); a question with a word no section holds found nothing | partly: UXF-059, fixed here |
| R-05 UXF-056 side column at 1024 | `side_cut_1024` 13; chapter 14 cut on 2 pages (report reviewer F2) | yes, 45 → 13; the rest is UXF-065 |
| R-05 UXF-051 the Menu's fade | the page showed through it (UXF-061) | made a defect; fixed here |

## Gate

`task check` exit 0 on the final tree (1822 `ok` lines; `search_firsts` 3 examples,
`table_label_findings` 2 examples pass; 3 of 3 realizations fresh). After: gates 0, axe 0,
screen-only user 48 of 48, `actions_max` 49, `looks_max` 10; the baseline's 26 keys hold against
`after/` (0 off). `pages_390_px` 133062 → 137563 (+3.4 %) and `longest_page_px` 16906 → 16983,
both inside their 5 %.

## After the round: release v0.5.0

UXF-040 was fixed at the release, outside the five changes: rule `unlisted-release` (red:
`red/build-unlisted-release.log`, v0.3.0.json and v0.4.0.json refused), then v0.3.0, v0.4.0 and
v0.5.0 listed in `tutorial_releases`. It moves no UI key but the page heights of what-changed; the
measure after it is `release/`.
