# R-05 before: report review

Verdict: not fit to send as is. The numbers are right, but the decision reads them wrong: B's 0 on
`code_cut_390` is the wrap rule itself, and B's cost (the 390 pages 19,443 px longer, 511 code rows
drawn left of their own indent) is in no key but one look of `looks_max`. Default action: add to the
decision the per-page heights at 390x844 of A and B (already in both `round.json`, field
`page_height`) and the step 2 note of § 5, then send with the caveats of § 4.

Inputs read: `AGENTS.md`, `ux/README.md`, `ux/tool/round.mjs`, `ux/tool/screen-user.mjs`,
`ux/baseline.json`, `ux/findings/` (UXF-001 to UXF-051), `rounds/trend.md`; R-05 `before/` and
`before-b/` (`report.md`, `round.json`, `round.log`, `screen-user.json`, `screen-user.log`); R-04
`after/`, `triage.md`, `review-report.md`, `decision-b.css`; `site/` and `build/site-b-r04/`
(`diff -r`: only `style.css` differs, by the five lines of `decision-b.css` appended at its end). No
recordings, survey or operator notes exist. Probes ran in Chromium's headless shell through `slot`
(scripts `recompute.mjs`, `screen.mjs`, `code.mjs`, `nav.mjs`, `probe2.mjs`, `probe3.mjs` in the
session's scratch directory, not in the repository); their shots are `shots/review-report-*.png`.

## 1. Are the numbers right and meaningful?

Recomputed from the per-run records (150 runs of each `round.json`, 48 of each `screen-user.json`):
every summary value of A and of B matches, and so does every value of R-04 `after/`. No number
differs.

- A against R-04 `after/`, run by run: 0 differences in 150 runs (every field) and 0 in 48
  screen-only runs. Same `style.css` hash `72e11ea89e15f43d`. A is R-04 after; nothing changed
  between them.
- B against A: 28 runs differ, all at 390x844, in `page_height` and `code_cut` only; 2 screen-only
  runs differ (`next-chapter` 390x844 pointer, light and dark: looks 10 → 11). Every other field of
  every run is equal.
- Ratchet against `ux/baseline.json`: A equal on every key. B: `code_cut_390` 0, better than 65;
  `screen-user looks_max` 11, worse than 10 (tolerance 0). `round.log` of B says the same; neither
  `report.md` says it (T7).
- Gates, both versions: `gate_fails` 0, `axe_serious_or_critical` 0 (60 axe runs), `axe_nodes` 0,
  `axe_best_practice` 0 (15 runs), `small_text_runs` 0, `min_font_px` 14, `max_cls` 0; screen-only
  48 of 48 completed, `actions_max` 49, `hidden_focus` 0, no run over its limit.

The keys added in R-04, judged against what their names say:

| key | A | B | means what its name says? |
|---|---|---|---|
| `code_cut_390` | 65 | 0 | No. It counts `.code pre` with `scrollWidth > clientWidth` at 390 light (`round.mjs` lines 95, 240). On A the lines are not cut, they scroll behind the edge cue. On B it is 0 because `white-space: pre-wrap; overflow-wrap: anywhere` makes every block as wide as its box, whatever the wrap does to the code: it measures that B's rule applies, not that code reads. It sees 390 light only: 45 blocks scroll at 768, 1024, 1280 and 1440 on both versions, in no key (F3). |
| `longest_page_px` | 16,906 | 16,906 | No. The tallest page at 1280x800 (line 239): one page, one width. At 390x844 the tallest page is 18,434 px on A and 26,523 px on B; the key does not move. Any other page may grow up to 17,751 px unseen. |
| `weak_edges` | 20 | 20 | Partly. 1280x800 only (line 241): the Menu button (hidden at 64rem and up) is never measured, though UXF-049 names this key as its regression asset. All 20 are controls drawn as text with no edge at all (6 runner names, 14 release summaries: `button.runner-name 1:1`, `summary 1:1`), not faint edges. It measures the element, not the drawn box: below 1216 px the "On this page" box is edged on `details.page-toc` at 1.23:1 light and 1.48:1 dark, while the key reads its `summary` at 1:1 (F7). Links drawn as boxes (the pager, 1.23:1) are outside its selector. Over every viewport it counts 184 element-runs. |
| `focus_unseen` | 0 | 0 | Partly. It counts distinct element names per run, not stops (a `Set`, line 155): 61 stops of how-this-site-is-made at 1280 are 36 names, its 11 Copy buttons one. 80 stops now cover every page (largest 61 at 1280, 32 at 390). A ring counts as drawn when an outline exists, even when a scrolling ancestor cuts it: 16 to 21 links of the side column per chapter have both sides of their ring cut (F5). 1280 only: the Menu button and the "On this page" box are never walked. |
| `section_unmarked` | 0 | 0 | No, below 1024 px. It is 0 when any `a[aria-current][href^="#"]` exists in the page (lines 141 to 149), seen or not. Halfway down each of 14 chapters at 390x844 and 768x1024, 4 links carry the mark (2 in the closed Menu, 1 in "On this page" at the chapter head, 1 in the hidden side column) and 0 is on screen. At 1280 one is on screen on 14 of 14 chapters, at 1024 on 13 of 14: on what-changed the mark sits below the side column's fold (F6). |
| screen-only `looks_max` | 10 | 11 | It is the maximum over 48 runs (T9), held by one task on one page (`next-chapter`, a-first-system at 390, which B lengthens by 638 px). B adds 19,443 px at 390; the bot crosses 638 px of it. |

## 2. Findings the report misses

| # | finding | open record | class, severity (suggested), found_on | evidence | metric it would move |
|---|---|---|---|---|---|
| F1 | B's wrap breaks code at 390: 762 soft wraps on 65 of 69 blocks (1,163 lines become 1,925 rows); 511 continuation rows start at column 0 under an indented line, so spec code, whose nesting is its indent, reads outdented (`/// How many copies the` / `library owns.` in the first listing of chapter 03); no continuation mark, so a row reads as a new line (`COPY entaxis-realize /entaxis-` / `realize` in the Dockerfile); 117 breaks between two non-space characters (`"-` / `w"`, `"unknown-` / `excerpt"`), 5 of them inside the sha256 digest. Copy is unaffected (`copy.js` copies `pre.textContent`). | none (UXF-048 is A's side) | layout, S2, B | `code.mjs`; `shots/review-report-first-system-B-390x844-light.png`, `review-report-dockerfile-B-390x844-light.png`, `review-report-publish-refusals-B-390x844-light.png` | none: no key counts wrapped rows or rows left of their indent |
| F2 | B lengthens every page with a long code line at 390: 133,026 → 152,469 px over 15 pages (+14.6 %), all of it code blocks (32,394 → 51,834 px). how-this-site-is-made 18,434 → 26,523 px (21.8 → 31.4 screens), a-page-and-two-containers 15,877 → 20,394, contracts-and-parts 8,942 → 10,804. One listing of the making-of page goes from 3,918 to 8,306 px, 9.8 screens of one block. | UXF-017 (S2), made worse | noise, S2, B | `page_height` of the 390x844 runs of both `round.json` | `longest_page_px` once it holds 390 (T21) |
| F3 | Both versions: 45 code blocks scroll sideways at 768, 1024, 1280 and 1440, among them the 236-character Dockerfile ENTRYPOINT at 1440 that UXF-048 names first. B changes only widths under 30rem (480 px). | UXF-048 (S2) | layout, S2, both | `code_cut` of every non-390 run, A and B | none (T20) |
| F4 | What B removes, counted on A at 390: a block shows 36 columns; 522 of 1,163 code lines (45 %) are longer; 14,490 characters are out of view at scroll 0 on 65 of 69 blocks. The edge cue says a line goes on, not what is cut. | UXF-048 (S2) | layout, S2, A | `code.mjs`; `shots/review-report-dockerfile-A-390x844-light.png`, `review-report-publish-refusals-A-390x844-light.png` | `code_cut_390` |
| F5 | Both versions, 1280x800: a link of the side column under keyboard focus has the left and right sides of its ring cut. The link is as wide as `aside.side` (overflow auto, no padding); its outline (2 px at offset 3 px) lies 5 px outside the scroll box. Top and bottom show. 16 to 21 stops per chapter, both themes. | none | affordance, S3, both | `nav.mjs`, `probe2.mjs`; `shots/review-report-rail-focus-zoom-1280x800-light.png` | `focus_unseen` once it checks clipping (T17) |
| F6 | Both versions, 1024x768: halfway down what-changed, the marked section ("What a difference reports") is at y 777 in the side column (706 px tall, 844 px of content, not scrolled to it), the only list of sections on screen at that width. | none (UXF-047 closed) | cue, S3, both | `probe2.mjs`; `shots/review-report-mid-what-changed-1024x768-light.png` | `section_unmarked` once it checks what is seen (T18) |
| F7 | Both versions, below 1216 px: the "On this page" box is edged at 1.23:1 (light) and 1.48:1 (dark), beside the Menu button at 3.72:1 and the search field at 7.26:1; the Menu's edge before R-04 (UXF-049) was 1.23:1. The layout guard `control-edge` does not name `.page-toc`. | none (UXF-049 closed) | cue, S3, both | `probe2.mjs`; `shots/review-report-on-this-page-summary-390x844-light.png` | `weak_edges` once it measures the drawn box below 1024 (T19) |
| F8 | B at 390: the 65 blocks that no longer scroll keep `tabindex="0"`, so a keyboard reader still stops on each with nothing to scroll (69 of 69 blocks are stops on both versions; on A 65 of them scroll at 390). | none | affordance, S3, B | `site/*.html` (`<pre tabindex="0">`), `code.mjs` | none |
| F9 | Still as recorded, seen again in this review's shots: text shows through the chapter line under the bar at 390 on both versions (UXF-051, `shots/review-report-dockerfile-B-390x844-light.png`, `review-report-mid-chapter-390x844-light.png`); tables squeezed at 390 (UXF-018, unchanged by B). | UXF-051, UXF-018 | as recorded | shots named | none |

