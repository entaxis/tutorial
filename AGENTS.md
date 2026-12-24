# entaxis/tutorial

Read the rules of the organization to the end before you work: `docs/rules/agent-rules.md` of the
private repository https://github.com/entaxis/org, whose checkout stands beside this one as `org`. They
bind every session and every sub-agent here, and a brief to a sub-agent starts with
`docs/rules/wave-brief.md` of the same place.

A self-contained tutorial site about entaxis (what it is, how it differs from Lean, how its
systems are tested and model-checked, what it does, what changed in each release of the tutorial),
produced by a system written in entaxis. The owner, 2026-12-07: "write the production process of
that website/tutorial in entaxis itself. everything needs to be formalized. content comes from
markdown documents. content + structure must be seperated".

## Layout

- `content/*.md`: the text of every page, prose only. A file's first block is its title (a
  level-one heading); its first paragraph is its lead. No HTML, no front matter.
- `spec/tutorial-outline.spec` (package `tutorial-outline`): the structure. `tutorial_book()`:
  four parts in order (Understand, Write, Check, Use), each chapter's file and text; `tutorial_site()`;
  one `data-input` per markdown file, named after it (`what-is-entaxis.md` → `what_is_entaxis_md`)
  and in book order; a code-tree input listing `content/`. A page is named after its file
  (`a-first-system.md` → `a-first-system.html`). Its parts, in `spec/tutorial-outline/`:
  - `labels.spec`: the words the pages put around the text (`tutorial_labels`).
  - `sources.spec`: the files the pages show besides the text, each list with its data-inputs, in
    book order: the packages excerpts may come from (`tutorial_specs`, every file of a package
    joined by `package_text`), the state graphs (`tutorial_graphs`), the runtime
    (`tutorial_runtime`), the shown files (`tutorial_texts`), the records of the tutorial's releases,
    oldest first (`tutorial_releases`).
  - `glossary.spec`: the words the tutorial explains, each with the file of the page that explains
    it (`tutorial_glossary`; the walkthrough's `ev_glossary` and the search read it), and the words
    a reader searches a section by that its text lacks (`tutorial_search_words`, by file and
    anchor: `install`, `download` lead to "Before you start", UXF-023).
- `spec/markdown.spec` (`tutorial-markdown`): the markdown reader (`read_markdown`: headings,
  paragraphs, fences with `key=value` info words, one-level lists, quotes with `[!NOTE]`-style
  alerts, pipe tables with `\|` escapes, breaks; inline code, strong, emphasis, links, images, no
  nesting) and the highlighter (`highlight`: `spec` and `sh`). A block is `{kind, ...}`, a run of
  inline text `{kind, text}`.
- `spec/design.spec` (`tutorial-design`), `spec/design.css`, `spec/media.css`: every colour written
  once as RGB numbers (`brand`, `code_colours`, `light_tokens`, `dark_tokens`; `theme` holds both
  schemes); the WCAG 2.1 contrast of text and its ground (`text_pairs`, 4.5:1) and of any other mark
  and its ground (`mark_pairs`, 3:1), `contrast_findings`; the style sheet (`style_sheet`: the tokens
  via `css_rule`, then `design.css`, the CSS of each special block, `media.css` last);
  `type_findings` (rule `small-type`): every `font` and `font-size` of the style sheet sets 14 px
  or more, a size under `1em` only inside `max()` with a floor of `.875rem`. A code span is a chip
  (`Chip` in `pages.spec`, `code_words`): one word `<code class="chip">`, several
  `<code class="chip-words">` with a span per word, so it breaks at its spaces only.
- `spec/tutorial/page.spec` defines both page trees and the responsive frames. Keep structural
  layout, reading order and links there. `spec/ui/entaxis-ui/page.spec` checks the projected nodes.
  `task pages` exports the edition consumed by `Doc` to `build/pages.json`. The web adapters
  are `DrawNode` in `spec/pages.spec` and `page_styles` in `spec/tutorial/page-style.spec`.
  Preserve source diagnostics and test both sides of any changed breakpoint.
  With the unpacked Entaxis UI v0.2.0 release, run `slot --here task ui-check ENTAXIS_UI=<path>`
  after `task build`. It loads the application without `spec/ui/` against the release's page
  and web packages, compares the full edition and every web file, then checks the chapter
  groups in `ux/fit.spec`. Keep the SDK external. The public build must stand on its own.
- `spec/ui/entaxis-ui.spec` holds the self-contained Entaxis UI chapter definition and typed
  projection. Keep it compatible with the pinned tutorial release. `spec/ui/entaxis-ui-web.spec`
  owns the escaped link and card CSS. The tutorial still owns the list, routes and theme.
  Validate the card against the composed page table before writing drafts. Check the original
  links with `task original-cards` and the small label books with `task card-fixtures`.
- `spec/pages.spec` (`tutorial-pages`): page components, top-down from `Doc`, with a comment
  tree of which component draws which (`refs` does not follow JSX); `Icon` draws `mark.svg` from
  the theme. It declares `pre`, `hr` and `script`, which std `html` lacks.
- `spec/tutorial.spec` (package `tutorial`): `tutorial/Production`, six stages (`gather`, `parse`,
  `compose`, `render`, `inspect`, `publish`), the contract `publishable`, the rules (the refusals of
  `publish`) and the scenarios: `publish` over the real book, `a-broken-rule-is-refused` with a case
  per rule, the fixture books. Its parts, in `spec/tutorial/`, one per stage:
  - `gather.spec`, `parse.spec`, `excerpts.spec` (cutting a region out of a package, for parse),
    `compose.spec` (`expand_block`: one switch on a block's kind), `render.spec`, `inspect.spec`;
  - `search.spec` (for render): `search-index.js`, the search index (every page, every heading with
    its anchor, the words under it, the one-word code spans its paragraphs open with, the glossary
    terms it is the section to read for, the words `tutorial_search_words` gives it), and `nav.js`
    (`spec/nav.js`), the script of the bar on top. `search_find` ranks the hits as `nav.js` does
    (heading 8, opening code term 6, word 4, inside a word 2, page title 1, the defining section of
    a glossary term ahead of all; UXF-025); a change to one is made in both. The start page
    defines no glossary term (it names them in one line; the chapter is the section to read), so
    the index carries none for it. `nav.js` keeps the
    query in the page's history state, so Back brings it back to the field;
  - `findings.spec`: `finding`, `no_finding`, `rules` (read from the refusals), `found_in_time`;
  - `fixtures.spec`: the books of the scenarios (`small_book`, `breaking_book`).
- The special blocks, each in one package with its CSS beside it; its components are in
  `pages.spec` (`fmt` cannot hold a JSX component):
  - `spec/runner.spec` (`tutorial-runner`), `spec/runner.js`, `spec/runner.css`: a ```` ```runner
    system=<placed system> ```` block places a runner; `runner_block` draws it from the browser unit
    (the CLI's expected rows, controls, start state), `runner_files` are the files it loads. The
    script loads `runner/units.js` and `runner/module.js` on the first click, runs the module in a
    Worker (falls back to the page) and confirms each row by value (keys sorted: the language
    normalises key order when it reads `unit.json`).
  - `spec/charts.spec` (`tutorial-charts`), `spec/charts.css`: `graph_block` and `graph_drawing` (a
    `check-model --graph` graph as a drawing: one varying field a row, two a grid, more layers by
    depth; self-loops not drawn; a verdict's `path` lit); `graph_record` and `GraphRecord`.
  - `spec/releases.spec` (`tutorial-releases`), `spec/releases.css`: `releases_block` and
    `release_summary` (a record of a release of the tutorial summed up: pages added, changed,
    removed with their titles; packages added and removed; changed packages with their
    declarations, notes and bumps, largest bump first; the release's bump, the largest of its
    packages').
- `spec/examples/library.spec` (`library`, world layer): the example package. `Branch` (two
  shelves, `keep` param) carries three properties, one of them the first draft (`keep` 0) expected
  `violated` with a 5-step path, and `explore { depth: 6; }`. Every `spec` code
  block of the content is an excerpt of a package listed in `tutorial_specs`.
- `spec/examples/library-search.spec` (`library-search`, world layer, in `CANONICAL`): the searches
  given a composition's operations. `LibrarySearched` (`library/Library` with `explore { actions;
  inputs; }`, region `searched`: 4 states, 10 transitions), `FirstLibrary` (the first version, no
  carry: property expects `violated` at length 4), `TwoProcessesSearched` (`library-web`'s
  two-process library: a delayed `lent` crossing breaks the invariant, property expects `violated`
  at length 1). Its digest is in no session record: a change needs no `task session`.
- `runtime/`: the browser unit of `library/LibraryInBrowser` (`task unit`, held fresh by `task
  check`), the interpreter as WebAssembly as base64 text and the release's `release.json` as
  `entaxis-release.json` (`task module`, both held to the release by `task check`). The module is
  the release archive's `lib/entaxis_systems.wasm`, the interpreter of the binaries' commit of
  core, which `release.json` names (`core`, and `module` with its sha256 and size);
  `tutorial_runtime().commit` reads it there. Unit and module must be of one commit (rule
  `runner-version`). `--as tree` cannot write bytes (an `{octets}` value comes out as YAML), so
  the module ships as text inside a script.
- `records/graphs/`: `check-model --graph` of `library/Shelf` and `library/Branch` (`task graphs`:
  `tutorial-tools/Graphs`, scenario `write`, `-p out=<dir>`: the model checker through
  `entaxis-cli`, then one `tutorial-charts/GraphRecord` (`spec/charts.spec`, `fn graph_record`) per
  graph reads its file, writes the record and removes the file: the fields `written` and
  `profile.ms` of every graph taken out and the graphs sorted by params, so `task check` can
  compare: `check-model` wrote them in another order inside `task check` than alone). Tool code is
  entaxis, not Python (the owner, 2026-12-07); a sed of it stripped `ms` from the first graph of a
  line only. A ```` ```graph name=<record> <param>=<value> ```` block draws the graph of that
  record built with those params (none: the graph of no params).
- `records/releases/<version>.json`: what changed in a release of this tutorial (the owner,
  2026-12-07: "the 'what has changed' was meant for the tutorial, not for entaxis"). A release is
  a tag `vX.Y.Z` of this repository. `task release VERSION=vX.Y.Z PREV=vA.B.C` records the working
  tree against tag PREV (then the release commit, then its tag); `REV=<tag>` records an existing
  release from its tag, `PREV` empty for the first (`tutorial-tools/ReleaseRecord`, scenario
  `record`). Fields: `version`, `previous` (null for the first), `date` (the tagged commit's day
  in UTC by `repo log`, or the day the working tree is recorded, by the clock), `tool` (`--version`
  of the `entaxis-systems` that compared), `pages` (every `content/*.md`: `file`, `title`, `status`
  added/removed/changed/same by the digest of its text), `packages` (every package of `spec/**`,
  paired by package name: `package`, `file` of its root, `diff` as `diff --json` printed it).
  Revisions are read by the CLI's own git (`entaxis-cli` `archive` = `repo archive` into
  `build/release-record/a` and `b`, `commit-time` = `repo log`), no git program. The world of the
  differences (`rr_world`): the roots of the release's `entaxis.world.yaml` inside the repository,
  in its tree; the same roots in the tree before, `spec` given by its file `design.css` (a root
  that is a file stands for its directory: what a package before reads lies under a root, and
  its packages are not loaded twice); then `ENTAXIS`'s `pillars`, `std` and the `DOMAIN_FILES`
  (`-p domains`) for every revision. A `../` root of a revision names the catalog of the release
  it was built on (0.3.0's no longer loads: `yaml!` blocks, `web-formats` moved to `std`), so it
  is left out. The release's side of a pair is the package by name (parts loaded); the side
  before is its root file in the tree, whose parts beside it `diff <file>` reads with it (0.3.0
  read the root file alone, so the tool joined the parts into it up to then), a side without the
  package a stub `package <p>;`; operands named `a/` and `none/` (`rr_operands`).
  All differences in one `exec_all` (`JOBS` at once, default 1). A record needs an entry in
  `tutorial_releases` and a `data-input` (`spec/tutorial-outline/sources.spec`); a ```` ```releases
  ```` block lists them. Rules: `release-order` (each release follows the one listed before it and
  names it), `release-tool` (each record's `tool` is `entaxis-systems` at commit
  `tutorial_runtime().commit`, clean: the entaxis release the tutorial is built on),
  `unlisted-release` (every file of `records/releases/`, read by the tree input `release_files`, is
  in `tutorial_releases`: v0.3.0 and v0.4.0 were recorded and left out until v0.5.0, UXF-040). After moving
  to a newer entaxis release, write every record again from its tag (`REV`, `PREV`). The old
  rule `release-pin` is gone: the runner's pin is held by `runner-version`.
- `site/`: the generated site. Never hand-edit. Opens from the file system; no server needed
  (`fetch` and file Workers are blocked on `file://`, so data comes as scripts and the Worker from a
  Blob).
- `build/` (run home, `site.next`, `site.prev`): ignored.
- `deploy/shelf/Dockerfile.txt`: the image of `library/ShelfService` (`.txt`: a data-input reads a
  file with no known extension as YAML). Base `distroless/cc-debian12:nonroot` by digest: the
  0.3.0 binaries needed glibc 2.34 or later, libm and libgcc_s (0.6.3's are static). `task image`
  copies the build context into `build/shelf-image/` and builds `entaxis-tutorial/shelf:<version>`
  (`tutorial-tools/ShelfDeploy`, scenario `image`); `task session` (scenario `session`) runs it on
  a free loopback port, waits for the log line `command(s) replayed` (a followed `docker logs`,
  no polling), records `records/deploy/shelf-session.txt` (first line `library sha256:<digest of
  library.spec>`, rule `stale-record`), removes container and volume, and writes the record only
  when every command succeeded. A ```` ```<lang> file=<path> ```` block shows a text of
  `tutorial_texts` without that first line (rule `unknown-file`). Run the session with `task
  session LABEL=claude.pid=$CLAUDE_PID` (the machine's hook asks for the label; the spec holds
  none).
- `spec/examples/library-web.spec` (`library-web`, world layer, not in `fmt`: the 0.3.0 printer
  turned its JSX into `yaml!` and `-> html` into `-> Any`, the 0.6.3 one moves its excerpt
  marks): the page (`DeskPage`, `DeskWeb`, `LibraryWeb`, served by `entaxis-realize serve
  --page page`), the front of two containers (`ShelfOverHttp`
  calling the back over `boundary-http::http`, `LibraryFront` with `#[host]` scenarios), and the
  two-unit placement (`LibraryApart`, `LibraryTwoProcesses`). It needs 18 files of the release's
  `domains` (the `uses` closure of `boundary-http`; `web-formats` is in `std` since the move from
  0.3.0): listed in `entaxis.world.yaml` and as `DOMAIN_FILES` in the Taskfile (`DOMAINS`, the
  `-w` flags, made from it). `deploy/library/`
  (Dockerfile, `compose.yaml.txt`): `task library-image`, `task library-session`
  (`tutorial-tools/LibraryDeploy`; records `records/deploy/library-session.txt`, first line naming
  the digests of `library` and `library-web`; both ports on free loopback ports, `FRONT_PORT` and
  `BACK_PORT` set to `127.0.0.1:`); run it with `LABEL=claude.pid=$CLAUDE_PID`: `docker::Docker`
  writes `build/library-session/labels.json`, a compose override that labels both services.
- `entaxis.world.yaml`: roots `spec`, `content`, `runtime`, `records`, `deploy` and the 18 domain
  files of the release (their paths name its version); run home `build/run`; `realizations` (the
  reading script, its report, `site/`), which
  `task check` holds with one `entaxis-realize ... batch --check` (`entaxis-realize` reads them
  from the manifest but ignores its roots, so it keeps `WORLD`). Without `-w`, `entaxis-systems`
  takes `pillars` and `std` from the release's library. Keep them out of the default roots
  so `test` runs the packages used by the tutorial. The browser unit uses
  `-w spec/examples/library.spec --closure library`. Its `synthesize --verify` result must be
  identical to the reader's command from the repository root, including the world digest.
- `spec/tools.spec` (`tutorial-tools`, `layer world;`): the tools that keep `records/` current,
  each a composite of a vendor part and a part of its own, stepped by its scenario (step arguments
  read `params` and `parts.<p>.<field>`): `Graphs`, `ReleaseFiles` + `ReleaseRecord`,
  `ShelfSession` + `ShelfDeploy`, `LibrarySession` + `LibraryDeploy`. Each keeps the failures of
  the commands it ran and writes nothing when one failed. Under `test` no call is made; scenarios
  with recorded answers replay each tool offline (`a-graph-is-recorded`, `a-release-is-recorded`,
  `a-session-is-replayed`, ...).
- `spec/vendors/entaxis-cli.spec` (`entaxis-cli`): `entaxis-systems` as an installed program
  (`version`, `check-model`, `diff-all` over `exec_all`, `commit-time` by `repo log`, `archive` by
  `repo archive`); the first `entaxis-systems` on the search path runs: an `env` that sets `PATH`
  is refused `not-env` since 0.6.3, so the Taskfile puts the release's `bin/` first (`ON_PATH`).
  `spec/vendors/docker.spec`
  (`docker`): `build`, `run`, `port`, `restart`, `logs`, `remove`, `remove-volume`, `follow` (a
  `spawn` of `docker logs --follow --since` that returns at a line), `unfollow`, `compose`,
  `compose-port`, `compose-follow`, `label-services`; `label` is the label every container gets.
- No bare `Any` (the owner, 2026-12-08: "once I was asking for not using Any type"): every
  function, state field and input takes and gives declared types, each a `struct` in the package
  that uses it (`#[open(true)]` for a document another tool writes: the graph record, `diff
  --json`, the browser unit). `Any` stays only where the type is the caller's or the record's
  (a param or field value of the system shown, a JSON Schema, the model's answer, the search
  index's rows of mixed kinds, `exec_all`'s answer: ES408 on any other) and the `///` summary
  says so; 23 such on 2026-12-08, and `library/ShelfService.shelf`, whose `-> Any` the 0.3.0
  printer writes.
- No script files (`.sh`, `.py`, ...; the repository's organization refuses them): a step of a
  workflow is an operation of a specification run by `entaxis-systems run --system <S> --scenario
  <s> -p name=value --execute`. The Taskfile keeps one-line shell only (`rm`, `mkdir`, `cp`,
  `cmp`, `diff`; the swap of `task build` and the build recipe of `task module`).
- `spec/eval.spec` (`tutorial-eval`, `layer world;` so it may use a vendor package): the
  walkthrough, a model reading the tutorial as a newcomer (the owner, 2026-12-07: "a claude-code
  based eval simulating a clueless user reading the tutorial ... return structured data for each
  step ... then we use that as feedback loop", then "all of the eval code needs to be written in
  entaxis"; "find measurements and kpis for the quality of the tutorial, optimize against them";
  "explore some variations of the flows"). `ev_readers` (personas: `app-developer`,
  `ops-engineer`, `formal-methods`), `ev_flows` (page lists: `book`, `build-first`,
  `quick-start`, `ops`), `ev_kpis` and `ev_targets` (per walk: confidence, hard pages, stops
  before the end, unexplained words, unclear points and questions per page, what the reader can
  do at the end; per text: words per sentence, share over 30 words, `early_terms` from
  `ev_glossary`, the page that explains each word). Every walk adds its measures, labelled with
  ROUND, FLOW and READER, to `records/eval/kpis.json`; `walkthrough.md` tables them against the
  targets. Two equal walks differ by about 0.7 in unexplained words per page and 2 in "can do",
  so a change smaller than that is noise. `would_stop` counted the last page of every flow
  (rounds r1, r2); `stops_before_end` (from r3) does not. `ev_schema` (the JSON schema of one
  answer), `ev_pages`
  (each page as text: excerpts cut in, runner, graphs and releases described in words), `Script`
  (writes `records/eval/script.json`, `task walk-script`, held fresh by `task check`), `Reader`
  (one page per turn, keeps the answers, writes the report), `Walkthrough` (Reader linked to
  `claude-code::ClaudeCode`; scenario `walk`, `task walkthrough`, writes
  `records/eval/walkthrough.json`), `Report` (`task walk-report`: `walkthrough.md` from the
  `.json`, no model call; held fresh by `task check`). Under `test`, `walk` makes no call and
  stops after one turn; two scenarios replay recorded answers (`#[host]`). One walk of 15 pages
  cost 0.45 USD on the default model (2026-12-07).
- `spec/vendors/claude-code.spec` (`claude-code`, vendor): one headless turn of `claude -p` per
  `ask`: `--output-format json --tools "" --setting-sources "" --system-prompt ... --json-schema
  ...`, `--resume <session>` after the first turn. `--setting-sources ""` keeps the machine's
  CLAUDE.md and hooks out. `effects exec`, `confine { programs: ["claude"] }`, `stand_in` on the
  open security gap `agent-cli-installed-program` (ES430 otherwise). `total_cost_usd` of a resumed
  session is its running total, not the turn's: `cost` keeps the largest seen, never a sum.
- A system with `effects fs` needs `confine { roots: [...] }` (relative to where the run starts);
  without it `run --execute` refuses every path at the first write, after all calls before it.
  `run` writes its process record under `--logs` (default `.entaxis-run` of the working
  directory, not of `--run-home`): the tasks pass `--logs build/run/.entaxis-run` (`RUN`).
- `ux/` (`ux/README.md`): UI rounds on `site/`. `ux/tool/round.mjs` (Playwright and axe-core;
  `ux/tool/*.mjs` are the repository's only code outside entaxis and the site's scripts: entaxis
  drives no browser) measures 150 runs, every text at its rendered size (SVG text included), and,
  given `ux/baseline.json`, exits 1 on a value worse, better and not taken in, or missing; the
  screen-only user's keys of the baseline are read from `<round dir>/screen-user.json`, so run
  `screen-user.mjs` into the round dir first.
  `ux/findings/UXF-nnn.md`: one record per finding; a closed S1 or S2 record names its regression
  asset, a rule of `spec/tutorial/inspect.spec` (the list in `ux/README.md` § Regression assets),
  examples, or a screen-only task. A round: measure into `ux/rounds/R-nn/before`, five screeners
  and two reviewers, `triage.md` (at most five changes, every S1 in, cost 1 for every finding),
  build each change against a rule that refuses it first, measure `after`, move
  `ux/baseline.json` and a row of `ux/rounds/trend.md` in the same change.
  - `ux/tool/screen-user.mjs`: the screen-only user (hard gate 4). Plays every
    `ux/scenarios/<name>/task.json` (start page, target, cues, limit of actions per mode) at
    1280x800 and 390x844, light and dark, by pointer and by keyboard alone (Tab, Shift+Tab,
    Enter), using only controls fully in view and not covered; exits 1 when a task is not
    completed within its limit (`slot --here node ux/tool/screen-user.mjs site ux/scenarios
    <result.json>`).
  - `spec/ux.spec` (`tutorial-ux`, in `CANONICAL`): `Findings`, run by `task check` (`run
    --execute`), fails on a closed S1 or S2 record of `ux/findings/` whose `regression_asset` is
    missing, empty or `none`. It lists and reads the directory at run time: a `data-input` reads
    one file, and a `tree` input gives no text (ES102 on `text: true`).
  - CI job `ux` (`.github/workflows/site.yml`): builds the site, runs `round.mjs site <dir>
    --gates` and the screen-only user; hard gates only (`gate_fails` 0, every task completed), no
    baseline comparison (the runner's fonts differ); `deploy` does not need it.
- `spec/files.spec` (`tutorial-files`, in `CANONICAL`): `Files`, a rule book (std `agent-rules`)
  over the files git tracks, run by `task check` (`rules check --book tutorial-files/Files`, `--on
  repository` for the names, `--on text` for the first lines). It refuses a Python file. The
  examples of a rule are its tests; outside a git repository the command fails.

## Rules the production enforces

- A `spec` block in markdown is ```` ```spec excerpt=<package>#<region> ```` with an empty body;
  the region is the lines between `// excerpt <region>` and `// end <region>` in that package,
  marks of other regions dropped, common indent removed. `excerpt=<package>` alone is the whole
  file. A typed-in `spec` block is the finding `unchecked-spec`.
- Every rule is a refusal of `publish` in `spec/tutorial.spec`, its `///` line `<stage>: <what it
  asks>`; `rules()` (`spec/tutorial/findings.spec`) reads them, and two invariants hold every
  finding to a declared rule and to a stage that has run. `publish` is refused by the rule's name
  while a finding is open; the failing `expect` of the scenario `publish` prints the findings.
- Excerpt marks in a package that `fmt` formats: `// end a` and the next `// excerpt b` must be
  adjacent lines, and regions follow the canonical declaration order (functions, contracts,
  systems, then inputs), else `fmt` refuses the file. A region may be in any file of a package.
- Every page's text (excerpts cut in) is in `records/eval/script.json`, and `task check` holds it
  and `site/` to a fresh run: a change to a page or to code a page shows needs `task walk-script`
  and `task build`.

New chapter, so `task check` passes:

1. `content/<name>.md`: a level-one heading first (its title), then a paragraph (its lead); a
   `spec` block only as an excerpt.
2. `spec/tutorial-outline.spec`: `data-input <name>_md { file: "../content/<name>.md"; }` in book
   order, and `{file: "<name>.md", text: <name>_md()}` in its part of `tutorial_book()` (a file
   without one is `orphan-source`).
3. An excerpt from a package not yet in `tutorial_specs` (`spec/tutorial-outline/sources.spec`):
   add it there. A shown file: a `data-input` and an entry in `tutorial_texts`; a graph: a record
   by `task graphs` and an entry in `tutorial_graphs`.
4. `task fmt`, `task walk-script`, `slot --here task build`, `slot --here task check`.

New rule, so `task check` passes:

1. The check, in the part of `spec/tutorial/` named after the stage that finds a break: each break
   `finding("<rule>", <where>, <what>)`, added to that stage's findings (`gather_findings`,
   `parse_findings`, `inspect_findings`).
2. In `spec/tutorial.spec`, a refusal of `publish` among its stage's: `/// <stage>: <what it
   asks>` then `require no_finding(state.findings, "<rule>") else <rule>;`.
3. A book that breaks it, in `spec/tutorial/fixtures.spec`: its texts in `breaking_texts` or its
   other fields in `breaking_fields`, by the rule's name; and a case `{rule: "<rule>", found:
   [...]}` (each finding as `<rule> <at>`) in `a-broken-rule-is-refused`.
4. `task fmt`, `task walk-script` (the chapter "How this tutorial is made" shows the refusals and
   the cases), `slot --here task build`, `slot --here task check`.

## Commands

- Language: release 0.7.5 at `../entaxis/dist/entaxis-0.7.5-x86_64-unknown-linux-gnu`
  (`ENTAXIS_VERSION`, from which `ENTAXIS` is made, in the Taskfile). Its standard library is
  found next to `bin/`, its interpreter module in `lib/`.
- `task move`: after moving to another entaxis release (below), the module, the unit, the
  graphs, every release record from its tag, the reading script, its report and the site again.
- `slot --here task check`: `check`, `test`, `fmt --check` of the code packages (`CANONICAL`), the
  closed findings (`tutorial-ux/Findings`), the tracked files (`tutorial-files/Files`), the
  unit and the graphs written again and compared, and the realizations of `entaxis.world.yaml`
  (script, report, `site/`) held to a fresh realization (`batch --check`, ES520/ES521).
- `task graphs`: the state graphs again, after a change to `spec/examples/library.spec`.
- `task release VERSION=vX.Y.Z PREV=vA.B.C`: the record of a release of the tutorial made from
  the working tree, before its commit and tag; `REV=<tag>` for an existing release. One `diff`
  per package with its scenarios run; start it in the background.
- `task session`, `task library-session` (each builds its image first), `task image-check`,
  `task library-image-check`: with `LABEL=claude.pid=$CLAUDE_PID` on this machine.
- `task unit`: the browser unit again, after a change to `spec/examples/library.spec`.
- `task module`: the release's interpreter module (`lib/entaxis_systems.wasm`) as base64 text and
  its `release.json`, into `runtime/`. Nothing is built: the tutorial no longer compiles the
  module from core's source (it did up to release 0.3.0).
- `slot --here task build`: realizes `tutorial/Production` scenario `publish` into
  `build/site.next`, then swaps it in as `site/`.
- `task fmt`: canonical form of the files of `CANONICAL` (Taskfile): every `.spec` file but
  `pages.spec`, `entaxis-ui-web.spec` and `examples/library-web.spec`: the 0.3.0 printer turned a JSX component into
  a `yaml!` block, and the 0.6.3 one keeps it but moves their excerpt marks. A new `.spec` file
  goes into `CANONICAL` unless it holds a component.
- Screenshots for a visual check: the headless shell under `~/.cache/ms-playwright/`,
  `--window-size=1440,1000 --screenshot=<png> file://<abs>/site/<page>.html`; dark scheme with
  `--blink-settings=preferredColorScheme=0`.

## Each entaxis release moves the tutorial

The owner's decision D7 A (2026-12-12): the tutorial follows every release of entaxis. The release
run of `entaxis/entaxis` (its `AGENTS.md`, § A release) ends with the step "tutorial moved to the
release, `task check` green", made on a branch of this repository once the release is published:

1. The release: `ENTAXIS_VERSION`, `ENTAXIS_TAG` and `ENTAXIS_SHA256` in
   `.github/workflows/site.yml` (the tag and the sha256 of the published Linux archive),
   `ENTAXIS_VERSION` in `Taskfile.yml`, the version in the 18 domain roots of
   `entaxis.world.yaml`; the archive unpacked as
   `../entaxis/dist/entaxis-<version>-x86_64-unknown-linux-gnu/`.
2. `task move`, then `task session` and `task library-session` (Docker, with `LABEL`): the
   sessions record the new binaries' answers and the packages' digests.
3. Every fact of `content/` and `README.md` that names a release (`git grep -n` the old version):
   the version, the counts and the quoted output, each from a run of the new release; the
   developer tools' version from the release published with it.
4. `task check` green on that tree, and `site/` the one `task build` writes.

## Language facts met here (0.3.0; those marked 0.6.3 seen at the move to it)

- 0.6.3: an undeclared field read on a closed record is ES307 at check time, even where a
  `default(...)` would cover it (`parse_page` takes a `Chapter`; `home_chapter` gives the start
  page one). `fmt` writes `Map<V>` as `Map<String, V>` (ES310).
- `fmt` of 0.3.0 printed every query's result type as `Any` (`-> ShelfStock`, `-> Int` came out
  `-> Any`); 0.6.3 keeps the type, and `check` warns that `Any` is to be refused (ES311).
  `library/ShelfService.shelf` still answers `-> Any`.
- 0.6.3: `serve` answers a request that changes state only for its own addresses at the port it
  bound, or a host `--allow-host` names (403 `foreign-host` otherwise): the images take
  `--allow-host 127.0.0.1`, the compose back `--allow-host back`. A refused form post answers
  its `{"reason": ...}` to a browser too (0.3.0 drew the page unchanged).
- `spec_source(p)` reads a file only when the scenario's own expressions call it (directly or
  through declared functions); inside an operation it fails. So the book carries the texts.
- A package over several files: the root file `<p>.spec` beside a directory `<p>/` of parts, each
  starting `part <p>;` (no `///` line before it) and holding declarations only (no `use`, no
  `source`). Every name is the package's, whichever file declares it. A data-input path in a part
  is relative to the root file's directory, not the part's. `spec_source(p)` gives the root
  file's `text` and `parts`, a list of `{file, text}`.
- `#[cases([...])]` rows need not have the same fields: `default(case.book, case.rule)` reads one
  that only some rows have.
- `synthesize --target browser` takes into the unit every function of the world whose name is a
  word of a declaration it holds, summaries included: a tutorial function named `reaches` (a word
  of a summary in `math`) put `tutorial` into the browser unit, and `task check` failed at `cmp`.
  Give a tutorial function a name of two words joined by `_` (`link_reaches`).
- A data-input reads `.md` and `.txt` as text and `.json` as a document; `.spec` would be read as
  YAML. Use `spec_source` for specs. A data-input outside the roots is ES1129: `runtime` is a root.
- A component result passed as an argument to another component is escaped; compose through a
  component's `let` (`let d = Para(...); ... {let.d}`), which draws it as markup.
- std `html` has no `script`, `style`, `pre` or `hr`. The scripts are `nav.js` (every page: the
  search, loading `search-index.js` on first use, and the menu below 64rem), `copy.js` (a page
  with a code block: its Copy buttons) and `runner/runner.js`;
  the rule `script` refuses script text in a page and any script that is no file of the site.
- `--as tree` puts its "Generated by entaxis" line after the first line of a file; `Doc` writes a
  line break after the doctype so the line lands there and not inside a `<pre>`.
- A delivered event that is refused does not undo the step that emitted it (chapter 4).
- `given { <state field>: v }` sets state; not `given { state: {...} }`.
- `fmt` moves an `// end x` mark that stands right before a closing brace into the first member of
  region `x` (it then ends inside that member; `close_braces` closes the braces it leaves open). Put
  another member after an end mark; a system's `explore {}` (no `///`) comes after its properties.
- Canonical member order puts properties after scenarios.
- `test` runs a system's declared properties too (`ok <system> / property <name>: holds`).
- A property with `expect: "violated"` marks its path `role: "witness"`, not `counterexample`.
- `explore` without an `explore {}` block searched to depth 4 here.
- `explore` and `check-model` take only the system's own operations by default: `check-model
  library/Library` (no operations of its own) is one state, `"actions": 0`, an empty search, not a
  composition the searches cannot step. `explore { actions: ["desk.check-out", ...]; }` gives them
  a part's operations, `inputs: {"desk.check-out": {card: ["", "c-1"]}}` their input values;
  `check-model` reads the same block. Without `inputs` a `String` input got a value of the
  search's own (the desk's every check-out refused), an `Int` input none. A placement's binding adds
  its faults (`delay`, `break`, ...) to the search (`TwoProcessesSearched`).
- `check` refuses a package, a domain or a system without a `///` summary (ES101), as it refuses a
  system without a domain.
- `diff <a file> <b file>` loads both files into the one world `-w` names: the older file runs in
  the newer world.
- In JSX, a template string works in an attribute only; in text use `{a + " " + b}`.
- `entaxis-realize serve --system S` routes only operations with an `#[http({...})]` binding (else
  404 `no-route`); a system that `#[extends]` another may declare its operations again with a
  binding, and runs the inherited scenarios.
- `spec_source` runs in a scenario, not in `examples`, and not under `run` (the interpreted host):
  so the walkthrough reads the script `Script` wrote.
- An `if` inside an operation ends each branch with `return update {..}`.
- A package under no zone is a domain package; a domain package may not use a vendor package
  (ES205). A file under no zone may declare `layer world;`.
- Under `test`, a primitive call without a `#[host]` answer answers unknown: read it with
  `default(...)`. `--closure` leaves the book's data-inputs out: run `test` whole.
- `#[host({"<part>.<op>": [..]})]` answers only a call a delivery reaches; a step that calls a
  part's operation itself takes its recorded answers as `answers {..}` on the step, which `fmt`
  prints among the step's arguments (`step files.read-head(content: "..", found: true);`). `run
  --execute` performs the call either way.
- Under `test`, a `boundary-http::http` call without an answer is refused `shape` (its answer is
  an `http::Response`, and `Any` in its place is ES408): the tools step a request `when` the
  service has an address.
- `exec` starts only a program whose `argv[0]` is a name in `confine.programs` (a path is refused
  `not-declared`); a `PATH` in the call's `env` picked the binary in 0.3.0; 0.6.3 refuses it
  (`not-env`), the program is found on the search path the run inherited.
  `confine { homes: [{env: "X"}] }` adds the directory an environment variable names as a root.
- `spawn` with `ready` returns at the first line of output that holds it (no polling); `kill`
  ends it. A `when` reading an unknown value skips the step.
- In 0.3.0 a placement's own realization cannot carry a page: `service --unit` answers JSON only,
  and a browser unit whose link crosses units is refused (gap `synthesis-browser-crossing`). A
  `carry` across units is ES414. So the two containers run two served systems.
- A package in a directory outside `examples` is domain layer and may not use `library` (ES205).

## Content

- Name Lean: the owner asked for the comparison. Naming Lean, Docker, Helix, VS Code and Claude is fine (the owner, 2026-12-07), an exception to the org rule of no product names in what Entaxis publishes. Facts about entaxis come from the release, its
  notes (`../entaxis/notes/<version>.md`) and runs of the release binary; quoted output is copied
  from a run. Entaxis has no proof method; say "checks", never "proves".
- No personal names, no links to other hosts, no request to another host.

## Git

- Repository `entaxis/tutorial` (public), branch `main`. `.github/workflows/site.yml` runs
  `task check` and `task build` on every push and pull request (the release fetched beside the
  checkout as `../entaxis/dist`, checked by its sha256; `task` fetched the same way), holds
  `site/` to the build, and publishes `site/` to GitHub Pages from `main`.
- Every commit and push is the bot's (the owner, 2026-12-07: "commits and push must all be
  bot-token from ../workspace"): `POLICY=~/.config/entaxis/gates-policy.json sh
  ../workspace/bot/commit.sh . tutorial <message file>`; `gh` only with `GH_TOKEN` from the
  bot's token file and a `GH_CONFIG_DIR` without an account.
- Commits only on the owner's word, each with a body. No push without `task check` green on
  the tree pushed. The org's file rules hold: no script file (.sh, .py, ...), no home path, no
  personal name, no credential.
