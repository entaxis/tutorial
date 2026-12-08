# R-05 decision: take B? Code lines wrap below 30rem instead of scrolling sideways
Finding: UXF-048. Target metric: `code_cut_390`.
A (now):    a long code line scrolls sideways inside its block behind the edge cue (UXF-003). Shot: shots/screener-mobile-ab-deploy-a-web-service-b2-A-390x844-light.png
B (change): below 30rem `.code pre { white-space: pre-wrap; overflow-wrap: anywhere; }` (`R-04/decision-b.css`, built as `build/site-b-r04/`). Shot: shots/screener-mobile-ab-deploy-a-web-service-b2-B-390x844-light.png

| step of the order | A | B | separates? |
|---|---|---|---|
| 1 hard gates (§ 4) | pass: gate_fails 0, axe 0, screen-only 48 of 48 | pass: the same | no |
| 2 open S1, S2 findings (`found_on`, § 5) | 0, 7 | 0, 7: the same records; their `found_on: A` was written when no decision was open (report reviewer, § 5) | no |
| 3 ratchet (§ 6) | `code_cut_390` 65; `looks_max` 10 | `code_cut_390` 0; `looks_max` 11 (next-chapter at 390x844 by pointer, light and dark, one more look); the pages at 390 px 133,026 → 152,469 px in total, a key since R-05 (`pages_390_px`) | trade-off |
| 4 survey (§ 3.1) | no records, n = 0 | no records, n = 0 | no signal |
| 5 reviewers | the report reviewer: A keeps every line whole behind its cue | the heuristic reviewer: B shows every word of 522 lines A cuts (heuristic 10 pass on B) | no: both name the same facts and weigh them differently |

Reviewers:
- heuristic reviewer: B, at 390x844 B shows every word of the 522 code lines that A cuts at the block's edge (65 of 69 blocks scroll on A, 0 on B; heuristic 10 partial on A, pass on B), at the cost of 358 continuation lines without indent, 99 breaks inside a name and pages up to 44 % longer (UXF-053, S3).
- report reviewer: A, B's 0 on `code_cut_390` is its wrap rule rather than readable code: at 390 it draws 511 code rows left of their own indent with no continuation mark, breaks 117 tokens, and makes the pages 19,443 px (14.6 %) longer (how-this-site-is-made 18,434 → 26,523 px), of which the ratchet sees one look, while A keeps every line whole behind its edge cue.
- screeners (not a step of the order, for the record): mobile B, typography B, each naming the missing hanging indent and the split flags as what B needs.

Trade-off: B makes `looks_max` worse (10 → 11, next-chapter at 390x844 by pointer) and the pages at 390 px 19,443 px longer.
Decision id: none: A makes no key worse.
Recommendation: A, from step 6: steps 1 to 5 do not separate A and B, and B makes a key worse.
Default if unanswered by the next round: A, because B makes a key worse (§ 3.4).
Answer: A, 2026-12-08, the default, taken in R-05: the loop runs three rounds and ends with R-06, and the owner's standing rule is to take the reversible option and report it. UXF-048 stays open. What both B readers ask of a wrap (a hanging indent on each wrapped row, no break inside a flag or a name) needs a line of its own in the code block's markup; that is a new B for a later round, not this one.
