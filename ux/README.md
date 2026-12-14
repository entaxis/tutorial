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
- every state and label inside both the SVG and its canvas, with text at least 14 px.
  The phone run also checks the diagrams at 320 and 375 px in each theme and at
  304 and 308 px to cover a 320 px window with a vertical scrollbar. A clipped
  diagram counts against that run even when the surrounding page fits.
- the header in view;
- axe-core: no serious or critical violation (WCAG 2.0, 2.1, 2.2 A and AA).

```
(cd ux/tool && npm install && npx playwright install chromium-headless-shell)
node ux/tool/round.mjs site ux/rounds/R-03/after ux/baseline.json
```

It exits 1 when a value of `baseline.json` got worse, got better and was not taken in, or is
missing. With `--gates` in place of the baseline it exits 1 only when a gate fails
(`gate_fails` above 0) and names each failure.

- `small_text_runs`, `min_font_px`: every element with text of its own that is drawn, at the size
  it is drawn: the computed font size, times the element's scale on screen for SVG text (a state
  graph scaled down to a phone's width scales its labels with it). Under 14 px counts.
- `focus_unseen` (R-04, UXF-045): at 1280x800, both themes, the Tab stops of every page from the
  top, each element once, up to 80; a stop counts when no ring is drawn for it: it or a box around
  it at opacity under 0.1, hidden, or neither an outline nor a box shadow. Counted by stop since
  R-05 (T17).
- `focus_browser_ring` (R-05, UXF-055): the stops of the same walk whose ring is the browser's own
  (`outline-style: auto`, no box shadow), not one the style sheet draws.
- `section_unmarked` (R-04, UXF-026, UXF-047): runs of a chapter with sections where, scrolled
  halfway down, no link to a section of the page carries `aria-current` (in the page, seen or not:
  T18 of R-05).
- `weak_edges` (R-04, UXF-049, UXF-037, UXF-019, UXF-033): at both gating sizes and themes,
  buttons, search and text fields, summaries and code blocks whose box stands under 3:1 from the
  ground behind it: the larger of the contrast of its border laid over its own ground and of that
  ground itself, against the ground behind. Since R-05 (T19) a summary is read by its details, and
  a control that draws no box (no border, no ground of its own: it reads as text) is left out.
- `code_cut_390` (R-04, UXF-048): code blocks at 390x844 light whose text runs past their box.
- `longest_page_px` (R-04, T12): the tallest page at 1280x800 (UXF-006, UXF-017); its tolerance
  is 5 %. `pages_390_px` (R-05, T21): the pages' heights at 390x844 light, summed; 5 % too.
- `typing_scroll` (R-05, UXF-052): runs at the gating sizes of a chapter, scrolled halfway down,
  where a click in the search field and two typed characters move the page.
- `side_cut_1024` (R-05, UXF-056): at 1024x768 light, the chapter links of the side column whose
  bottom is past the column's visible bottom less its 36 px fade, summed over the pages.
- `small_targets_390` (R-06, UXF-032): at 390x844 light, buttons, search and text fields,
  summaries, the pager's links and the start page's cards under 44 px tall, summed over the pages; a
  link inside a line of text is left out (WCAG 2.5.8 excepts it).
- `table_cut_390` (R-06, UXF-018): tables at 390x844 light whose columns run past their box.
- `menu_stays_open` (R-06, UXF-062): runs at 390x844 of a chapter where the Menu, opened and its
  first section link followed (both clicked at their places), is still open.
- `report.md` names the build (the site measured, commit, uncommitted files outside `ux/rounds/`,
  `style.css` hash), the baseline's verdict, each small text, each axe violation, each
  best-practice violation that `axe_best_practice` counts (page, rule, impact, nodes, first
  target), and the runs behind each key above.
- The baseline's scenario `screen-user` (`not_completed`, `actions_max`, `looks_max`) is read
  from `<round dir>/screen-user.json`: run the screen-only user into it first.

## The screen-only user

Hard gate 4: a newcomer's tasks done from what is on screen alone. Deterministic code, no model.

