/// The pages of the tutorial as components: the document, the bar on top, the start page, a chapter
/// with its contents and pager, the footer, and the blocks and runs a markdown text reads into,
/// then the runner, the state graph and the list of releases. A component holds no prose: every
/// word on a page comes from the content or from the labels of the outline. The renderer escapes
/// every value, so no page holds markup it was not built with. A page holds no script text and asks
/// no other host for anything; its scripts, the bar's (nav.js), the runner's and the Copy
/// buttons' (copy.js), are files of the site.
///
/// The page components live here. The chapter link is drawn in entaxis-ui-web.spec. The
/// data each special block is drawn from is made where its kind lives: runner.spec, charts.spec,
/// releases.spec.
package tutorial-pages;
use html, tutorial-markdown, tutorial-design, tutorial-outline, tutorial-runner, tutorial-charts,
    tutorial-releases, entaxis-ui, entaxis-ui-web;

// Which component draws which (`refs` does not follow JSX):
//
//   Doc > DrawNode > Children below. Structure lives in tutorial/page.spec.
//     Card > PortableChapter or OriginalCard
//     HostLeaf > TopBar, Runs, Code, PageToc or Blocks
//     TopBar > Mark, TopLink, Search, MenuIcon, Here and the compact menu
//   Icon: the icon file, mark.svg
//   Blocks > Block, by the block's kind:
//     Heading, Para, ListBlock, Quote, Table: Runs > Run > Chip
//     Code > Token
//     Runner: RunnerScenario, RunnerControl > RunnerField, RunnerPart > RunnerValue
//     StateGraph: GraphVerdict
//     Releases > Release: ReleasePage, ReleasePackage > ReleaseDecl > ReleaseNote, ReleaseChip

/// A page as the components draw it (made by the production's compose): its name, kind (`home` or
/// `chapter`), file and part; its head's title and description; its title; for the start page its
/// lead, the first code block (`showcase`) and the paragraph under it (`note`); for a chapter the
/// line above its title (`kicker`), how long it takes and how many words it has; its blocks, how
/// many of them are runners and code blocks, its headings to jump to, the chapters before and
/// after it, and the file it was written in with its digest.
struct Page {
    id: String,
    kind: String,
    path: String,
    part: String,
    head_title: String,
    description: String,
    title: String,
    lead: List<tutorial-markdown::Run>?,
    showcase: tutorial-markdown::Block?,
    note: List<tutorial-markdown::Run>?,
    kicker: String?,
    minutes: String?,
    words: String?,
    blocks: List<tutorial-markdown::Drawn>,
    runners: Int,
    codes: Int,
    toc: List<TocEntry>,
    prev: Link?,
    next: Link?,
    source: String,
    digest: String,
}

/// A heading of a page to jump to: its anchor, its text and its level.
struct TocEntry {
    id: String,
    text: String,
    level: Int,
}

/// Where a link goes and the words it shows.
struct Link {
    href: String,
    title: String,
}

/// What every page shows around its own text (made by the production's compose): the site and its
/// words, the parts with their chapters as cards, the first chapter, and the chapter the footer
/// names.
struct Nav {
    site: tutorial-outline::Site,
    labels: tutorial-outline::Labels,
    parts: List<NavPart>,
    first: Link,
    making: Link,
    original_cards: Bool?,
}

/// A part as the bar and the lists of chapters show it: its numeral, title, the page of its first
/// chapter and its chapters.
struct NavPart {
    number: String,
    title: String,
    href: String,
    chapters: List<ChapterCard>,
}

/// A chapter as a card and as an item of the list of chapters: its name, the index of its part, its
/// number in two digits, its title and page, its lead as the card shows it, and how long it takes.
struct ChapterCard {
    id: String,
    part: Int,
    number: String,
    title: String,
    href: String,
    lead: String,
    minutes: String,
}

// excerpt doc
/// A whole page: its head (title, description, icon, the one style sheet), then the bar, the page's
/// body and the footer.
component Doc(page: Page, nav: Nav, root: entaxis-ui::PageNode) {
    <doctype/>
    {"\n"}
    <html lang={nav.site.lang}>
        <head>
            <meta charset="utf-8"/>
            <meta name="viewport" content="width=device-width, initial-scale=1"/>
            <meta name="color-scheme" content="light dark"/>
            <meta name="description" content={page.description}/>
            <title>{page.head_title}</title>
            <link rel="icon" href="mark.svg" type="image/svg+xml"/>
            <link rel="stylesheet" href="style.css"/>
            <script src="nav.js" defer="true"></script>
            <If test={page.runners > 0}><script src="runner/runner.js" defer="true"></script></If>
            <If test={page.codes > 0}><script src="copy.js" defer="true"></script></If>
        </head>
        <body data-eui-id={root.id}>
            <DrawNode n={root} page={page} nav={nav}/>
        </body>
    </html>
}
// end doc

