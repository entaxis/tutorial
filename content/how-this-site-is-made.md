# How this tutorial is made

This site is the output of a system written in entaxis. Its text is markdown, its structure an outline, its look a set of tokens and components, and its production a process with stages and rules. No page of it was written as HTML, and no page loads anything from another host. Its three scripts, the bar's (search and menu), the Copy buttons' and the runner's, are files the production writes beside the pages.

## Content apart from structure

Each kind of source has its own place:

| Source | What it holds | Written in |
|---|---|---|
| `content/` | the text of every page, one file each | markdown |
| `spec/tutorial-outline.spec`, `spec/tutorial-outline/` | which pages exist, in which order and part, and which file holds each | entaxis |
| `spec/markdown.spec` | the markdown reader and the code highlighter | entaxis |
| `spec/design.spec`, `spec/design.css`, `spec/media.css` | the colour tokens and the contrast rule; the style sheet's rules | entaxis; CSS |
| `spec/tutorial/page.spec` | the page layouts, reading order and links | entaxis |
| `spec/pages.spec`, `spec/tutorial/page-style.spec` | the web elements and the rules that size them | entaxis, with JSX |
| `spec/tutorial.spec`, `spec/tutorial/` | the stages, the rules and the scenarios that hold them | entaxis |
| `spec/runner.spec`, `spec/runner.js`, `spec/runner.css` | the scenario runner: its data, page script and style | entaxis; JavaScript; CSS |
| `spec/nav.js`, `spec/copy.js`, `spec/tutorial/search.spec` | the scripts of the bar on top (search, menu) and of the Copy buttons; the search index | JavaScript; entaxis |
| `spec/charts.spec`, `spec/charts.css` | the layout of a state graph and the records the graphs are kept as | entaxis; CSS |
| `spec/releases.spec`, `spec/releases.css` | the summary of a release of this tutorial | entaxis; CSS |
| `spec/eval.spec`, `spec/vendors/` | the walkthrough: a model reads the site as a newcomer and says what it learned | entaxis |
| `runtime/` | the browser unit of the library and the interpreter as WebAssembly | written by `task unit` and `task module` |
| `records/` | the state graphs of the library, what changed in each release of this tutorial, and the sessions with the containers | written by `task graphs`, `task release`, `task session` and `task library-session` |
| `deploy/` | the Dockerfiles of the shelf's image and the library's, and the compose file of the library's two containers | Dockerfile, compose |
| `spec/examples/` | the packages `library`, `library-web` and `library-search`, which every example on these pages is cut from | entaxis, `library-web` with JSX |

A markdown file holds prose only: its title is its first heading, its lead its first paragraph. The outline holds no prose: it names files, orders them, and groups them into parts. The two meet in one value, the book:

```spec excerpt=tutorial-outline#book
```

Each file is a `data-input` of the package: a declaration that names a file, whose content the package reads as a value when the world loads. The start page's:

```spec excerpt=tutorial-outline#input
```

`index_md()` then gives the text of `content/index.md`. A `.md` or `.txt` file is read as text, a `.json` file as a document. A run of the production names the SHA-256 digest of every input it read, and each page shows the digest of its own file in its footer.

## Six stages

The system `tutorial/Production` takes the book through six stages in order: gather, parse, compose, render, inspect, publish. A stage is refused before the one ahead of it has run. Each stage records what breaks a rule as a finding, and `publish` is refused, by the rule's name, while any finding is open.

```spec excerpt=tutorial#stages
```

## The rules

Every rule the site is held to is a refusal of `publish`, the last operation above. The `///` line over each `require` names the stage that finds a break of it, and what it asks.

The table of rules is read from those refusals, so a rule is written in one place. `decl(name)` reads a declaration of the world as a value, here the production itself:

```spec excerpt=tutorial#rules
```

One scenario holds every rule a book can break. Each case gives the production a small book that breaks one rule (`breaking_book`), expects what `inspect` finds, and expects `publish` refused by the rule's name:

```spec excerpt=tutorial#rule-cases
```

`#[cases([...])]` runs the scenario once for each case in its list, and `case.rule` and `case.found` read the fields of the case being run.

A book of markdown cannot break the rules `script` and `one-title`, since the components write the script tags and the one `h1`; the examples of `page_findings` hold them on pages written by hand. The production declares no property: scenarios hold it, not the model checker.

## Examples cut from checked packages

A `spec` block on these pages holds no code in the markdown. It names a package and a region, and the parser cuts the lines between the marks `// excerpt <name>` and `// end <name>` from that package's own text:

```spec excerpt=tutorial#excerpt
```

A `spec` block typed into the markdown is a finding of the rule `unchecked-spec`, and an excerpt of a region that does not exist one of `unknown-excerpt`. So every example on these pages loaded clean and passed `entaxis-systems test` before its page was written.

## Drawings from records

Two kinds of block draw data instead of text. A `graph` block names a state graph that `check-model --graph` wrote into `records/graphs/`, and the params it was built with; a `releases` block lists the records of `records/releases/`. Composing a page turns each into a block of its own; a graph block that names no graph of the records is a finding of `unknown-graph` when the text is parsed:

```spec excerpt=tutorial-charts#graph-block
```

The layout is a function of `tutorial-charts`: one varying field puts the states in a row, two in a grid, more in layers by depth. `task check` writes the graphs again and holds `records/graphs/` to them, so a drawing never shows a graph the library no longer has.

## Pages from components

The production builds a tree for each page. Start with a chapter. Its row holds the chapter list, the article with the previous and next links, and the headings of this page.

```spec excerpt=tutorial#reading-view
```

The row names the layout `reading` in `tutorial_layouts()`. At a width of 1280 the side columns take 264 and 216 units. The middle column gets the remaining space after the gaps. At 375 only the middle column remains. The chapter list moves into the menu and the article offers its own list of headings.

Run `task pages` to see the trees in `build/pages.json`. The web renderer walks the same trees to write the site. Its JSX components escape the text of each heading and link. The start page repeats one card for every chapter.

```spec excerpt=tutorial-pages#card
```

The style sheet names tokens, and the tokens are numbers. The rule `low-contrast` computes the contrast ratio of the Web Content Accessibility Guidelines (WCAG) for every pair the design lists, in both colour schemes, and refuses text under 4.5 to 1 and any other mark under 3 to 1:

```spec excerpt=tutorial-design#contrast
```

## Build it

```sh
task check
task build
```

`task check` runs `check`, `test` (every scenario, the scenario `publish` over the real book among them) and `fmt --check`, holds `runtime/` and `records/graphs/` to what the commands write now, then holds `site/` to a fresh realization. `task build` writes the site:

```sh
entaxis-realize -w spec -w content -w runtime -w records -w deploy -w <release>/systems/specs/pillars -w <release>/systems/specs/std simulate --system tutorial/Production --scenario publish --field files --as tree --out site
```

The scenario `publish` is the production: it gathers the book, runs every stage, and expects no finding. When a rule breaks, `publish` is refused by the rule's name, the scenario fails with every finding (its rule, its file and what was found) in its message, and nothing is written.
