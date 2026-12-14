# How this tutorial is made

The tutorial builds itself. Edit the chapter you’re reading in `content/how-this-site-is-made.md`. A system called `tutorial/Production` turns that file into the page, its entry in the contents and the text you can search.

## Content apart from structure

| To change | Start here |
|---|---|
| A chapter’s text | `content/` holds one Markdown file per page. |
| Chapter order | `spec/tutorial-outline.spec` lists the files in each part. |
| The page layout | `spec/tutorial/page.spec` defines the reading order, columns and links. |
| Web components | `spec/pages.spec` renders JSX. The page and chapter types live in `spec/ui/`. |
| Colours and type | `spec/design.spec` defines the theme and checks contrast. The CSS files beside it style the elements. |
| Checks before publishing | `spec/tutorial.spec` defines the stages and the reasons a build can fail. |
| Examples | `spec/examples/` contains the library, its web service and the searches. |
| The browser exercise | `spec/runner.spec` builds the controls. `runtime/` holds the browser unit and interpreter. |
| Graphs and releases | `records/` supplies the data for `spec/charts.spec` and `spec/releases.spec`. |
| Container examples | `deploy/` contains the Dockerfiles and Compose file. |

The first heading gives a chapter its title. The first paragraph supplies its summary. The outline groups the chapters into parts. Here is how the first two chapters enter the book.

```spec excerpt=tutorial-outline#first-part
```

Each file is a `data-input` of the package: a declaration that names a file, whose content the package reads as a value when the world loads. The start page's:

```spec excerpt=tutorial-outline#input
```

`index_md()` then gives the text of `content/index.md`. A `.md` or `.txt` file is read as text, a `.json` file as a document. A run of the production names the SHA-256 digest of every input it read, and each page shows the digest of its own file in its footer.

## Six stages

Open the `publish` scenario in `spec/tutorial.spec`. It gathers the book, parses the Markdown and composes each page. It then renders drafts, inspects them and publishes the files. Each operation checks that the previous step ran.

```spec excerpt=tutorial#production-run
```

## The rules

Try changing a link to point to a missing chapter. The inspection records a finding with the file and the broken link. `publish` refuses the book and leaves the previous site intact. The `///` line above each `require` explains which check produced the finding.

The table of rules is read from those refusals, so a rule is written in one place. `decl(name)` reads a declaration of the world as a value, here the production itself:

```spec excerpt=tutorial#rules
```

The `a-broken-rule-is-refused` scenario gives each rule a small book that breaks it. Here are the steps that run for each case. The last check requires the set of output files to be empty.

```spec excerpt=tutorial#rule-test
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

The web renderer walks the tree once at build time. Its JSX components escape the text of each heading and link. A native reader can consume the same tree. The start page repeats this projection for every chapter.

```spec excerpt=tutorial-pages#card
```

The style sheet names tokens, and the tokens are numbers. The rule `low-contrast` computes the contrast ratio of the Web Content Accessibility Guidelines (WCAG) for every pair the design lists, in both colour schemes, and refuses text under 4.5 to 1 and any other mark under 3 to 1:

```spec excerpt=tutorial-design#contrast
```

## Build it

From the tutorial repository, use the Entaxis version and directory layout in its README. Run these checks first.

```sh
entaxis-systems check
entaxis-systems test --system tutorial/Production
```

Export the web files into a fresh directory. Open `build/preview/index.html` in a browser. The browser only needs the interpreter when you run an exercise.

```sh
entaxis-realize simulate --system tutorial/Production \
  --scenario publish --field files --as tree --out build/preview
```

To inspect the layout, export `edition` from the same scenario. Look for `layouts` and the tree under `pages[0].root`. Change one of the widths in `tutorial_layouts()`, then build both outputs again.

```sh
entaxis-realize simulate --system tutorial/Production \
  --scenario publish --field edition --as json --out build/pages.json
```