## 3. Tool defects

R-04's defects, against this round's tools:

| id | state | evidence |
|---|---|---|
| T3 closed page at load | partly lifted | `section_marked` scrolls and `focus_unseen` tabs (lines 141 to 172); menu open, search open, "On this page" open, the runner after a run and the graph playing are still never measured |
| T5 header at scroll 0 | holds | lines 82 to 89 run before any scroll |
| T6 right edge only | holds | line 55 |
| T7 report contents | partly fixed | the title names the round (line 251); the baseline verdict still goes to stderr only (line 324), so B's ratchet result is in `round.log` and not in `report.md`; no baseline or last-round column, no screen-only numbers in `report.md` |
| T9 screen-only maxima | holds | `screen-user.mjs` lines 354, 355; input: B adds 19,443 px at 390, the bot sees one look of it |
| T10 focus indicator | partly fixed | `focus_unseen` added; its gaps are T17 |
| T11 uncommitted count | fixed | line 222 skips `ux/rounds/`; the count (46) still mixes `site/` with findings and specs |
| T12 page height | partly fixed | `longest_page_px` added, at 1280 only (T21) |
| T13 axe incomplete dropped | holds | lines 202, 203 keep `violations` only |
| T14 keyboard looks free | holds | `screen-user.mjs` line 298 |
| T15 stale README fact | fixed | `ux/README.md` line 129: first of 4 results on v0.4.0 |

