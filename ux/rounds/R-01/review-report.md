# R-01 report review

Verdict: not fit to send as is. Default action: send only with § 4 attached; for the next measure, fix
T1, T3, T4 and T10 in `round.mjs` and measure the build that is to be judged.

Inputs: `report.md`, `round.json`, `shots/`, `ux/tool/round.mjs`, the site. This round has no
recordings, survey, operator notes, README, last round or trend. My numbers come from my own Playwright
runs: `review-probes/recompute.cjs` → `review-probes/recompute.json`, all 150 runs, on the measured
build. That build is tutorial `HEAD` d4860cf, copied to `review-probes/site-r01/` (see § 2.7). No run
tried a network request (every non-`file:` request was set to abort, and none came), no page threw an
error, and the dark theme took effect (body `rgb(6 17 24)` in all 75 dark runs).

## 1. Are the numbers right and meaningful?

The arithmetic is right: I reproduce every summary number with the tool's own rules. Four of the ten
do not measure what their names say.

| metric | report | recomputed | differs | means what it says |
|---|---|---|---|---|
| pages, runs | 15, 150 | 15, 150 | no | yes |
| gate_fails | 45 | 45 by the tool's rules; **58** with axe on all four gating runs | +13 | no: 390x844 dark gates without axe (T4) |
| hscroll | 10 | 10 runs overflow in layout (index, every viewport and theme); **0** runs a user can scroll sideways | −10 as user scroll | no (T3) |
| past_viewport | 0 | 0; my count with clipping also gives 0 elements; 10 runs have 2 pseudo-elements past the edge | no | no: the check cannot fire on any page (T1, T2) |
| header_not_visible | 0 | 0 at the top; 0 after scrolling half the page | no | partly: tested at scroll 0 only (T7) |
| small_text_runs | 150 | 150 (34,684 elements) | no | no: always at its maximum (T6) |
| min_font_px | 10.4576 | 10.4576: `p.rel-tool code`, what-changed | no | yes; the element is not named |
| axe_serious_or_critical | 68 | 68 (run, rule) pairs = 283 nodes from 2 distinct rules; all gating runs: 82 pairs, 348 nodes; all 150 runs: 212 pairs, 860 nodes | no, as defined | name misleads (T5); covers 3 of the 4 gating runs (T4) |
| max_cls | 0 | 0 | no | load only, no interaction |

### Why index "scrolls horizontally" with 0 elements past the viewport

- **The overflow comes from two pseudo-elements, not from any element.** `.hero::before` has
  `inset: -4rem -50vw 0` and `.hero::after` has `inset: 0 -20vw -2rem 10%` (`style.css` 350–367).
  - At 1280 px the hero ends at x 1232. `::before` reaches 1232 + 640 = 1872, which is the reported
    `scroll_width`.
  - At 390 px it reaches 370 + 195 = 565.
  - Hiding `::before` gives 1488 (the reach of `::after`); hiding both gives 1280.
  - Only index has a hero (`review-probes/index-hscroll.json`).
- **Why past_viewport is 0:**
  - (a) The tool walks `document.body.querySelectorAll('*')`, which never returns pseudo-elements.
  - (b) Its `scrollable()` filter skips any element that has an ancestor with `overflow-x` set to
    auto, scroll, hidden or clip. `body` has `overflow-x: clip` (`style.css` 25), so the filter
    skips every element on every page. For `main p` it returns "body clip".
- **Why hscroll is true:** the tool tests `documentElement.scrollWidth > innerWidth + 1`. Because
  `html` is `visible`, the `clip` on `body` passes to the viewport as `hidden`: the viewport clips the
  overflow, but `scrollWidth` still counts it.
- **What a user gets on desktop: no horizontal scroll.**
  - A 400 px sideways wheel and ArrowRight leave `scrollX` at 0 at all five viewports. The control
    works: a vertical wheel moves `scrollY` to 400.
  - Only a script call to `scrollTo` moves the page sideways.
- **Phone:** with phone emulation (`isMobile`, touch, DPR 3) at 390x844, index has a 565 px layout
  viewport (`innerWidth` 565, `visualViewport.width` 390, scale 1). Other pages have 390. The first
  screen matches the round's shot. Whether a user can pinch out or pan to the 565 px width is not
  shown: the synthesized touch gestures moved nothing, the vertical control swipe included
  (`review-probes/mobile-index.json`, `review-probes/mobile-pinch.json`).

## 2. Findings the report misses

1. **The index hero overflow above.** It is cosmetic on desktop, but it makes index's full-page
   shots 1872x3652 and 565x6513, with an empty band right of the header and footer
   (`shots/full/index--1280x800--light.png`).
2. **390x844 dark was never checked by axe.** All 14 pages that fail at 390x844 light fail there
   too: `scrollable-region-focusable`, 65 nodes.
3. **The other viewports were never checked by axe.** All 15 pages have `aria-hidden-focus` at
   1440x900 and 1024x768: the heading anchors are hidden only at 54rem (864 px) and below. Totals over
   the 150 runs: 212 (run, rule) pairs, 860 nodes.
