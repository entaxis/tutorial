# UI rounds

Measured rounds on the site in `site/`: measure, review, triage, at most five changes, measure
again. Each fix rests on a check the production runs on every build, so a later edit that undoes
it is refused.

## Layout

- `rounds/R-nn/`: one round.
  - `report.md`, `round.json`: the measure the reviewers read.
  - `before/`, `after/`: the measure before and after the round's changes.
  - `screeners/`: one visual review per lens (navigation, phone, typography, blocks, colour).
  - `review-heuristics.md`, `review-report.md`: two reviewers, one against 16 heuristics, one
    against the report and the tool.
  - `triage.md`: the ranking and the change set.
  - `shots/`: the screenshots the records cite.
- `rounds/trend.md`: one row per round.
- `findings/UXF-nnn.md`: one record per finding, with its regression asset.
- `baseline.json`: the values a later round must not make worse.
- `tool/round.mjs`: the measure.

## The measure

Every page at 1280x800 and 390x844 (gating), 1440x900, 1024x768 and 768x1024, light and dark:
150 runs for 15 pages. Gates on the gating sizes:

- no page a reader can scroll sideways, no layout wider than the window, nothing past its box;
- the header in view;
- axe-core: no serious or critical violation (WCAG 2.0, 2.1, 2.2 A and AA).

```
(cd ux/tool && npm install && npx playwright install chromium-headless-shell)
node ux/tool/round.mjs site ux/rounds/R-02/after ux/baseline.json
```

It exits 1 when a value of `baseline.json` got worse, got better and was not taken in, or is
missing.

## Regression assets

The production refuses `publish` on these rules (`spec/tutorial/inspect.spec`):

- `hidden-focus`: a link hidden from assistive technology that still takes focus (UXF-004).
- `code-focus`: a code block or table wrapper a keyboard cannot reach (UXF-001).
- `layout`: a style sheet without a declaration a fix rests on: `page-scroll` (UXF-002),
  `code-scroll-cue` (UXF-003), `rail-cue` (UXF-009).
