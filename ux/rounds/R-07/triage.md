# Round 7 · Read a chapter and run the library

## Build cost

On Entaxis 0.7.1, the `publish` production scenario went from 2,770,703 to 3,408,232
evaluations (+23.0%). This includes the new page tree, validation and the scenario's
own assertions. The browser receives static HTML. The exercise is a separate verified
unit, reduced from 35 declarations in six packages to 30 in five, from 38,634 to
37,407 bytes. All three live results matched the command line in both the tutorial and
the separately synthesized page. To repeat the build measurement, run
`entaxis-systems test --system tutorial/Production --scenario publish` and read the
`evals` field of that job in `build/run/.entaxis-run/metrics/jobs.jsonl`.

The reference is the published site from `611b1a2`. Both runs used the same Chromium,
Playwright 1.65.0 and axe-core 4.14.0. Each measurement used a separate copy of the
23 files so that a rebuild could never change a run in progress. This leaves the Git
commit field empty in the reports. The two `site.sha256` files identify the inputs.

## Changes and checks

1. **Run an example.** After a run on a narrow phone, the result intercepted a click on
   the scenario name (UXF-039). Native disclosures now put the name, expected outcome
   and result on separate lines. They announce their state and preserve the comparison
   as the reader takes more steps (UXF-016, 027, 041). The loan history flows with the
   page. Its previous inner scroll region produced an axe failure after five actions.
2. **Read code.** At 390 px, 67 blocks scrolled sideways. Soft wraps now have a 1.5
   character hanging indent where supported. Copy reads the original source. Long
   unbroken tokens can still wrap inside a name (UXF-053). Round 5 rejected wrapping
   because of page length and extra scrolling to Next. This round shortens the
   production example to its six steps and shows one shared rule test. The complete
   checks still run. At 1280 × 800 the chapter went from 17,110 to 9,996 px
   (UXF-017, 048).
3. **Move through the book.** The heading and the end of each chapter offer the same
   Next destination. The last chapter links back to the overview (UXF-010, 057).
   The production checks both cases. The next-chapter keyboard task took 46 → 23
   actions at 1280 px and 25 → 6 at 390 px. By pointer, the 9 and 10 scrolls fell
   to zero. The same six tasks ran with the original cues and limits.
4. **Use the navigation.** The open Menu has a close icon. Search leaves the wordmark
   visible. The 1024 px sidebar fits every chapter above the fade. The Live label
   has a dot and the headings balance across lines (UXF-065, 066). On each of the 15
   pages, focus Skip, open Menu, dismiss with Escape and open the local outline when
   present. The home and skip links, Menu button, menu links, outline summary and
   outline links account for [461 observations per width](after/targets.json).
   At 320, 390 and 768 px, all were at least 44 px in both dimensions.
5. **Choose the grid.** [The Entaxis UI check](../../fit.spec) uses the chapter groups
   in the exported book. The score sums rows across 1,121 integer widths from 320 to
   1440 px. The [hill climb](after/fit.json) cut the score from 11,790 to 10,766.
   [Exhaustive search](after/optimize.json) found the same minimum among 42 candidates,
   12 feasible. The inclusive breakpoints are 736 and 1088 px. Two-card parts fill
   the row at large sizes. At the narrowest two-column and three-column widths the
   model requires 320 px per card. A single column uses the available width.

## Browser exercise

The [interactive checks](after/runner.json) supplement the initial page scans. Run the
following at 320, 375, 390, 768 and 1280 px in both themes.

1. Copy the Dockerfile and compare it with its source. Open the browser chapter from disk.
2. Run all three scenarios. Open each summary by clicking its centre. Toggle the first
   by Space and Enter. Expect 2, 4 and 5 steps with one refusal in the second.
3. Check out four times, then check in. Expect `none-free` on attempt four. Scan the
   populated runner with axe, including best practices. Verify that every result is
   below its name and that every step fits.
4. Start again. The shelf counts through the whole sequence are 0, 1, 2, 3, 3, 2, 0.
   The 3/3 comparison remains visible. Follow the final chapter's return link.

## Reproduce the comparison

Follow the [build instructions](../../../README.md) and [browser setup](../../README.md).
The standard page and task measurements can be rerun in a fresh directory.

```sh
mkdir -p build/round
node ux/tool/screen-user.mjs site ux/scenarios build/round/screen-user.json
node ux/tool/round.mjs site build/round ux/baseline.json
```

With Entaxis UI v0.2.0 available, `task ui-check ENTAXIS_UI=<unpacked-directory>`
also checks the selected grid and compares both builds. To search the same parameter
space independently, run

```sh
entaxis-ui optimize --param min_card=320 --param 'groups=[2,3,2,7]' --param gap=16
entaxis-ui hill-climb --param min_card=320 --param 'groups=[2,3,2,7]' --param gap=16
```
