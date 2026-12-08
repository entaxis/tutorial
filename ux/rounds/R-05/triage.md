# R-05 triage

priority = severity weight (S1 9, S2 3, S3 1) × frequency (pages affected ÷ 15) × confidence (2 when
two sources agree) ÷ cost (1 for every finding: this repository gives no effort-size estimates).

## Caveats

- No recordings, sessions or survey. Sources: the round measure and the screen-only user on A
  (`before/`, R-04 after: every baseline key holds) and on B (`before-b/`, the decision of
  UXF-048), five screeners (`screeners/`), the heuristic reviewer (A: 2 pass, 14 partial, 0 fail;
  UXF-052 to UXF-054) and the report reviewer ("not fit to send as is": the decision must name
  B's page heights at 390, now the key `pages_390_px`).
- The decision is answered A (`decision.md`): no step of the order separates A and B, B makes
  `looks_max` worse, and the reviewers split on the same facts.
- The round tool changed (T7, T16, T17, T19, T21 of the report reviewer, and two keys for this
  round's changes): `before/` was measured again with it, so before and after use one tool.
  `weak_edges` now reads the box a control draws (a summary's details) at both gating sizes and
  leaves out controls that draw no box; `focus_unseen` counts stops; new `focus_browser_ring`,
  `pages_390_px`, `typing_scroll`, `side_cut_1024`.
- One finding was caused by R-04: the sections added to the list of chapters (UXF-047) push
  chapters 12 to 14 out of the side column's view at 1024x768 (UXF-056).

## Ranking

| id | severity | pages | confidence | priority | set |
|---|---|---|---|---|---|
| UXF-055 runner buttons keep the browser's 1 px ring | S1 | 1 | 2 (screener, probe) | 1.2 | yes (S1) |
| UXF-052 typing in the bar, or Escape from Menu, scrolls the page | S2 | 15 | 2 (heuristic reviewer, navigation screener) | 6.0 | yes |
| UXF-043 a question in the search loses its subject | S2 (raised from S3: the scenario section scores 0) | 15 | 2 (navigation screener, R-04 heuristic reviewer) | 6.0 | yes |
| UXF-056 chapters 12 to 14 out of view at 1024x768 | S2 | 14 | 2 (typography, navigation) | 5.6 | yes |
| UXF-051, UXF-035 the bar and Menu at 390 (also the Menu's section rows at 16 px) | S3 | 15 | 2 | 2.0 each | yes (one change) |
| UXF-032 tap targets under 44 px | S3 | 15 | 2 | 2.0 | R-06 |
| UXF-019 card, pager and package edges | S3 | 15 | 2 | 2.0 | R-06 |
| UXF-036 typography polish | S3 | 13 | 2 | 1.7 | R-06 |
| UXF-018 tables at 390 | S2 | 4 | 2 | 1.6 | R-06 |
| UXF-054 Back from a hit shows no results | S3 | 15 | 1 | 1.0 | R-06 |
| UXF-057 48 Tab stops to Next | S3 | 14 | 2 | 1.9 | R-06 |
| UXF-039, 016, 027, 041 the runner | S2, S3 | 1 | 2 | 0.4 | R-06 |
| UXF-040 the release list stops at v0.2.0 | S2 | 1 | 2 | 0.4 | R-06 |
| UXF-048 code lines cut at 390 | S2 | 14 | 2 | 5.6 | answered A; open for a new B |
| UXF-053 (B only), UXF-058 polish | S3 | – | 1 | – | – |

## Change set R-05 (five changes)

| finding | change | asset (refused the site before the fix) | metric, before → after |
|---|---|---|---|
| UXF-055 | `button:focus-visible` and `input:focus-visible` draw the site's 2 px accent ring | rule `focus-visible`, examples of `ring_findings`; it failed 8 scenarios of tutorial/Production before the fix (`red/test-search-before-fix.log`) | `focus_browser_ring` 18 → 0 |
| UXF-052 | `html:has(.top :focus) { scroll-padding-top: 0 }` | layout guard `bar-keeps-place`; round key `typing_scroll` | `typing_scroll` 56 → 0 |
| UXF-043 | the common words of English are left out of a query unless it holds nothing else, in `search_find` and nav.js (the index script carries the list) | example 3 of `search_firsts` ("what is a scenario", "how is a world checked"), red without the filter (`red/test-search-before-fix.log`) | first hit of "what is a scenario": the Lean chapter → scenarios-and-tests.html |
| UXF-056 | between 64rem and 76rem the list of chapters is set closer | layout guard `side-fit`; round key `side_cut_1024` | `side_cut_1024` 45 → 13 (chapter 14 in the fade, 13 pages) |
| UXF-051, 035 | below 30rem the Menu button shows its mark alone; the chapter line on the page's ground, wrapping; the open menu fades where it scrolls on; its section rows at 14 px | layout guards `bar-room`, `menu-cue` | search field at 390: 134 → 185 px wide |

## Did the last change sets move their metrics?

| change | metric | moved |
|---|---|---|
| R-04 UXF-045 anchors | `focus_unseen` 0 (screener: the anchor ring at 3.25:1 under focus) | yes, holds |
| R-04 UXF-046 graph edges | least edge 3.39:1 (colour screener) | yes, holds |
| R-04 UXF-047, 026 sections | `section_unmarked` 0; the sections in the Menu and the side column (navigation screener) | yes; it pushed chapters out of view at 1024 (UXF-056, fixed here) |
| R-04 edges | `weak_edges` (old reading) 20; the Copy, Menu and code edges hold (colour screener) | yes; the release boxes and "On this page" were outside the old reading (T19) |

## Gate

`task check` exit 0 on the final tree (no FAIL; `ring_findings` 4 examples, `search_firsts` 3
examples pass; 3 of 3 realizations fresh). After: gates 0, screen-only user 48 of 48, `actions_max`
49, `looks_max` 10. The ring rule was widened to fields in the build step: the first after-measure
found 4 stops on the runner's card field with the browser's ring (`focus_browser_ring` 4), so
`input:focus-visible` joined the rule and the measure was taken again.

The round tool's typing probe first used `page.click()`, which scrolls a sticky field into view
by itself (413 px at 1280, 451 px at 390, on both sites); it now clicks at the field's place, as a
reader does, and before and after were measured with that.
