# Trend

150 runs a round (15 pages x 5 viewports x 2 themes). Lower is better.

| round | build | gate fails | sideways scroll | wider than window | axe serious | axe nodes | axe best practice | text under 14 px | changes |
|---|---|---|---|---|---|---|---|---|---|
| R-01 before | v0.2.0 (d4860cf) | 58 | 8 | 2 | 82 | 348 | 15 | 150 | |
| R-01 after | d4860cf + R-01 | 0 | 0 | 0 | 0 | 0 | 15 | 150 | UXF-001, 002, 003, 004, 009 |
| R-02 after | e257db8 + R-02 | 0 | 0 | 0 | 0 | 0 | 15 | 0 | UXF-005, 006, 007, 008, 011, 012, 013, 014, 021; screen-only user 40 of 40 |
| R-03 before | v0.3.0 (15b6f84) | 0 | 0 | 0 | 0 | 0 | 15 | 0 (2 with SVG text) | |
| R-03 after | 15b6f84 + R-03 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | UXF-009, 022, 023, 024, 025, 028, 029, 030, 031; screen-only user 48 of 48 |
