# Screener: phone and tablet (haiku), R-01

- [S2] Start page pans sideways at 390: document 565 px wide (h4, h3) — index 390 light, dark — full/index--390x844--light.png — fix: clip the hero element past 390 — S
- [S2] Hero code sample cut at 390; `else none-left;` off-screen, no scroll cue (h3) — index 390 — index--390x844--light.png — fix: wrap at phone widths, right-edge fade — S
- [S2] Code blocks clip long lines at 390 with no scroll cue, and are not keyboard reachable (h3, h9) — a-first-system, run-it-in-your-browser, a-page-and-two-containers, what-changed, the-state-space, scenarios-and-tests — full/run-it-in-your-browser--390x844--light.png, a-first-system--768x1024--light.png — fix: wrap below 480 px, fade, tabindex=0 — M
- [S2] What-changed table squeezed into three narrow columns at 390 (h15, h3) — what-changed — full/what-changed--390x844--light.png — fix: stack rows below 480 px — S
- [S3] Part eyebrows and "tutorial" sub-label at 11.5–11.8 px; hero code 13.8 px (h15) — all chapters 390, 768 — fix: 12.5–13 px eyebrows, 14 px code — S
- [S3] Chapters card wider than the prose column at 768 (h4) — all chapters — a-first-system--768x1024--light.png — fix: same max-width — S
- [S3] Inline code breaks at its hyphen (`none-` / `left`) — index 768 — fix: nowrap on inline code — S
- [S3] Top bar at phone width has no menu; chapters only via the Chapters card at each page top — all chapters 390 — fix: menu button, 44 px target — M

OK: buttons about 45 px tall at 390; pager full width; dark index fine.
Not verified: tap size of runner chips; state graph labels at 390.