/// Choose only known host elements. The projected document owns the order and nesting.
fn node_tag(n: entaxis-ui::PageNode) -> String {
    let role = default(n.role, "group");
    if n.kind == "Text" {
        let tags = {
            heading: "h1",
            subheading: "h2",
            code: "code",
            paragraph: "paragraph",
        };
        default(tags[role], "span")
    } else if contains(["Column", "Row", "Grid"], n.kind) {
        let regions = {
            main: "main",
            navigation: "nav",
            complementary: "aside",
            header: "header",
            section: "section",
            article: "article",
            footer: "footer",
            list: "ol",
            item: "li",
            paragraph: "p",
            document: "document",
        };
        default(regions[role], "div")
    } else {
        n.kind
    }
}

/// Empty tokens carry no class. Never take element or attribute names from content.
fn theme_style(n: entaxis-ui::PageNode) -> String? {
    if default(n.style, "") == "" { null } else { n.style }
}

/// All element bindings below use the host's escaped JSX positions.
component Children(n: entaxis-ui::PageNode, page: Page, nav: Nav) {
    <Each of={default(n.children, [])} as="child"><DrawNode n={child} page={page} nav={nav}/></Each>
}

/// A role selects the accessible element. Layout names bind the generated rules.
component DrawNode(n: entaxis-ui::PageNode, page: Page, nav: Nav) {
    let tag = node_tag(n);
    let skin = theme_style(n);
    let binding = default(n.layout, null);
    let name = default(n.label, null);
    let bound = if let.binding == null { null } else { n.id };
    let here = if default(n.current, false) { "page" } else { null };
    <If test={let.tag == "document"}><Children n={n} page={page} nav={nav}/></If>
    <If test={let.tag == "Slot"}><HostLeaf n={n} page={page} nav={nav}/></If>
    <If test={let.tag == "Card"}>
        <If test={default(nav.original_cards, false)}>
            <OriginalCard c={original_chapter(nav, n.card)}/>
            <Else><PortableChapter tree={n.card}/></Else>
        </If>
    </If>
    <If test={let.tag == "Link"}>
        <a class={let.skin} href={n.href} data-eui-id={let.bound} data-eui-layout={let.binding} aria-current={let.here}><If test={default(n.text, "") != ""}>{n.text}</If><Children n={n} page={page} nav={nav}/></a>
    </If>
    <If test={let.tag == "h1"}><h1 data-eui-id={let.bound} data-eui-layout={let.binding}>{n.text}</h1></If>
    <If test={let.tag == "h2"}><h2 class={let.skin} data-eui-id={let.bound} data-eui-layout={let.binding}>{n.text}</h2></If>
    <If test={let.tag == "paragraph"}><p class={let.skin} data-eui-id={let.bound} data-eui-layout={let.binding}>{n.text}</p></If>
    <If test={let.tag == "code"}><code data-eui-id={let.bound} data-eui-layout={let.binding}>{n.text}</code></If>
    <If test={let.tag == "span"}><span class={let.skin} data-eui-id={let.bound} data-eui-layout={let.binding}>{n.text}</span></If>
    <If test={let.tag == "main"}>
        <main id={n.id} class={let.skin} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></main>
    </If>
    <If test={let.tag == "div"}>
        <div class={let.skin} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></div>
    </If>
    <If test={let.tag == "aside"}>
        <aside class={let.skin} aria-label={let.name} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></aside>
    </If>
    <If test={let.tag == "section"}>
        <section id={n.id} class={let.skin} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></section>
    </If>
    <If test={let.tag == "article"}>
        <article class={let.skin} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></article>
    </If>
    <If test={let.tag == "header"}>
        <header class={let.skin} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></header>
    </If>
    <If test={let.tag == "footer"}>
        <footer class={let.skin} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></footer>
    </If>
    <If test={let.tag == "ol"}>
        <ol class={let.skin} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></ol>
    </If>
    <If test={let.tag == "li"}>
        <li class={let.skin} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></li>
    </If>
    <If test={let.tag == "nav"}>
        <nav class={let.skin} aria-label={let.name} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></nav>
    </If>
    <If test={let.tag == "p"}>
        <p class={let.skin} data-eui-id={n.id} data-eui-layout={let.binding}><Children n={n} page={page} nav={nav}/></p>
    </If>
}

