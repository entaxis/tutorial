# Entaxis tutorial

A tutorial about entaxis: what it is, how it differs from Lean, how its systems are tested and
model-checked, what you can do with it, and what changed in each release of the tutorial. The
site in `site/` is self-contained: open `site/index.html` in a browser. It loads nothing from
another host and follows the light or dark setting of the system. The chapter "Run it in your
browser" runs the example library on the language's interpreter compiled to WebAssembly, in the
page. The chapter "The state space" draws the state graphs the model checker wrote, and "What
changed in each release of this tutorial" lists, for each release (a tag `vX.Y.Z`), the pages it
added, changed and removed and the semantic difference of every package of the tutorial.

Read it at https://entaxis.github.io/tutorial/. The workflow `.github/workflows/site.yml` checks
and builds the site on every push and pull request, and publishes it from `main`. To build it
yourself, unpack release 0.3.0 beside this checkout, as `../entaxis/dist/entaxis-0.3.0-x86_64-unknown-linux-gnu/` (the paths the Taskfile and
`entaxis.world.yaml` name), and run `task check` and `task build`.

How good the tutorial is for a newcomer is measured, not guessed: `task walkthrough` has a model
read it page by page as a given reader (`READER`) along a given path (`FLOW`), and
`records/eval/walkthrough.md` holds the measures of every walk against their targets.

The site is produced by a system written in entaxis, `tutorial/Production` in `spec/tutorial.spec`
(its stages, rules and scenarios; the functions of each stage are in `spec/tutorial/`). The text is
markdown in `content/`; the structure (pages, order, parts) is `spec/tutorial-outline.spec`; the
look is `spec/design.spec`, the style sheet's rules in `spec/*.css` and the components in
`spec/pages.spec` and `spec/entaxis-ui-web.spec`. Every library example on the pages is cut from `spec/examples/library.spec`, which the
language checks and tests.

The records the pages show (state graphs, the tutorial's releases, container sessions) are written by
systems in entaxis too, in `spec/tools.spec`, which start `entaxis-systems` and `docker` through
the vendor packages in `spec/vendors/`. There are no scripts: each task runs one of these systems
with `entaxis-systems run ... --execute`.

## Page layouts

Start in [the page definition](spec/tutorial/page.spec). `tutorial_page` composes the common
frame. `overview_view` lays out the introduction and chapter lists. `reading_view` places the
chapter navigation, article, pager and outline. `tutorial_layouts` sets the tracks and breakpoints.

- `task pages` writes `build/pages.json` from the checked production. Each entry contains the
  source page and a resolved tree of [Entaxis UI nodes](spec/entaxis-ui/page.spec).
  A renderer walks the children in reading order. An upper width of zero is the default.
  A track of zero takes a share of the remaining width. A track of −1 hides that child.
- `task build` writes `site/` from that same edition. [DrawNode](spec/pages.spec) chooses
  accessible elements. [The stylesheet translator](spec/tutorial/page-style.spec) emits the
  layout rules. The web host supplies document metadata, search, the menu and rich content.
  [Chapter links](spec/entaxis-ui.spec) keep their [web binding](spec/entaxis-ui-web.spec).
- `task original-cards` writes the same book with the original chapter links to `build/original/`.
  Compare `build/original/index.html#chapters` with `site/index.html#chapters`. The two editions
  keep the same chapter records, addresses and scripts. The new link takes its name from the title
  and extends over the card. The number, introduction and reading time remain separate text.
- `task card-fixtures` builds small books with markup in the title, a long Arabic label and an
  unbroken word for checking the cards in both color schemes.
- `task check` checks the world, runs every scenario and holds `site/` to a fresh build.
- `task graphs` writes the state graphs into `records/graphs/` again.
- `task image` builds the container image of the shelf's web service; `task session` runs it and
  records the session the chapter "Deploy the shelf as a web service" shows. `task library-image`
  and `task library-session` do the same for the two containers of the chapter "A page and two
  containers". They need Docker; `LABEL=key=value` labels the containers.
- A release of the tutorial is a tag `vX.Y.Z`. `task release VERSION=vX.Y.Z PREV=<tag before>`
  records the working tree as that release into `records/releases/`; give the record a
  `data-input` and an entry in `tutorial_releases`, both in `spec/tutorial-outline/sources.spec`,
  then make the release commit and tag it. `REV=<tag>` records an existing release from its tag
  (`PREV` empty for the first).

A new chapter:

1. Write `content/<name>.md`: a level-one heading first (the title), then a paragraph (the lead).
2. In `spec/tutorial-outline.spec`, add a `data-input <name>_md` for the file, in book order, and
   the chapter to its part in `tutorial_book()`.
3. `task fmt`, `task walk-script`, `task build`, then `task check`.

A new rule:

1. In the part of `spec/tutorial/` named after the stage that finds a break, write the check; it
   records `finding("<rule>", <where>, <what>)` among that stage's findings.
2. In `spec/tutorial.spec`, add a refusal to `publish`: a line `/// <stage>: <what it asks>`, then
   `require no_finding(state.findings, "<rule>") else <rule>;`.
3. In `spec/tutorial/fixtures.spec`, give `breaking_texts` or `breaking_fields` a book that breaks
   it, and add its case to the scenario `a-broken-rule-is-refused` in `spec/tutorial.spec`.
4. `task fmt`, `task walk-script`, `task build`, then `task check`.

It needs the entaxis release 0.3.0 unpacked at `../entaxis/dist/` (or `ENTAXIS=<path>`) and
`task`.
