# R-02 triage

The change set is the R-01 ranking's next five (UXF-013, UXF-005, UXF-008, UXF-007, UXF-014) and
the design decision UXF-012 with UXF-011 (its cards; `decision.md`), on the owner's order of
2026-12-07, "fix all of them". The same order built the loop's missing gates (the screen-only
user, the closed-finding check, the CI job `ux`) and a reader round on the content.

## Caveats

- Seven findings in one round, over the loop's five. Each change's movement is shown by its own
  probe (below), not only by the round measure, which has keys for two of them.
- No recordings, sessions or survey; no screeners or reviewers ran on R-02. The next round's read B.
- The content changed too (reader rounds r5 and r6, `records/eval/kpis.json`), so page heights
  and line counts move for reasons beside the UI changes.

## Change set R-02

| finding | change | asset (refused the site before the fix) | target and movement |
|---|---|---|---|
| UXF-005 | every font size 14 px or more | rule `small-type` (`type_findings`): 56 findings before | `small_text_runs` 150 → 0; smallest text 10.46 → 14 px |
| UXF-013 | prose capped at 32em | guard `text-measure` | characters per line at 1440: median 83 → 63 to 67, longest 96 → 75 |
| UXF-014 | inline code as chips that break at spaces only | guard `chip-words`; scenario `a-code-span-keeps-its-words` | chips broken inside a word: 0 at five viewports |
| UXF-008 | search field at every width; Menu button below 1024 px | rule `search-and-menu`: 30 findings before | search on 15 of 15 pages (index 31,313 bytes); menu opens and closes by keyboard |
| UXF-007 | a Copy button in every code block's bar | rule `copy-control`: 66 findings before; guard `copy-in-bar` | 132 buttons: none over code text, each reached by Tab |
| UXF-012 | one next step on the start page | rule `one-action`: 5 findings before | card 01 top at 1280x800: 1811 → 530 px |
| UXF-011 | card summaries of whole sentences, no clamp | rule `card-summary`: 11 findings before | cards cut: 12 → 0 |
| UXF-006 | the second listing of `publish()` removed (reader round) | none (S3) | listings of `publish()` on the page: 2 → 1 |
| UXF-021 | the header link keeps its name "entaxis tutorial" below 30rem | screen-only user, tasks install and last-and-back | screen-only user: 32 of 40 → 40 of 40 runs completed |

UXF-021 was found and fixed inside R-02: the header change of UXF-008 hid the pill that names the
link; the screen-only user failed on it at 390x844.

## Did the change sets move their metrics?

| change | round | metric | moved |
|---|---|---|---|
| R-01: UXF-001, 002, 003, 004 | R-01 | gate failures 58 → 0 | yes, held in R-02 (0) |
| R-01: UXF-009 rail fade | R-01 | no key; the current chapter at 1024x768 can still sit out of view | partly; the Menu of R-02 holds the list below 1024 px |
| R-02: all | R-02 | `after/` against `before/` | see the trend |

`before/`: the site of e257db8, the values of R-01 `after/`.