New:

- T16. `round.mjs` lines 218 to 224 and 251: the build line describes the git worktree above the
  site directory, not the site measured. Input: `before-b/` measures `build/site-b-r04/` (ignored
  by git); its line 7 names the same commit and the same 46 uncommitted files as A's, only the
  style hash differs, and no line names the directory.
- T17. `round.mjs` lines 154 to 172: `focus_unseen` counts distinct names in a `Set` (61 stops of
  how-this-site-is-made at 1280 are 36 names), takes any outline as drawn without checking that an
  ancestor clips it (F5), and walks 1280 only (line 198). Input: the side column's links at
  1280x800.
- T18. `round.mjs` lines 141 to 149: `section_marked` is true when a marked link exists in the DOM,
  seen or not. Input: 390x844 and 768x1024, 14 chapters, 0 marks on screen, key 0; what-changed at
  1024 (F6).
- T19. `round.mjs` lines 109 to 120, 241: `weak_edges` at 1280 only (the Menu button, UXF-049's
  asset, is `display: none` there), on the element rather than the drawn box (`summary` read 1:1,
  the box is `details.page-toc` at 1.23:1), counting text-styled controls with no edge as weak,
  and no `a`. Input: `the-state-space.html` at 390x844.
- T20. `round.mjs` lines 95, 240: `code_cut_390` is 0 under any rule that wraps, whatever the wrap
  does, and counts 390 light only. Input: `build/site-b-r04/` at 390 (0, with 511 rows left of
  their indent, F1); the 45 blocks that scroll at 768 to 1440 on both versions (F3).
