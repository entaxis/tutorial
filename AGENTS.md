# tutorial

Read `../org/docs/rules/agent-rules.md` before you work: org's rules book (`org/.model/rules.spec`)
binds every session and sub-agent (`adr-0206`). This file is an orientation map only.

The Entaxis language tutorial and its site, produced and verified in Entaxis on the public release
(`entaxis/tutorial`, public).

## Layout

| Path | What |
|---|---|
| `content/` | Page Markdown sources |
| `spec/` | Site production, outline, design, walkthrough and record-writing tools |
| `records/`, `site/` | Recorded state graphs/measures and generated static site |
| `docs/` | Documentation and `docs/agent-reference.md` |

## Docs

- `docs/agent-reference.md` — full layout, walkthrough and publishing notes.

## Commands

Run checks through `slot` (never `slot --local`):

- `slot task check` — repository gate.