```
node ux/tool/screen-user.mjs site ux/scenarios ux/rounds/R-03/after/screen-user.json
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
page), `search` (from a chapter, the section that explains `derive-suite`, by the search). Keyboard
limits hold room for added stops in the focus order (a copy button per code block); pointer limits
are the path a newcomer should find.

Search: a cue with `type` focuses the field and types the query, one action per character. Put it
after the link the results show: the field is used only while no cue before it has a control in
view, and once the results show the link, the link is used:

```
"cues": [
  { "role": "link", "name": "The scenarios a declaration obliges" },
  { "role": "searchbox", "name": "Search the tutorial", "type": "derive-suite" }
]
```

Raise the task's `limit` by the characters typed. Task `search` expects the query `derive-suite`
to list the section "The scenarios a declaration obliges" (`scenarios-and-tests.html`) among the
results in view, at both sizes (on v0.4.0: 4 results, that section first).

The menu button (`button "Menu"`, shown below 1024 px; it opens the parts and the chapters): a
cue after the links it shows. At 390 px, where none of those links is in view, it is used before a
look. In the open menu a later cue whose link is in view wins over a look toward an earlier cue's
link below the fold: task `last-and-back` has no cue for the part link `Use`, because at 390 px
chapter 14 sits below the parts in the open menu.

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
  (UXF-014), `copy-in-bar` (UXF-007), `table-scroll-cue` (UXF-022), `control-edge` (UXF-049,
  UXF-037, UXF-033: the Menu button, buttons and the runner's field edged in the `edge` token, the
  Copy button in `code-muted`), `code-edge` (UXF-019), `control-font` (UXF-033),
  `bar-keeps-place` (UXF-052), `menu-cue` and `bar-room` (UXF-051, UXF-035; since R-06 the menu's
  shadows are drawn over its own ground, UXF-061), `side-fit` (UXF-056), `disclosure-edge` and
  `disclosure-mark` (UXF-019, UXF-060), `tap-size` (UXF-032), `table-stack` (UXF-018).
- `table-labels`: a table cell without a `data-label` that names its column (UXF-018).
- `low-contrast`: a pair of text or of another mark and its ground under 4.5:1 or 3:1 in either
  scheme (`text_pairs`, `mark_pairs` in `spec/design.spec`; since R-04 the `edge` and `code_edge`
  tokens and the colours of a state graph's moves), and a state-graph edge under 3:1 at the opacity
  the style sheet draws it (`edge_findings`, UXF-046).
- `focus-visible`: a link or button a rule draws at opacity 0 with no rule that shows it under
  focus (UXF-045); pages with a button and no `button:focus-visible` rule with a solid outline
  (UXF-055).
- `small-type`: a font size of the style sheet that can set text under 14 px (UXF-005;
  `type_findings` in `spec/design.spec`).
- `search-and-menu`: a page whose bar on top lacks a labelled search field, or a menu button with
  `aria-expanded`, `aria-controls` and a name (UXF-008).
- `copy-control`: a code block without a Copy button a keyboard reaches, named for what it
  copies, with a live region; a page with one that does not load `copy.js` (UXF-007).
- `one-action`: a start page with more than one next step before the list of chapters (UXF-012).
- `card-summary`: a chapter card whose summary is cut or is no whole sentence, or a style sheet
  that clamps it (UXF-011).
- `section-list`: a chapter with sections and no "On this page" disclosure before them, or a
  style sheet that does not show it below 76rem (UXF-029); a chapter whose item in the list of
  chapters does not list its sections of level two (UXF-047).
- `current-chapter`: a chapter whose bar on top does not name it, or a style sheet that does not
  show that line below 64rem (UXF-030).
- `named-aside`: a side landmark without a name (UXF-031).
- `endless-motion`: an animation that runs without end and that the reader did not start (UXF-024).
- `graph-label`: state-graph labels that render under 14 px on a phone, or a graph wider than its
  canvas that the keyboard cannot scroll (UXF-028).

Search (UXF-023, UXF-025, UXF-043) is held by the examples of `search_firsts` in
`spec/tutorial/search.spec`: the first result for install, download, a glossary term and a
question ("what is a scenario").