/// The browser owns search, its menu, disclosure and formatted document content.
/// Leaves have no authority over the placement or order of their neighbours.
component HostLeaf(n: entaxis-ui::PageNode, page: Page, nav: Nav) {
    <If test={n.slot == "toolbar"}><TopBar page={page} nav={nav}/></If>
    <If test={n.slot == "lead"}><Runs rs={page.lead}/></If>
    <If test={n.slot == "showcase"}><Code b={page.showcase} labels={nav.labels}/></If>
    <If test={n.slot == "note"}><Runs rs={page.note}/></If>
    <If test={n.slot == "outline"}><PageToc page={page} nav={nav} node={n}/></If>
    <If test={n.slot == "blocks"}><Blocks bs={page.blocks} labels={nav.labels}/></If>
}

/// The mark as the icon file of the site, on a tile of the brand's ink so it reads on light and dark
/// tabs alike: the brackets and the dot in the dark scheme's ink and accent.
component Icon(theme: tutorial-design::Theme) {
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
        <rect width="64" height="64" rx="14" fill={css_hex(theme.light.ink)}/>
        <path d="M23 12 H14 V52 H23" fill="none" stroke={css_hex(theme.dark.ink)} stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M41 12 H50 V52 H41" fill="none" stroke={css_hex(theme.dark.ink)} stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="32" cy="32" r="7.5" fill={css_hex(theme.dark.accent)}/>
    </svg>
}

/// The bar on top: the mark and the name, then the parts and the search. On a narrow screen the
/// parts give way to the button of the menu, which holds the parts and the chapters; nav.js opens
/// it and answers the search. On a chapter, a line under it names the chapter where the list of
/// chapters is in the menu (UXF-030).
component TopBar(page: Page, nav: Nav) {
    <header class="top">
        <div class="top-in">
            <a class="brand" href="index.html">
                <Mark size="28"/>
                <span class="brand-word">{nav.site.wordmark}</span>
                <span class="brand-sub">{nav.site.label}</span>
            </a>
            <nav class="top-nav" aria-label={nav.labels.parts}>
                <Each of={nav.parts} as="p"><TopLink p={p} page={page}/></Each>
            </nav>
            <Search nav={nav}/>
            <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-menu"><MenuIcon/><span>{nav.labels.menu}</span></button>
        </div>
        <If test={page.kind != "home"}><Here page={page} nav={nav}/></If>
        <div id="site-menu" class="menu" hidden="true">
            <nav class="menu-parts" aria-label={nav.labels.parts}>
                <Each of={nav.parts} as="p"><TopLink p={p} page={page}/></Each>
            </nav>
            <Contents nav={nav} page={page}/>
        </div>
    </header>
}

/// The search of the bar on top: a labelled field, the sections it finds as links under it, and a
/// line that tells a screen reader how many. nav.js answers it from search-index.js; the words it
/// shows are the labels of `find`.
component Search(nav: Nav) {
    <div class="search" role="search" data-labels={to_json(nav.labels.find)}>
        <label class="search-label" for="site-search">{nav.labels.search}</label>
        <svg class="search-icon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
            <circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/>
            <path d="M15.5 15.5 L20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <input id="site-search" class="search-field" type="search" placeholder={nav.labels.find.hint} aria-controls="site-search-results"/>
        <div id="site-search-results" class="search-results" hidden="true"></div>
        <p class="search-status" role="status"></p>
    </div>
}

/// The button keeps its accessible name while its mark shows the available action.
component MenuIcon() {
    <svg class="menu-icon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
        <path class="menu-bars" d="M4 7 H20 M4 12 H20 M4 17 H20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        <path class="menu-close" d="M5 5 L19 19 M19 5 L5 19" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
    </svg>
}

/// The mark: two brackets, the specification, around a dot, a running system (the brand of the
/// catalog). Coloured by the page's tokens.
component Mark(size: Int) {
    <svg class="mark" viewBox="0 0 64 64" width={size} height={size} aria-hidden="true">
        <path d="M23 12 H14 V52 H23" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M41 12 H50 V52 H41" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        <circle class="mark-dot" cx="32" cy="32" r="7.5"/>
    </svg>
}