- T21. `round.mjs` line 239: `longest_page_px` is the maximum over the 1280 runs, one page at one
  width. Input: B at 390, +19,443 px over 15 pages and +8,089 px on the longest page, key
  unchanged at 16,906.

## 4. Caveats to send with the round

- No recordings, sessions, survey or operator notes, and no L4 or L5. Survey n = 0 for both
  versions: step 4 of the A/B order gives no signal.
- A is R-04 after, run for run; no change is attributed between them.
- B is A plus one rule (`.code pre { white-space: pre-wrap; overflow-wrap: anywhere; }` below
  30rem). Its records differ from A's only at 390x844, in page height, `code_cut` and one look of
  one task.
- `code_cut_390` 0 on B is the rule, not a reading measure. B's costs at 390 (F1, F2, F8) are in no
  key but `looks_max` +1.
- Every open record says `found_on: A` because it was filed with no decision open. Counted by that
  field, step 2 gives A 7 open S2 and B 0; by the evidence all 7 show on B too (§ 5).
- `longest_page_px`, `weak_edges` and `focus_unseen` are taken at 1280x800 only; `section_unmarked`
  says what the DOM marks, not what a reader sees.
- Every measured state is a closed page at load, plus the halfway scroll and the Tab walk.

## 5. Decision

My values of steps 1 to 4 (SKILL.md § 3.4). Target metric: `code_cut_390` (UXF-048).

| step | A | B | separates? |
|---|---|---|---|
| 1 hard gates | pass: `gate_fails` 0, axe serious or critical 0, screen-only 48 of 48 (24 by keyboard alone) | pass: the same | no |
| 2 open S1, S2 | 0 S1; 7 S2 (UXF-015, 016, 017, 018, 039, 040, 048) | 0 S1; 7 S2, the same records | no |
| 3 ratchet | `code_cut_390` 65; `looks_max` 10; every other key at its baseline | `code_cut_390` 0 (better on the target); `looks_max` 11 (worse, `next-chapter` at 390x844 pointer, light and dark, +1 look); every other key equal | trade-off |
| 4 survey | no records, n = 0 | no records, n = 0 | no signal |

No step from 1 to 4 separates A and B; the first that can is step 5, the reviewers. B makes a key
worse, so the default is A.

Values that differ from the round's numbers or from what the records state:

- Step 2 by the `found_on` field: A 0 S1 and 7 S2, B 0 and 0, which would separate for B. All 7
  records say A by the rule "A when no decision is open", not by evidence. B differs from A by one
  rule on `.code pre` below 30rem: UXF-015, 016, 018, 039 and 040 concern graphs, the runner,
  tables and release content it does not touch; UXF-017's page grows on B (F2); UXF-048's first
  evidence, the ENTRYPOINT at 1440, and 45 blocks at 768 to 1440 scroll on B as on A (F3).
- The round states `longest_page_px` 16,906 for both. The longest page at 390x844 is 18,434 px on A
  and 26,523 px on B; the total of the 15 pages at 390 is 133,026 px on A and 152,469 px on B.
- The ratchet shows B one look worse. The bot crosses 638 px of the 19,443 px B adds; no task
  crosses how-this-site-is-made (+8,089 px) or a-page-and-two-containers (+4,517 px).

Decision: A, B's 0 on `code_cut_390` is its wrap rule rather than readable code: at 390 it draws
511 code rows left of their own indent with no continuation mark, breaks 117 tokens, and makes the
pages 19,443 px (14.6 %) longer (how-this-site-is-made 18,434 → 26,523 px), of which the ratchet
sees one look, while A keeps every line whole behind its edge cue.
