# R-01 triage

priority = severity weight (S1 9, S2 3, S3 1) × frequency (pages affected ÷ 15) × confidence (2 when
two sources agree) ÷ cost. Cost is 1 for every finding: this repository gives no effort-size
estimates, so the formula ranks by severity, frequency and confidence alone.

## Caveats

- The round has no recordings, scenario cards, survey or operator notes (a static docs site, no
  people). Sources are the round tool, five screeners (visual lenses, haiku) and the two reviewers.
- The first measure (round tool v1) had four defects the report reviewer named (T1 to T4: a
  past-viewport filter that could not fire, pseudo-elements unseen, layout width taken for scroll,
  axe missing at 390x844 dark) and no build identity (T10). The tool was fixed before the numbers
  below; v1's numbers are not used.
- UXF-009 is S2 here (the reviewer filed S3; the navigation and typography screeners both rated the
  cut rail S2).

## Ranking

| id | severity | pages | confidence | priority | in the set |
|---|---|---|---|---|---|
| UXF-001 keyboard cannot reach scrolling code and tables | S1 | 14 | 2 | 16.8 | yes (S1) |
| UXF-004 hidden anchors take focus | S2 | 15 | 2 | 6.0 | yes |
| UXF-003 code cut with no scroll cue | S2 | 14 | 2 | 5.6 | yes |
| UXF-009 chapter rail cut, no cue | S2 | 14 | 2 | 5.6 | yes |
| UXF-002 start page scrolls sideways (hard gate 1) | S2 | 1 | 2 | 0.4 | yes (gate) |
| UXF-013 prose lines 85 to 90 characters | S2 | 15 | 1 | 3.0 | R-02 |
| UXF-005 text under 14 px | S3 | 15 | 2 | 2.0 | R-02 |
| UXF-008 navigation below 1024 px, no search | S3 | 15 | 1 | 1.0 | |
| UXF-007 no copy control | S3 | 13 | 1 | 0.9 | |
| UXF-014 inline code breaks at hyphens | S2 | 2 | 2 | 0.8 | |
| UXF-018 tables squeezed at 390 | S2 | 2 | 2 | 0.8 | |
| UXF-011 card summaries cut | S2 | 1 | 2 | 0.4 | |
| UXF-017 making-of page 19 screens | S2 | 1 | 2 | 0.4 | |
| UXF-012 three next steps on the start page | S2 | 1 | 1 | 0.2 | decision |
| UXF-015 graph colour meanings | S2 | 1 | 1 | 0.2 | |
| UXF-016 runner word state | S2 | 1 | 1 | 0.2 | |
| UXF-019 dark panels and card edges | S3 | 3 | 1 | 0.2 | |
| UXF-006 the same block twice | S3 | 1 | 1 | 0.07 | |
| UXF-010 no end of the tutorial | S3 | 1 | 1 | 0.07 | |
| UXF-020 small layout polish | S3 | – | 1 | – | |

## Change set R-01 (five changes)

1. UXF-001: `tabindex="0"` on every code block and table wrapper; rule `code-focus`.
2. UXF-004: heading anchors named "Link to this section", not hidden; rule `hidden-focus`.
3. UXF-002: `html { overflow-x: clip }`; layout guard `page-scroll`.
4. UXF-003: edge shadows on scrolling code blocks, a focus ring; layout guard `code-scroll-cue`.
5. UXF-009: tighter rail rows and a fade at its bottom edge; layout guard `rail-cue`.

Each change's asset failed before its fix: the production refused `publish` with `hidden-focus` and
`code-focus` before the page fix, and the layout guards' example shows a style sheet without them
refused.

## Did the change set move its metrics? (fixed tool, same 150 runs)

`before/`: the site of release v0.2.0 (d4860cf), from an archive of that commit (its `build.commit`
is null). `after/`: the working tree on d4860cf with the five changes (`style_sha256`
4b12758b2c192e2f).

| metric | before (d4860cf) | after |
|---|---|---|
| gate failures | 58 | 0 |
| runs a reader can scroll sideways | 8 | 0 |
| runs laid out wider than the phone | 2 | 0 |
| axe serious and critical (rule × run) | 82 | 0 |
| axe nodes | 348 | 0 |
| axe best practice (not gated) | 15 | 15 |
| runs with text under 14 px | 150 | 150 |