/// The chapter the reader is in, on a line under the bar on top (UXF-030): the word for it, its
/// number and its title. The style sheet shows it below 64rem, where the list of chapters is in
/// the menu, and cuts a long title short.
component Here(page: Page, nav: Nav) {
    let c = default(find(flatten(pluck(nav.parts, "chapters")), |x| x.id == page.id), {number: ""});
    <p class="top-here"><span class="top-here-label">{nav.labels.here}</span>{" "}<span class="top-here-no">{let.c.number}</span>{" "}<span class="top-here-title">{page.title}</span></p>
}

/// A link of the bar on top: a part, marked when the page is in it.
component TopLink(p: NavPart, page: Page) {
    let here = if page.part == p.number { "true" } else { null };
    <a href={p.href} aria-current={let.here}>{p.title}</a>
}

/// Look up the input record for the original component.
fn original_chapter(nav: Nav, card: entaxis-ui::ChapterView) -> ChapterCard {
    find(flatten(pluck(nav.parts, "chapters")), |c| c.id == card.destination.id)
}

/// The build-time rollback uses the original card inside the same list item.
component OriginalCard(c: ChapterCard) {
    <a class="card" href={c.href}>
        <span class="card-no">{c.number}</span>
        <span class="card-title">{c.title}</span>
        <span class="card-lead">{c.lead}</span>
        <span class="card-meta">{c.minutes}</span>
    </a>
}

// excerpt card
/// Project one chapter into a link and four ordered pieces of text.
fn chapter_view(c: ChapterCard) -> entaxis-ui::ChapterView {
    eui_chapter(c.id, c.number, c.title, c.lead, c.minutes, c.href)
}

// end card

/// The headings of a chapter in a disclosure under its head, closed until opened (UXF-029). The
/// style sheet shows it below 76rem, where the column of headings beside the text goes; a
/// keyboard opens it, no script needed.
component PageToc(page: Page, nav: Nav, node: entaxis-ui::PageNode) {
    <If test={len(page.toc) > 0}>
        <details class="page-toc" data-eui-id={node.id} data-eui-layout={node.layout}>
            <summary>{nav.labels.on_this_page}</summary>
            <nav aria-label={nav.labels.on_this_page}>
                <ol><Each of={page.toc} as="t"><li class={`toc-l${t.level}`}><a href={`#${t.id}`}>{t.text}</a></li></Each></ol>
            </nav>
        </details>
    </If>
}

/// The list of chapters, part by part; under the chapter the reader is in, its sections (UXF-047).
component Contents(nav: Nav, page: Page) {
    <nav class="contents" aria-label={nav.labels.contents}>
        <Each of={nav.parts} as="p"><ContentsPart p={p} current={page.id} toc={default(page.toc, [])}/></Each>
    </nav>
}

/// A part in the list of chapters.
component ContentsPart(p: NavPart, current: String, toc: List<TocEntry>) {
    <div class="part">
        <p class="part-title"><span class="part-no">{p.number}</span><span>{p.title}</span></p>
        <ol><Each of={p.chapters} as="c"><ContentsItem c={c} current={current} toc={toc}/></Each></ol>
    </div>
}

/// A chapter in the list of chapters, marked when it is the page; the page's sections of level two
/// under it, so they are one click away from anywhere in the chapter (UXF-047). nav.js marks the
/// one in view (UXF-026).
component ContentsItem(c: ChapterCard, current: String, toc: List<TocEntry>) {
    let here = if c.id == current { "page" } else { null };
    let sections = if c.id == current { filter(toc, |t| t.level <= 2) } else { [] };
    <li><a href={c.href} aria-current={let.here}><span class="no">{c.number}</span><span>{c.title}</span></a><If test={len(let.sections) > 0}><ol class="contents-sections"><Each of={let.sections} as="t"><li><a href={`#${t.id}`}>{t.text}</a></li></Each></ol></If></li>
}

/// Blocks one after another.
component Blocks(bs: List<tutorial-markdown::Drawn>, labels: tutorial-outline::Labels) {
    <Each of={bs} as="b"><Block b={b} labels={labels}/></Each>
}

