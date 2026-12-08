# R-03 before: report review

Verdict: not fit to send as is. Default action: send it with the caveats of § 4 and one correction:
`small_text_runs` is 2, not 0, and the smallest text a reader sees is 9.53 px, not 14 px (T2).
Put F1 to F6 into triage, and fix T1, T2 and T8 before the after measure.

Inputs read: `report.md`, `round.json`, `screen-user.json`, `screen-user.log`, `shots/`,
`ux/README.md`, `ux/tool/round.mjs`, `ux/tool/screen-user.mjs`, `ux/scenarios/*/task.json`,
`ux/baseline.json`, `ux/rounds/trend.md`, R-02 `after/report.md`, `after/round.json`,
`after/screen-user.json`, `triage.md`, `decision.md`. The round has no recordings, operator notes or
survey. The probes are in `../review-probes/`: scripts `probe.mjs` (sections svg, focus, menu, search,
copy, motion, overflow, axe-more), `bp.mjs`, `search-rank.cjs`, `recompute.mjs`; results in
`probe-*.json`, `bp.out`, `search-rank.out`, `recompute.out`; shots in `shots/review-*.png`.

## 1. Are the numbers right and meaningful?

Recomputed from the 150 per-run records of `round.json` (`recompute.mjs`): every summary value
matches. `gate_fails` 0, `user_scroll_x` 0, `layout_wider` 0, `hscroll` 0, `past_viewport` 0,
`header_not_visible` 0, `small_text_runs` 0, `min_font_px` 14, `axe_serious_or_critical` 0,
`axe_nodes` 0, `axe_best_practice` 15, `max_cls` 0, 150 runs, 15 pages. The screen-only user's 40
runs, recomputed from `screen-user.json`: 40 completed, `actions_max` 49, `looks_max` 9,
`hidden_focus` 0. All match.

Compared with R-02 `after/`, run by run: no field and no page height differs in 150 runs, and no
action, look, path or completion differs in 40 runs. R-03 before measures commit 15b6f84 (tag
v0.3.0, 0 uncommitted files). R-02 after measured e257db8 with 79 uncommitted files, a fact only
`round.json` shows (T1). The release is what R-02 after measured.

Do the metrics mean what their names say?

| metric | this round | meaning holds? |
|---|---|---|
| `small_text_runs`, `min_font_px` | 0, 14 | No. SVG text is not scanned, and CSS size is read where the rendered size counts (T2). At 390x844 all 41 state-graph labels on `the-state-space` render at 9.53 px (14 px × 316/464), in light and dark. Correct values: 2 runs, 9.53 px. The baseline value 0 and the trend's "text under 14 px: 0" for R-02 have the same fault. The asset of UXF-005 (`small-type`) checks style-sheet sizes, so it misses this too. |
| `gate_fails`, `hscroll`, `past_viewport` | 0 | Yes, but only for closed pages at load. An open menu, search results and the Copy feedback are never measured (T3). |
| `header_not_visible` | 0 | It cannot fail for a header at the top of the document: it is read at scroll 0 only (T5). Probe: the sticky header held `top: 0` after a mid-page scroll on 15 pages × 3 sizes. The value is right; the measure cannot see a header that scrolls away. |
| `axe_*` | 0 / 15 | Yes, for the closed state at the two gating sizes. The probes found 0 WCAG violations in the open menu (4 states), open search (4 states) and 90 extra runs at 1440, 1024 and 768. `axe_best_practice` counts (page, rule) pairs at 1280 light: 14 × `landmark-unique` plus 1 `empty-table-header`. The report never lists them (T4). |
| `max_cls` | 0 | Measured for 400 ms after load, with reduced motion and no interaction, so it cannot move. |
| screen-only 40 of 40 | completed | Overstated. Light and dark runs are the same by construction (visibility ignores colour), so this is 20 distinct runs. The Menu button and the search field are never used (T8). Looks have no limit and nothing ratchets the counts (T9). `next-chapter` by pointer uses 1 of 1 actions after 8 to 9 screens of scrolling, so one more click fails the gate. By keyboard it is 49 of 60 at 1280: the bot never takes the skip link, so the 20 rail links count on every chapter page. |
| `hidden_focus` | 0 | It means "the focused control is in view and not covered", not "a focus indicator is drawn" (T10). Probe: the 6 Tab walks (252 stops) found a 2 px outline on every stop, contrast ≥ 3.25:1 against the parent background. The skip link is the first stop. |

