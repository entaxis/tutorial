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
- `scenarios/<name>/task.json`: one task of the screen-only user.
- `tool/round.mjs`: the measure. `tool/screen-user.mjs`: the screen-only user.

## The measure

Every page at 1280x800 and 390x844 (gating), 1440x900, 1024x768 and 768x1024, light and dark:
150 runs for 15 pages. Gates on the gating sizes:

- no page a reader can scroll sideways, no layout wider than the window, nothing past its box;
- the header in view;
- axe-core: no serious or critical violation (WCAG 2.0, 2.1, 2.2 A and AA).

```
(cd ux/tool && npm install && npx playwright install chromium-headless-shell)
node ux/tool/round.mjs site ux/rounds/R-03/after ux/baseline.json
```

It exits 1 when a value of `baseline.json` got worse, got better and was not taken in, or is
missing. With `--gates` in place of the baseline it exits 1 only when a gate fails
(`gate_fails` above 0) and names each failure.

## The screen-only user

Hard gate 4: a newcomer's tasks done from what is on screen alone. Deterministic code, no model.

```
node ux/tool/screen-user.mjs site ux/scenarios <result.json>
```

Each task at 1280x800 and 390x844, light and dark, by pointer and by keyboard alone: 8 runs a
task. It prints one line a run (completed, actions, looks, the pages passed) and exits 1 when a
task is not completed within its limit. `<result.json>` (optional) holds every run with its steps;
a failed run leaves a screenshot in `screen-user/` beside it.

- It uses a control only when it is fully inside the viewport and `elementFromPoint` at its centre
  is the control: not covered, not off screen, not in a closed box.
- A control is found by role (`link`, `button` for a button or a `summary`, `searchbox`,
  `textbox`) and name: its accessible name, or the text of one element inside it (a card's title,
  "Next" of the pager).
- A click, a key press or a typed character is one action. A scroll that brings something into
  view is one look: one screen at most, toward the control or the target.
- Pointer: clicks. Keyboard: Tab, Shift+Tab and Enter only; it moves focus to the control the
  shorter way, and counts a focused control it cannot see as `hidden_focus`.
- At each state: done when the target is in view. Else the first cue, in the task's order, with a
  control in view is used. Else, on the target page, a look toward the target; elsewhere a look
  toward the first cue with a control out of view (pointer) or one Tab (keyboard).
- A control that would change nothing is skipped: a link to where the reader is, a page the
  reader has left on this leg, an open disclosure, a field that holds the query. On the target page
  only controls that stay on it count.

A task, `scenarios/<name>/task.json`:

```
{
  "task": "From the start page, reach the chapter on the state space",
  "start": "index.html",
  "target": { "page": "the-state-space.html", "role": "heading", "level": 1 },
  "cues": [ { "role": "link", "name": "The state space" }, { "role": "link", "name": "Check" } ],
  "limit": { "pointer": 3, "keyboard": 40 }
}
```

- `target`: a page and either `text` (a string on it) or an element by `role`, `name` and, for a
  heading, `level`. `legs: [{target, cues}, ...]` in place of `target` and `cues`: targets reached
  in turn.
- `cues`: what a newcomer looks for on screen, most specific first. A `name` between slashes is a
  regular expression over the accessible name.
- `limit`: the most actions a run may take, per mode.

Tasks: `install` (from the first chapter, where to download a release), `state-space`,
`scenario` (what a scenario is), `next-chapter`, `last-and-back` (the last chapter, then the start
page). Keyboard limits hold room for added stops in the focus order (a copy button per code block);
pointer limits are the path a newcomer should find.

Search, once the site has a field: a cue with `type` focuses the field and types the query, one
action per character. Put it after the link the results show: the field is used only while no cue
before it has a control in view, and once the results show the link, the link is used:

```
"cues": [
  { "role": "link", "name": "The state space" },
  { "role": "searchbox", "name": "Search", "type": "state space" }
]
```

Raise the task's `limit` by the characters typed. A menu button below 1024 px: add its name as a
`button` cue before the cues of the links it shows.

## Closed findings

`tutorial-ux/Findings` (`spec/ux.spec`) reads every `.md` file of `ux/findings/` and fails on a
record whose header has no `status` or `severity`, and on a closed S1 or S2 record whose
`regression_asset` is missing, empty, `none` or `none ...`. `task check` runs it on every build:

```
entaxis-systems run --run-home build/run --logs build/run/.entaxis-run --system tutorial-ux/Findings --scenario check --execute
```

It lists the directory and reads each file at run time (`boundary::fs_list`, `fs_read`), so a new
record needs no declaration. A `data-input` cannot: it reads one file, and a `tree` input gives per
file only `{path, ext, language, lines, bytes, generated, uses}`, no text (entaxis 0.3.0; `tree:
{..., text: true}` is ES102 "code-tree has no field text"). Under `test`, scenario
`a-closed-record-without-asset-is-refused` replays a closed S2 record with `regression_asset: none`.

## CI

Job `ux` of `.github/workflows/site.yml`, beside `check` and not needed by `deploy`: it builds the
site as `check` does, installs `ux/tool` (Playwright 1.65.0 and axe-core 4.14.0, pinned in
`package.json`) and Chromium's headless shell, then runs `round.mjs site <dir> --gates` and
`screen-user.mjs site ux/scenarios`. It holds the hard gates only: `gate_fails` 0 and every task
completed. It does not compare `baseline.json`: the runner's fonts differ from the machine the
baseline was measured on, so text widths, line breaks, page heights, small-text counts and looks
differ too. The baseline is compared on this machine, in the round.

## Regression assets

The production refuses `publish` on these rules (`spec/tutorial/inspect.spec`):

- `hidden-focus`: a link hidden from assistive technology that still takes focus (UXF-004).
- `code-focus`: a code block or table wrapper a keyboard cannot reach (UXF-001).
- `layout`: a style sheet without a declaration a fix rests on: `page-scroll` (UXF-002),
  `code-scroll-cue` (UXF-003), `rail-cue` (UXF-009), `text-measure` (UXF-013), `chip-words`
  (UXF-014), `copy-in-bar` (UXF-007).
- `small-type`: a font size of the style sheet that can set text under 14 px (UXF-005;
  `type_findings` in `spec/design.spec`).
- `search-and-menu`: a page whose bar on top lacks a labelled search field, or a menu button with
  `aria-expanded`, `aria-controls` and a name (UXF-008).
- `copy-control`: a code block without a Copy button a keyboard reaches, named for what it
  copies, with a live region; a page with one that does not load `copy.js` (UXF-007).
- `one-action`: a start page with more than one next step before the list of chapters (UXF-012).
- `card-summary`: a chapter card whose summary is cut or is no whole sentence, or a style sheet
  that clamps it (UXF-011).