/// A block by its kind.
component Block(b: tutorial-markdown::Drawn, labels: tutorial-outline::Labels) {
    <If test={b.kind == "heading"}><Heading b={b}/></If>
    <If test={b.kind == "para"}><Para rs={b.runs}/></If>
    <If test={b.kind == "code"}><Code b={b} labels={labels}/></If>
    <If test={b.kind == "list"}><ListBlock b={b}/></If>
    <If test={b.kind == "quote"}><Quote b={b} labels={labels}/></If>
    <If test={b.kind == "table"}><Table b={b}/></If>
    <If test={b.kind == "break"}><hr/></If>
    <If test={b.kind == "runner"}><Runner b={b}/></If>
    <If test={b.kind == "graph"}><StateGraph b={b}/></If>
    <If test={b.kind == "releases"}><Releases b={b}/></If>
}

/// A heading of a chapter, its anchor beside it.
component Heading(b: tutorial-markdown::Block) {
    <If test={b.level <= 2}><h2 id={b.id}><a class="anchor" href={`#${b.id}`} aria-label="Link to this section">#</a><Runs rs={b.runs}/></h2></If>
    <If test={b.level == 3}><h3 id={b.id}><a class="anchor" href={`#${b.id}`} aria-label="Link to this section">#</a><Runs rs={b.runs}/></h3></If>
    <If test={b.level >= 4}><h4 id={b.id}><Runs rs={b.runs}/></h4></If>
}

/// A paragraph.
component Para(rs: List<tutorial-markdown::Run>) {
    <p><Runs rs={rs}/></p>
}

/// A code block: a bar with its language, the word that says it copied and its Copy button, named
/// for what it copies (copy.js, UXF-007), then its text, highlighted for the language.
component Code(b: tutorial-markdown::Block, labels: tutorial-outline::Labels) {
    let runs = highlight(b.lang, b.text);
    let what = if has(labels.copy.what, b.lang) { labels.copy.what[b.lang] } else { labels.copy.what.code };
    <figure class="code" data-lang={b.lang}>
        <figcaption class="code-bar"><span>{b.lang}</span></figcaption>
        <span class="code-copied" aria-live="polite"></span>
        <button class="code-copy" type="button" aria-label={labels.copy.button + " " + let.what} data-done={labels.copy.done} data-failed={labels.copy.failed}>{labels.copy.button}</button>
        <pre tabindex="0"><code><Each of={let.runs} as="r"><Token r={r}/></Each></code></pre>
    </figure>
}

/// One token of a code block, classed by its kind.
component Token(r: tutorial-markdown::Run) {
    <span class={`t-${r.kind}`}>{r.text}</span>
}

/// A list, numbered or not.
component ListBlock(b: tutorial-markdown::Block) {
    <If test={b.ordered}>
        <ol><Each of={b.items} as="i"><li><Runs rs={i}/></li></Each></ol>
        <Else><ul><Each of={b.items} as="i"><li><Runs rs={i}/></li></Each></ul></Else>
    </If>
}

/// A quote; an alert carries its label (note, tip, important, warning, caution).
component Quote(b: tutorial-markdown::Block, labels: tutorial-outline::Labels) {
    let tone = if b.tone == "" { "quote" } else { b.tone };
    <aside class={`callout callout-${let.tone}`}>
        <If test={b.tone != ""}><p class="callout-label">{labels[b.tone]}</p></If>
        <Each of={b.paras} as="p"><p><Runs rs={p}/></p></Each>
    </aside>
}

/// A table with its header row; each cell carries the name of its column, which the style sheet
/// shows above the cell on a phone, where a row stands as its cells (UXF-018).
component Table(b: tutorial-markdown::Block) {
    let rows = map(b.rows, |row| map(range(len(row)), |i| {runs: row[i], label: if i < len(b.head) { plain_text(b.head[i]) } else { "" }}));
    <div class="table-wrap" tabindex="0">
        <table>
            <thead><tr><Each of={b.head} as="c"><th scope="col"><Runs rs={c}/></th></Each></tr></thead>
            <tbody><Each of={let.rows} as="row"><tr><Each of={row} as="c"><td data-label={c.label}><Runs rs={c.runs}/></td></Each></tr></Each></tbody>
        </table>
    </div>
}

/// Runs one after another.
component Runs(rs: List<tutorial-markdown::Run>) {
    <Each of={rs} as="r"><Run r={r}/></Each>
}

/// One run of inline text, by its kind.
component Run(r: tutorial-markdown::Run) {
    <If test={r.kind == "text"}>{r.text}</If>
    <If test={r.kind == "code"}><Chip text={r.text}/></If>
    <If test={r.kind == "strong"}><strong>{r.text}</strong></If>
    <If test={r.kind == "em"}><em>{r.text}</em></If>
    <If test={r.kind == "link"}><a href={r.href}>{r.text}</a></If>
    <If test={r.kind == "img"}><img src={r.href} alt={r.text}/></If>
}

