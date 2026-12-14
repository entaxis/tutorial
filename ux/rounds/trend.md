# Trend

150 runs a round (15 pages x 5 viewports x 2 themes). Lower is better.

| round | build | gate fails | sideways scroll | wider than window | axe serious | axe nodes | axe best practice | text under 14 px | changes |
|---|---|---|---|---|---|---|---|---|---|
| R-01 before | v0.2.0 (d4860cf) | 58 | 8 | 2 | 82 | 348 | 15 | 150 | |
| R-01 after | d4860cf + R-01 | 0 | 0 | 0 | 0 | 0 | 15 | 150 | UXF-001, 002, 003, 004, 009 |
| R-02 after | e257db8 + R-02 | 0 | 0 | 0 | 0 | 0 | 15 | 0 | UXF-005, 006, 007, 008, 011, 012, 013, 014, 021; screen-only user 40 of 40 |
| R-03 before | v0.3.0 (15b6f84) | 0 | 0 | 0 | 0 | 0 | 15 | 0 (2 with SVG text) | |
| R-03 after | 15b6f84 + R-03 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | UXF-009, 022, 023, 024, 025, 028, 029, 030, 031; screen-only user 48 of 48 |
| R-04 before | v0.4.0 (ed09245) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | |
| R-04 after | ed09245 + R-04 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | UXF-045, 046, 047, 026, 049, 037, 033; decision B of UXF-048 built; screen-only user 48 of 48 |
| R-05 before | ed09245 + R-04 (= R-04 after) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | decision UXF-048: A (B measured in `before-b/`) |
| R-05 after | ed09245 + R-05 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | UXF-055, 052, 043, 056, 051, 035; screen-only user 48 of 48 |
| R-06 before | ed09245 + R-05 (= R-05 after) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | |
| R-06 after | ed09245 + R-06 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | UXF-061, 062, 059, 060, 032, 018 (UXF-019 in part); screen-only user 48 of 48 |
| v0.5.0 | R-06 + every release listed | 0 | 0 | 0 | 0 | 0 | 0 | 0 | UXF-040 at the release (`R-06/release/`); screen-only user 48 of 48 |

Keys added in R-04 (what each counts: `ux/README.md`):

| round | focus unseen | sections unmarked | weak edges | code cut at 390 | longest page px | screen-only actions max | looks max |
|---|---|---|---|---|---|---|---|
| R-04 before | 134 | 140 | 233 | 65 | 16808 | 49 | 10 |
| R-04 after | 0 | 0 | 20 | 65 | 16906 | 49 | 10 |

From R-05 the tool reads `weak_edges` by the box a control draws, at both gating sizes (T19), and
counts `focus_unseen` by stop (T17); R-05 before was measured with it on the R-04 site.

| round | weak edges | browser focus ring | typing scrolls | side column cut at 1024 | pages at 390 px | code cut at 390 | screen-only actions max | looks max |
|---|---|---|---|---|---|---|---|---|
| R-05 before | 56 | 18 | 56 | 45 | 133026 | 65 | 49 | 10 |
| R-05 before, B | – | – | – | – | 152469 | 0 | 49 | 11 |
| R-05 after | 56 | 0 | 0 | 13 | 133062 | 65 | 49 | 10 |

Keys added in R-06:

| round | weak edges | small targets at 390 | tables cut at 390 | menu stays open | pages at 390 px | longest page px | screen-only actions max | looks max |
|---|---|---|---|---|---|---|---|---|
| R-06 before | 56 | 93 | 2 | 28 (probe) | 133062 | 16906 | 49 | 10 |
| R-06 after | 0 | 0 | 0 | 0 | 137563 | 16983 | 49 | 10 |
| v0.5.0 | 0 | 0 | 0 | 0 | 142170 | 17085 | 49 | 10 |

## Round 7

[Grid search, browser exercise and checks](R-07/triage.md). The reference uses the
same Core release as the updated reader. Both builds completed 48 of 48 tasks.

| build | code cut at 390 | side cut at 1024 | pages at 390 px | longest page px | actions max | looks max |
|---|---|---|---|---|---|---|
| [611b1a2](R-07/before/round.json) | 67 | 13 | 145426 | 17110 | 46 | 10 |
| [R-07](R-07/after/round.json) | 0 | 0 | 137102 | 14115 | 28 | 6 |
