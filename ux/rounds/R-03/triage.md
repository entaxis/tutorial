# R-03 triage

priority = severity weight (S1 9, S2 3, S3 1) × frequency (pages affected ÷ 15) × confidence (2 when
two sources agree) ÷ cost (1 for every finding: this repository gives no effort-size estimates).

## Caveats

- No recordings, sessions or survey. Sources: the round measure and the screen-only user on
  v0.3.0 (`before/`), five screeners (`screeners/`), the heuristic reviewer (5 pass, 11 partial,
  0 fail) and the report reviewer ("not fit to send as is").
- The report reviewer found that the measure skipped SVG text and read CSS sizes (T2): the
  baseline's `small_text_runs` 0 was wrong; the corrected measure gives 2 runs (the state graphs at
  390x844, 9.53 px). Fixed in this round together with the labels (UXF-028), so the baseline does
  not move worse.
- Content changed in the same round (reader rounds r7 to r9, `records/eval/kpis.json`) and
  corrected two claims of v0.3.0 (a search of a composition, a search over a binding's faults).

## Ranking

| id | severity | pages | confidence | priority | set |
|---|---|---|---|---|---|
| UXF-024 endless motion, WCAG 2.2.2 | S1 | 2 | 2 | 2.4 | yes (S1) |
| UXF-023, 025 search misses install; mentions beat explanations | S2 | 15 | 2 | 6.0 | yes |
| UXF-022 tables cut with no cue; code cue faint (UXF-003 regressed) | S2 | 10 | 2 | 4.0 | yes |
| UXF-029, 030 narrow navigation: no "On this page", no current chapter | S2 | 14 | 1 | 2.8 | yes |
| UXF-028 graph labels 9.53 px on a phone | S2 | 1 | 2 | 0.4 | yes (with T2) |
| UXF-031 unnamed side landmarks, empty table header | S3 | 14 | 1 | 0.9 | with UXF-029 |
| UXF-032 tap targets 28 and 40 px (AA met) | S3 | 14 | 1 | 0.9 | R-04 |
| UXF-033 runner field and buttons: faint edges, default font | S2 | 1 | 2 | 0.4 | R-04 |
| UXF-017 making-of page 16,085 px (worse) | S2 | 1 | 2 | 0.4 | R-04 |
| UXF-026 "On this page" marks no section in view | S3 | 14 | 1 | 0.9 | R-04 |
| UXF-027 runner scenarios open with no expanded state | S3 | 1 | 1 | 0.07 | R-04 |
| UXF-034 to UXF-038 polish (copy failure, search width, type, colour, hashes) | S3 | – | 1 | – | R-04 |

## Change set R-03 (five changes)

| finding | change | asset (refused the site before the fix) | moved |
|---|---|---|---|
| UXF-024 | animations run only after "Play the counterexample" is turned on; the LIVE dot pulses only during a run | rule `endless-motion` | endless animations at load: 12 → 0 |
| UXF-023, 025 | the start page's sections in the index with their words; heading and glossary rank first; Back keeps the query | examples of `search_firsts` | first result for install, download, installation, getting started: "Before you start" (was none or another page); derive-suite, mutants, scenario, world: the explaining section |
| UXF-022 | tables get the code blocks' edge cue; the cue in the muted text colour | guard `table-scroll-cue` | cut blocks with a cue under 3:1: 210 → 0; least cue 4.64:1 |
| UXF-029, 030, 031 | "On this page" disclosure below 76rem; the chapter named under the bar below 64rem; named side landmarks; the menu opens on the current chapter | rules `section-list`, `current-chapter`, `named-aside` | axe best practice 15 → 0 (the empty table header: reader round) |
| UXF-028 | the graph keeps its drawing size and scrolls in a focusable canvas with a cue | rule `graph-label` | smallest graph label at 390x844: 9.53 → 14 px |

Tools (report reviewer): T1 build line, T2 rendered text size, T4 best-practice list, T8 Menu and
search in the screen-only tasks, T9 the screen-only user's counts in the baseline.

## Did the last change sets move their metrics?

| change | metric | moved |
|---|---|---|
| R-02 UXF-005 small type | `small_text_runs` 150 → 0 (HTML text) | yes; SVG text was outside the measure until T2 |
| R-02 UXF-008 search and menu | screen-only tasks reach chapters through Menu (12 runs) and search (8 runs) after T8 | yes |
| R-01 UXF-003 code scroll cue | the cue existed but measured 2.2 to 2.42:1 at 390 and 768 | partly; R-03 raised it to 4.64:1 and added tables |
| R-01 UXF-009 rail fade | the current chapter in view at 1024x768 (two R-03 sources) | yes; closed |

## Trade-off

`looks_max` of the screen-only user 9 → 10: next-chapter at 390x844 by pointer scrolls one more
screen to the pager, since a-first-system grew in the reader round (r7 to r9); install 7 → 8 for the
same reason on the start page. Decision id R-03 beside the baseline value.