/// A code span as a chip that breaks at its spaces only, never inside a word (at a hyphen or a
/// slash): a span of one word is that word; a span of several draws each word as a span and the
/// spaces between them as text (code_words). The style sheet keeps a word whole unless it alone is
/// wider than its line (layout guard chip-words).
component Chip(text: String) {
    let words = code_words(text);
    <If test={len(let.words) == 1}><code class="chip">{text}</code><Else><code class="chip-words"><Each of={let.words} as="w">{w.gap}<span>{w.word}</span></Each></code></Else></If>
}

// excerpt runner
/// A scenario runner: a browser unit of the world run in the page by the interpreter built as
/// WebAssembly. Without a script it shows what the command line computed; runner.js runs the
/// scenarios again in the page and confirms each row, and lets the reader take steps. Its data:
/// runner_block (runner.spec).
component Runner(b: tutorial-runner::RunnerBlock) {
    <section class="runner" data-system={b.system} data-labels={b.labels_json}>
        <header class="runner-head">
            <p class="runner-badges"><span class="runner-live-badge">{b.labels.live}</span><span>{b.labels.note}</span></p>
            <p class="runner-title"><code>{b.system}</code></p>
        </header>
        <div class="runner-grid">
            <div class="runner-pane">
                <p class="runner-pane-title">{b.labels.scenarios}</p>
                <ol class="runner-scenarios"><Each of={b.scenarios} as="s"><RunnerScenario s={s}/></Each></ol>
                <p class="runner-actions"><button class="btn btn-primary runner-run" type="button">{b.labels.run}</button></p>
                <p class="runner-status" aria-live="polite">{b.labels.idle}</p>
            </div>
            <div class="runner-pane">
                <p class="runner-pane-title">{b.labels.try}</p>
                <div class="runner-controls">
                    <Each of={b.controls} as="c"><RunnerControl c={c}/></Each>
                    <button class="btn runner-reset" type="button">{b.labels.reset}</button>
                </div>
                <div class="runner-state"><Each of={b.parts} as="p"><RunnerPart p={p}/></Each></div>
                <ol class="runner-log" aria-live="polite"></ol>
            </div>
        </div>
    </section>
}
// end runner

/// A scenario of a runner: its name, what the command line gave, and room for the live result
/// and the steps.
component RunnerScenario(s: tutorial-runner::ScenarioRow) {
    <li class="runner-row" data-scenario={s.name} data-state="expected">
        <details>
            <summary class="runner-name">
                <span>{s.name}</span>
                <span class="runner-expected">{s.expected}</span>
                <span class="runner-live"></span>
            </summary>
            <ol class="runner-steps"></ol>
        </details>
    </li>
}

/// A control of a runner: the step it takes and the fields of its input.
component RunnerControl(c: tutorial-runner::Control) {
    <div class="runner-control" data-control={c.name}>
        <button class="btn runner-do" type="button" title={c.summary}>{c.name}</button>
        <Each of={c.fields} as="f"><RunnerField f={f}/></Each>
    </div>
}

/// A field a reader fills in before a control's step.
component RunnerField(f: tutorial-runner::ControlField) {
    <label class="runner-field"><span>{f.name}</span><input type="text" value={f.value} data-field={f.name} data-kind={f.kind}/></label>
}

/// A part of the placed system with its state, or the measures.
component RunnerPart(p: tutorial-runner::StatePart) {
    <div class="runner-part" data-part={p.name}>
        <p class="runner-part-name">{p.title}</p>
        <dl><Each of={p.fields} as="f"><RunnerValue f={f}/></Each></dl>
    </div>
}

/// A value of the state a runner shows.
component RunnerValue(f: tutorial-runner::StateValue) {
    <div class="runner-kv" data-field={f.name}><dt>{f.name}</dt><dd>{f.value}</dd></div>
}