## 2. Findings the report misses

| # | finding | class, severity (suggested) | heuristic | evidence | metric it would move |
|---|---|---|---|---|---|
| F1 | State-graph labels render at 9.53 px at 390x844: 41 labels in 3 graphs, both themes. The SVG scales down from 464 to 316 px wide, and its 14 px text shrinks with it. Contrast is fine (≥ 7.59:1). | layout, S2 | 15 | `probe-svg.json`; `../review-probes/shots/review-svg-390x844-light.png` | `small_text_runs` +2, `min_font_px` 9.53 once T2 is fixed |
| F2 | Search does not find the install section. "download", "installation", "getting started": 0 results. "install": 3 results, none of them the start page's "Before you start", which holds the releases link (the page says "unpacked", never "install"). "setup", "get entaxis", "binary": the section is not among the results. "release": rank 16 of 20, past the 10 shown. Found only by "releases", "linux", "unpack" and "before you start". | copy, S2 | 10, 8 | `search-rank.out`; `probe-search.json`; `../review-probes/shots/review-search-1280x800-light-download.png` | none today; a search leg of task `install` (T8) |
| F3 | A failed copy at 390x844: the message "Not copied: the text is selected, copy it with your keys" shrinks the code bar to 32 px and is drawn over the "SH" label. It is cleared after 2.5 s, though it tells the reader what to do next. At 1280 it fits. A successful copy is fine: "Copied" shows beside the button for 2.5 s, the live region says it, focus stays on the button, and shell prompts are stripped. | layout, S3 | 6, 15 | `probe-copy.json`; `../review-probes/shots/review-copy-after-390x844-light-fail.png`, `review-copy-after-1280x800-dark.png` | `past_viewport` if the open state were measured (T3, T6) |
| F4 | Endless motion when the reader has not asked for reduced motion: 11 infinite animations on `the-state-space` (marching and blinking edges of the path, a pulsing bad node) and the runner's pulsing "Live" badge. There is no pause control, which risks WCAG 2.2.2 Pause, Stop, Hide (level A); axe does not test it. Reduced motion stops all of them. | noise, S2 | 11 | `probe-motion.json` | none; every measure context runs with reduced motion (T3) |
| F5 | Open menu at 390x844 on chapter 14: the current chapter sits at y 924 in an 844 px viewport. The menu opens at its top with focus on "Understand", so the reader does not see where they are without scrolling the menu. Only "Use" shows the part. At 768x1024 everything fits. Escape returns focus, Tab out of the menu closes it, axe finds 0. | affordance, S3 | 16 | `probe-menu.json`; `../review-probes/shots/review-menu-open-what-changed-390x844-light.png` | none |
| F6 | The 15 best-practice violations the baseline has held since R-01 and the report never names: two unnamed `aside` landmarks (`.side`, `.toc`) on 14 pages, and an empty `th` on `entaxis-and-lean`. | affordance, S3 | 9 | `bp.out` | `axe_best_practice` 15 → 0 |

Checked and clean, though the measure cannot see them: open-search panel inside the viewport at
1280, 768 and 390; ArrowDown reaches the results and shows focus; Enter lands with the heading below
the sticky bar; the "no section matches" state; focus rings on every stop; the skip link; sticky
header; rail current item in view at 1280 on 14 pages; runner 3 of 3 passes, no console error.

## 3. Tool defects

