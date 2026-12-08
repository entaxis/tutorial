# R-04 triage

priority = severity weight (S1 9, S2 3, S3 1) × frequency (pages affected ÷ 15) × confidence (2 when
two sources agree) ÷ cost (1 for every finding: this repository gives no effort-size estimates).

## Caveats

- No recordings, sessions or survey. Sources: the round measure and the screen-only user on
  v0.4.0 (`before/`, the same values as R-03 `after/` on every key), five screeners
  (`screeners/`), the heuristic reviewer (4 pass, 12 partial, 0 fail; UXF-039 to UXF-044) and the
  report reviewer ("fit to send", with the caveats of its § 4).
- The two S1 findings come from the colour screener alone; both were checked in the source and
  the anchor one by a Tab probe (5 of 5 anchors of a-first-system focused at computed opacity 0).
  The heuristic reviewer's Tab walks read the outline, not the opacity, and passed them (T10).
- The measure gained five keys this round (`focus_unseen`, `section_unmarked`, `weak_edges`,
  `code_cut_390`, `longest_page_px`), taken on the unchanged v0.4.0 site into `before/`, so each
  change has a value before and after.

## Ranking

| id | severity | pages | confidence | priority | set |
|---|---|---|---|---|---|
| UXF-045 anchors at opacity 0 under focus, WCAG 2.4.7 | S1 | 15 | 2 | 18 | yes (S1) |
| UXF-046 graph edges 2.63:1 at opacity 0.8, WCAG 1.4.11 | S1 | 1 | 1 | 0.6 | yes (S1) |
| UXF-048 long code lines cut, 65 of 69 blocks at 390 | S2 | 14 | 2 | 5.6 | yes: design decision, B built |
| UXF-047 sections out of reach mid-chapter below 1216 px | S2 | 14 | 1 | 2.8 | yes |
| UXF-026 "On this page" marks no section in view | S3 | 14 | 2 | 1.9 | with UXF-047 |
| UXF-037, 049, 019, 033 edges of controls and code panels under 3:1 | S3 (033 S2) | 15 | 2 | 2.0 | yes |
| UXF-035 search field 134 px at 390 | S3 | 15 | 2 | 2.0 | R-05 (tie: the edges close four records) |
| UXF-051 Menu at 390 scrolls with no cue; chapter line | S3 | 15 | 2 | 2.0 | R-05 |
| UXF-036 typography polish (chip punctuation, long chip, edges) | S3 | 13 | 2 | 1.7 | R-05 |
| UXF-018 tables squeezed or cut at 390 | S2 | 4 | 2 | 1.6 | R-05 |
| UXF-032 tap targets under 44 px | S3 | 15 | 1 | 1.0 | R-05 |
| UXF-042 smooth scroll sweeps up to 6100 px | S3 | 15 | 1 | 1.0 | R-05 |
| UXF-043 a question in the search ranks "What" headings first | S3 | 15 | 1 | 1.0 | R-06 |
| UXF-050 typography polish (one-word lines, release titles) | S3 | 13 | 1 | 0.9 | R-06 |
| UXF-039 runner result over the names at 390, tap misses | S2 | 1 | 2 | 0.4 | R-05 |
| UXF-040 release list stops at v0.2.0 | S2 | 1 | 2 | 0.4 | R-05 |
| UXF-017 making-of page 16,808 px | S2 | 1 | 2 | 0.4 | R-06 |
| UXF-016, 027, 041 runner words and states | S2, S3 | 1 | 2 | 0.4 | R-05 with UXF-039 |
| UXF-015 teal carries several meanings | S2 | 1 | 2 | 0.4 | R-06 |
| UXF-010, 020, 034, 038, 044 | S3 | 1 | 1 to 2 | under 0.2 | R-06 |

## Change set R-04 (five changes)

| finding | change | asset (refused the site before the fix) | metric, before → after |
|---|---|---|---|
| UXF-045 | an anchor is drawn at opacity 1 when it or its heading has the focus | rule `focus-visible` with examples of `focus_findings` | `focus_unseen` 134 → 0 |
| UXF-046 | graph edges at opacity 1; the move colours and the broken state held at 3:1 on the graph's ground | rule `low-contrast`: `mark_pairs` with act_1 to act_4 and bad on surface, examples of `edge_findings` (the opacity the style sheet draws edges at) | least edge contrast 2.63 → 3.39:1 |
| UXF-047, 026 | the current chapter's sections listed under it in the list of chapters (side column, Menu); nav.js marks the section in view in every list of sections | rule `section-list` (`listed_findings`, examples); round key `section_unmarked` | `section_unmarked` 140 → 0 |
| UXF-037, 049, 019, 033 | an `edge` token (3:1 on every ground) for the Menu button, buttons and the runner's field; Copy edged in code-muted; code blocks edged in `code_edge`; the LIVE dot in the pill's ink; prose link underlines in the accent | layout guards `control-edge`, `code-edge`; rule `low-contrast` with the edge pairs | `weak_edges` 233 → 20 (left: 6 runner names, 14 release summaries, text-styled) |
| UXF-048 | decision: B wraps code lines below 30rem; A keeps them scrolling behind the edge cue | none until the answer | `code_cut_390` 65 (A); B is measured in R-05 (`build/site-b-r04`, `decision-b.css`) |

Tools: T11 (the round's own files no longer count as uncommitted), T12 (`longest_page_px`), T10
in part (`focus_unseen` reads opacity and the ring), T7 in part (the report's title names the
round). T3, T5, T6, T9, T13, T14 stay open.

## Did the last change sets move their metrics?

| change | metric | moved |
|---|---|---|
| R-03 UXF-024 endless motion | animations at load without reduced motion: 0 (blocks screener, heuristic reviewer) | yes, holds |
| R-03 UXF-023, 025 search | install, download find "Before you start" first (navigation screener) | yes, holds |
| R-03 UXF-022 table cue | cue present at 390 (typography screener); the cut columns remain (UXF-018) | cue yes; the cut is UXF-018 |
| R-03 UXF-029, 030, 031 | the disclosure, the chapter line, axe best practice 0 | yes; the disclosure is out of reach mid-chapter (UXF-047) |
| R-03 UXF-028 graph labels | 14 px at 390 (mobile screener) | yes, holds |

## Gate

`task check` exit 0 on the tree with the five changes (1816 `ok` lines, the new examples of
`focus_findings`, `edge_findings`, `listed_findings` among them). The red build before the
fixes: `red/build-rules-only.log` (21 findings). After: gates 0, screen-only user 48 of 48,
`actions_max` 49, `looks_max` 10, `longest_page_px` 16808 → 16906 (the inspect excerpt on
how-this-site-is-made grew with the rules), within its 5 % tolerance.