// excerpt state-graph
/// A state graph drawn: the states as circles at their cells, the moves between them as arcs in the
/// colour of their action, the steps of a counterexample marked and lit one after another while the
/// reader plays them; under it the key and the verdict of each property. The canvas takes the
/// keyboard's focus for widths below the compact drawing. A single SVG keeps its text and
/// node sizes while each column and connecting path changes position. Its data comes from
/// graph_block (charts.spec).
component StateGraph(b: tutorial-charts::Drawing) {
    <figure class="sg" data-graph={b.name}>
        <figcaption class="sg-head" id={`graph-caption-${b.name}`}>
            <span class="sg-title">{b.labels.figure}</span>
            <code>{b.system}</code>
            <If test={b.params != ""}><span class="sg-params">{b.labels.params} <code>{b.params}</code></span></If>
            <span class="sg-counts">{b.counts}</span>
        </figcaption>
        <div class="sg-canvas" tabindex="0" role="region" aria-labelledby={`graph-caption-${b.name}`} style={b.style}>
            <svg class="sg-svg" viewBox={b.view} width={b.width} height={b.height} preserveAspectRatio="xMinYMin slice" role="img" aria-label={`${b.system}: ${b.counts}`}>
                <defs>
                    <Each of={b.markers} as="m"><marker id={m.id} class={m.cls} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1 L9 5 L0 9 z"/></marker></Each>
                    <Each of={b.markers} as="m"><marker id={`${m.id}-small`} class={m.cls} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 1 L9 5 L0 9 z"/></marker></Each>
                </defs>
                <g class="sg-ticks">
                    <Each of={b.ticks} as="t">
                        <text x={t.x} y={t.y} style={t.style} text-anchor="middle">{t.text}</text>
                    </Each>
                </g>
                <g class="sg-edges"><Each of={b.edges} as="e"><path class={e.cls} d={e.d} marker-end={e.marker} style={e.style}/></Each></g>
                <g class="sg-nodes">
                    <Each of={b.nodes} as="n">
                        <circle class={n.cls} cx={n.x} cy={n.y} r="21" style={n.style}/>
                        <text class="sg-label" x={n.x} y={n.ty} style={n.style} text-anchor="middle">{n.label}</text>
                    </Each>
                </g>
            </svg>
        </div>
        <div class="sg-foot">
            <If test={b.walked}><label class="sg-play"><input type="checkbox"/><span>{b.labels.play}</span></label></If>
            <p class="sg-axes">{b.axes}</p>
            <ul class="sg-key">
                <Each of={b.legend} as="k"><li class={k.cls}>{k.name}</li></Each>
                <li class="sg-key-node sg-key-init">{b.labels.start}</li>
                <If test={b.broken}><li class="sg-key-node sg-key-bad">{b.labels.broken}</li></If>
                <If test={b.walked}><li class="sg-key-path">{b.labels.path}</li></If>
            </ul>
            <ul class="sg-verdicts"><Each of={b.verdicts} as="v"><GraphVerdict v={v}/></Each></ul>
        </div>
    </figure>
}
// end state-graph

/// A property of a state graph and its verdict, with the steps of its counterexample.
component GraphVerdict(v: tutorial-charts::VerdictLine) {
    <li class={v.cls}>
        <code class="sg-property">{v.property}</code>
        <code class="sg-formula">{v.formula}</code>
        <span class="sg-says"><strong class={v.vcls}>{v.verdict}</strong> {v.note}</span>
        <If test={v.steps != ""}><span class="sg-steps">{v.steps}</span></If>
    </li>
}

/// Every release of the tutorial, newest first. Its data: releases_block (releases.spec).
component Releases(b: tutorial-releases::ReleaseList) {
    <div class="rel-list"><Each of={b.releases} as="r"><Release r={r} labels={b.labels}/></Each></div>
}