4. **The round's axe tags leave out best-practice rules:**
   - `landmark-unique` (moderate) on the 14 chapter pages: two `<aside>` elements, `.side` and
     `.toc`, without names.
   - `empty-table-header` (minor) on entaxis-and-lean, `th:nth-child(1)`.
   - Evidence: `review-probes/axe-bestpractice.json`.
5. **Code is cut at the right edge at 390 with no scroll hint.** The index hero code ends at
   "none is" and "params.copie" (`shots/index--390x844--light.png`). The report has this only as an
   axe keyboard rule.
6. **What the small text is (1280 light):**
   - code tokens in `pre` at 13.76 px: 2,349 elements;
   - sidebar part labels at 11.52 px;
   - code-bar labels ("spec", "text") at 10.88 px, on 10 pages;
   - the smallest: `p.rel-tool code` at 10.4576 px, on what-changed.
7. **The site changed after the round.**
   - `site/` was rebuilt at 19:57:59; the report was written at 19:55. The tutorial checkout's
     `site/` now differs from `HEAD` d4860cf in 16 files: anchors have `aria-label` instead of
     `aria-hidden`, and `pre` has `tabindex="0"`.
   - The measured build is `HEAD` d4860cf. Its file sizes equal the sizes I read at the start, and
     the recompute on it gives every number in the report.
   - The same 150 runs on the new build (`review-probes/recompute-site-1957.json`) give 4 axe pairs
     and 4 nodes: `scrollable-region-focusable` on how-this-site-is-made and what-changed at 390x844,
     both themes. hscroll is unchanged at 10, because `style.css` is byte-equal.

## 3. Tool defects

- **T1 `round.mjs` 31–37, 44.** `scrollable()` treats `hidden` and `clip` ancestors as scroll
  containers and includes `body`. Input: any page of this site. `body { overflow-x: clip }` excludes
  every element, so past_viewport is 0 by construction. A correct test clips the element's right edge
  by its clipping ancestors, leaving `html` and `body` out.
- **T2 `round.mjs` 41.** Pseudo-elements are never inspected. Input: index.html, whose
  `.hero::before` reaches x 1872 at 1280.
- **T3 `round.mjs` 66.** hscroll is `scrollWidth > innerWidth + 1`: overflow in layout, not a scroll
  a user can make. Input: index.html at any viewport. scrollWidth is 1872 while the wheel and arrow
  keys leave `scrollX` at 0.
- **T4 `round.mjs` 24, 112.** axe runs at only three of the four gating runs. The gate counts a run
  without axe as clean, and the report prints "axe –" (index 390x844 dark). Input: any page at
  390x844 dark. This hides 13 gate failures (58, not 45).
- **T5 `round.mjs` 122.** axe_serious_or_critical sums the rule ids that fail per run. It counts
  neither nodes (283) nor distinct defects (2). Input: any page at 1280x800.
- **T6 `round.mjs` 55, 120.** small_text_runs counts a run if one element is under 14 px. The
  threshold catches 13.76 px code tokens and every page's sidebar labels, so the measure is fixed at
  150/150 and cannot move. Input: any page.
- **T7 `round.mjs` 57–64.** The header is tested once, at scroll 0 after load. Input: any page. A
  sticky header that disappears on scroll would pass.
- **T8 `round.mjs` 97.** Full-page shots take their width from `scrollWidth`, so an overflow the
  viewport clips widens the image. Input: index.html, a 592 px blank band at 1280.
- **T9 `round.mjs` 82.** 390x844 is a desktop window: no `isMobile`, no touch, DPR 1, and the meta
  viewport is ignored. Input: index.html, whose layout viewport under phone emulation is 565 px,
  which the round cannot see.
- **T10 `round.json`.** No record of which build was measured: no commit, dirty state or file
  hashes. Input: this round, whose site was rebuilt 3 minutes after the report and now gives other
  axe numbers.
- **T11 `round.mjs` 92.** A fixed `waitForTimeout(400)` (a sleep) stands in for a ready condition.
  No network blocking, so a page that fetched from another host would be measured with whatever the
  network returned. No effect this round: no page asked for the network.

## 4. Caveats to send with the round

- The numbers are for tutorial `HEAD` d4860cf, not the site on disk now (rebuilt 19:57:59; axe on it:
  4 pairs, 4 nodes).
- hscroll 10 is overflow from a decorative pseudo-element on index. No desktop user can scroll
  sideways. Index still fails all four gating runs on axe.
- past_viewport 0 and header_not_visible 0 are zeros by construction (T1, T7), not evidence. My
  checks, which can fire, also find no element past the edge and the header visible mid-page.
- gate_fails is 58 with axe at all four gating runs.
- The 68 axe count is (run, rule) pairs. Two rules account for all of it: `aria-hidden-focus` on
  heading anchors, and `scrollable-region-focusable` on `pre` and `.table-wrap`.
- small_text_runs (150/150) cannot move; use small_text_count or a lower threshold.
- 390x844 is a narrow desktop window, not a phone.

## 5. Decision

No decision this round: the round dir holds no A and B measurements.

Decision: no view, no design decision is open in R-01 and the round dir holds no A and B measurements to separate.