- T1. `ux/tool/round.mjs` line 168 prints the `build` object as `build: [object Object]`. Input: any
  run; `report.md` line 7 here and in R-02 `after/report.md`. Commit, uncommitted-file count and style
  hash never reach the report, so R-02 after's 79 uncommitted files went unseen.
- T2. `ux/tool/round.mjs` lines 56–66: the small-text scan covers a fixed tag list (no `text`/`tspan`,
  no `h1`–`h6`, `div`, `strong`, `pre`). It reads CSS `font-size` and ignores the viewBox scale.
  Input: `the-state-space.html` at 390x844: 41 labels at 9.53 px, reported 14 px and 0 runs.
- T3. `ux/tool/round.mjs` lines 99–129: every context uses `reducedMotion: 'reduce'`; every value
  and shot is the closed page 400 ms after load, never after an interaction. The open menu, search
  results, Copy feedback, the runner after a run, and motion are outside every gate, the CLS and the
  shots. Inputs: `the-state-space.html` without reduced motion (F4); a failed copy at 390x844 (F3).
- T4. `ux/tool/round.mjs` lines 123–126 store the best-practice violations, but lines 184–186 list
  only WCAG violations. The 15 the baseline ratchets are named nowhere. Input: `a-first-system.html`,
  `landmark-unique` on `.side`.
- T5. `ux/tool/round.mjs` lines 67–74 test the header at scroll 0 only, so "header in view" holds for
  any header at the document top, sticky or not. Input: any page; the sticky rule `.top` is never
  exercised.
- T6. `ux/README.md` gates "nothing past its box", but `ux/tool/round.mjs` lines 50–55 test only the
  right edge of the viewport: not an element's own box, not the left edge. Input: the code bar of F3,
  whose content runs past its 32 px box.
- T7. `ux/tool/round.mjs` lines 161–187: `report.md` has no baseline or last-round column, no worst
  moments, no contact sheet, no list of missing inputs (no recordings, no survey) and no open
  findings (SKILL § 3.2). Empty sections print a bare heading instead of "none". Input: `report.md`
  lines 182–186.
- T8. `ux/scenarios/state-space`, `scenario` and `last-and-back` cue `button "Chapters"`, which
  matches nothing since v0.3.0: the button reads "Menu". No task has a search (`type`) cue. Input:
  `screen-user.json`, 0 of 520 steps use the Menu or the search. The R-02 changes of UXF-008 are
  outside hard gate 4.
- T9. `ux/baseline.json` holds no screen-only key (actions, looks, hidden focus per task), and
  `ux/tool/screen-user.mjs` sets no limit on looks. Input: `next-chapter` pointer 1 of 1 with 9
  looks, keyboard 49 of 60. A change to 60 actions or 20 looks passes every check.
- T10. `ux/tool/screen-user.mjs` lines 199–209: `hidden_focus` checks position, not a drawn
  indicator. Input: a page with `outline: none` on links still scores 0.

## 4. Caveats to send with the round

- No recordings, sessions, survey or operator notes, and no L4 or L5. The round is the measure and
  the bot alone.
- R-03 before is R-02 after, run for run, on the clean v0.3.0 commit. No change is attributed to it.
- `small_text_runs` 0 and `min_font_px` 14 leave out SVG text. A reader at 390x844 sees 9.53 px
  labels (2 runs). The baseline value 0 for this key is not what the page shows.
- Every measured state is a closed page at load with reduced motion. The menu, search, Copy and
  motion were checked only by this review's probes.
- Screen-only 40 of 40 is 20 distinct runs shown twice (light and dark). The Menu and search are
  never used. Looks are unbounded and not ratcheted. `next-chapter` by pointer has no headroom.
  Keyboard counts skip the skip link.

## 5. Decision

No decision this round. R-02's B (one next step on the start page) is on `main` with the answer B of
2026-12-07; this round measures only that version.

Decision: no view, no A/B measurement is open in this round.