// excerpt release
/// A release of the tutorial: its version, bump, day and the release before; the pages added,
/// changed and removed with their titles; every changed package with its declarations; the packages
/// added and removed; the entaxis that computed it.
component Release(r: tutorial-releases::ReleaseSummary, labels: tutorial-releases::ReleaseLabels) {
    <section class="rel" id={r.anchor}>
        <header class="rel-head">
            <h3 class="rel-version">{r.version}</h3>
            <span class={`rel-bump rel-bump-${r.bump}`}>{r.bump}</span>
            <p class="rel-meta">
                <If test={r.date != ""}><span>{labels.released + " " + r.date}</span></If>
                <If test={!r.first}><span>{labels.after + " " + r.previous}</span></If>
            </p>
        </header>
        <If test={r.first}><p class="rel-first">{labels.first}</p></If>
        <If test={len(r.pages_added) > 0}>
            <h4>{labels.new_pages}</h4>
            <ul class="rel-pages"><Each of={r.pages_added} as="p"><ReleasePage p={p}/></Each></ul>
        </If>
        <If test={len(r.pages_changed) > 0}>
            <h4>{labels.changed_pages}</h4>
            <ul class="rel-pages"><Each of={r.pages_changed} as="p"><ReleasePage p={p}/></Each></ul>
        </If>
        <If test={len(r.pages_removed) > 0}>
            <h4>{labels.removed_pages}</h4>
            <ul class="rel-pages"><Each of={r.pages_removed} as="p"><ReleasePage p={p}/></Each></ul>
        </If>
        <If test={len(r.changed_packages) > 0}>
            <h4>{labels.changed_packages}</h4>
            <ul class="rel-packages"><Each of={r.changed_packages} as="p"><ReleasePackage p={p} labels={labels}/></Each></ul>
        </If>
        <If test={len(r.added_packages) > 0}>
            <h4>{labels.new_packages}</h4>
            <ul class="rel-chips"><Each of={r.added_packages} as="p"><ReleaseChip p={p}/></Each></ul>
        </If>
        <If test={len(r.removed_packages) > 0}>
            <h4>{labels.removed_packages}</h4>
            <ul class="rel-chips"><Each of={r.removed_packages} as="p"><ReleaseChip p={p}/></Each></ul>
        </If>
        <p class="rel-tool"><span>{labels.computed}</span><code>{r.tool}</code></p>
    </section>
}
// end release

/// A page of a release: its title and its file.
component ReleasePage(p: tutorial-releases::PageLine) {
    <li><span class="rel-page-title">{p.title}</span><code class="rel-file">{p.file}</code></li>
}

/// A changed package, folded: its name, file, bump and counts; open, its declarations.
component ReleasePackage(p: tutorial-releases::ChangedPackage,
    labels: tutorial-releases::ReleaseLabels) {
    <li>
        <details class="rel-pkg">
            <summary>
                <code class="rel-name">{p.name}</code>
                <span class="rel-file">{p.file}</span>
                <span class={`rel-bump rel-bump-${p.bump}`}>{p.bump}</span>
                <span class="rel-counts">{str(p.interface) + " " + labels.interface + " · " + str(p.structure) + " " + labels.structure + " · " + str(p.behaviour) + " " + labels.behaviour}</span>
            </summary>
            <ul class="rel-decls"><Each of={p.declarations} as="d"><ReleaseDecl d={d} labels={labels}/></Each></ul>
        </details>
    </li>
}

/// A declaration that differs, with its lines.
component ReleaseDecl(d: tutorial-releases::DeclarationSummary,
    labels: tutorial-releases::ReleaseLabels) {
    <li class="rel-decl">
        <p class="rel-decl-head">
            <code>{d.name}</code>
            <span class="rel-section">{d.section}</span>
            <span class={`rel-status rel-${d.status}`}>{labels[d.status]}</span>
            <span class={`rel-bump rel-bump-${d.bump}`}>{d.bump}</span>
        </p>
        <If test={len(d.notes) > 0}><ul class="rel-notes"><Each of={d.notes} as="n"><ReleaseNote n={n}/></Each></ul></If>
        <If test={d.values > 0}><p class="rel-values">{str(d.values) + " " + labels.values}</p></If>
    </li>
}

/// One line of a difference: its kind, what changed, before and after for a verdict, what it
/// means for a user.
component ReleaseNote(n: tutorial-releases::DifferenceNote) {
    <li class={`rel-note rel-${n.axis}`}>
        <span class="rel-axis">{n.axis}</span>
        <span class="rel-what">{n.what}</span>
        <If test={n.change != ""}><code class="rel-change">{n.change}</code></If>
        <If test={n.meaning != ""}><em class="rel-meaning">{n.meaning}</em></If>
    </li>
}

/// A package added or removed: its name and how many declarations it holds.
component ReleaseChip(p: tutorial-releases::PackageChip) {
    <li><code>{p.name}</code><span>{p.declarations}</span></li>
}

/// Text set as it is written: code. The vocabulary of std html has no such element.
element pre {
    extends: "global";
}

/// A break between two parts of a text.
element hr {
    extends: "global";
    close: "void";
}

/// A script the page loads from a file of the site; the vocabulary of std html has none. A page
/// holds no script text of its own.
element script {
    attributes: {src: "url", defer: "bool"};
}

/// The script of the Copy buttons of code blocks (copy.js): a page that holds a code block loads it
/// from the site (UXF-007).
data-input copy_js {
    file: "copy.js";
}
