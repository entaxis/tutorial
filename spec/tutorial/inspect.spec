part tutorial;

/// A declaration of the style sheet a fix of the UI rounds rests on (layout_guards): its name, what
/// it keeps true, and the pattern that finds it.
struct LayoutGuard {
    guard: String,
    keeps: String,
    pattern: String,
}

/// A rule of a style sheet (css_rules): its selector and its declarations.
struct CssRule {
    selector: String,
    body: String,
}

/// A state a page is in only after the reader acted (reader_states), and what sets it.
struct ReaderState {
    state: String,
    set_by: String,
}

/// What the style sheet does with a state graph's canvas (drawing_findings): whether the drawing
/// shrinks to it, and whether a canvas that scrolls shows where it goes on.
struct CanvasSheet {
    shrinks: Bool,
    cue: Bool,
}

/// Whether a link leaves the site: it names a scheme (`https:`, `mailto:`) or another host (`//`).
fn leaves_site(l: String) -> Bool {
    matches_regex(l, "(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//).*")
}

/// Whether a link of page `p` reaches a file of the drafts and, with a fragment, an element of that
/// id there. A link that leaves the site is not followed (rule external-link).
fn link_reaches(l: String, p: String, drafts: Map<String, String>) -> Bool {
    let file = if startswith(l, "#") { p } else { split(l, "#")[0] };
    let frag = if contains(l, "#") { slice(l, index_of(l, "#") + 1, len(l)) } else { "" };
    leaves_site(l)
        || has(drafts, file) && (frag == "" || contains(drafts[file], "id=\"" + frag + "\""))
}

/// Whether a script element is a file of the drafts: it names a `src` the drafts hold.
fn script_is_site_file(attrs: String, drafts: Map<String, String>) -> Bool {
    regex_captures(attrs, ".*src=\"([^\"]*)\".*") != null
        && has(drafts, regex_captures(attrs, ".*src=\"([^\"]*)\".*")[1])
}

/// What the links of a drawn page break: a link that reaches nothing, a link to another host.
fn link_findings(p: String, drafts: Map<String, String>) -> List<tutorial-design::Finding> {
    map(
        filter(
            map(regex_find_all(drafts[p], "href=\"([^\"]*)\""), |m| m[1]),
            |l| !link_reaches(l, p, drafts),
        ),
        |l| finding("broken-link", p, l),
    )
        + map(
            filter(
                map(regex_find_all(drafts[p], "<a [^>]*href=\"([^\"]*)\""), |m| m[1]),
                |l| leaves_site(l),
            ),
            |l| finding("external-link", p, l),
        )
}

/// What a drawn page breaks: what its links break, a load from another host, script text (a script
/// element not closed right after its tag) or a script that is no file of the site, a count of
/// titles other than one.
fn page_findings(p: String, drafts: Map<String, String>) -> List<tutorial-design::Finding> {
    let html = drafts[p];
    let titles = len(regex_find_all(html, "<h1[ >]"));
    link_findings(p, drafts) + map(
        regex_find_all(
            html,
            "<(?:link|img|source|video|audio|script)[^>]*(?:src|href)=\"(?:[a-zA-Z][a-zA-Z0-9+.\
                -]*:)?//[^\"]*\"",
        ),
        |m| finding("external-request", p, m[0]),
    )
        + map(
            filter(
                regex_find_all(html, "(<script([^>]*)>)(.{0,9})"),
                |m| !script_is_site_file(m[2], drafts) || m[3] != "</script>",
            ),
            |m| finding("script", p, m[1]),
        )
        + (if titles != 1 { [finding("one-title", p, str(titles) + " h1 elements")] } else { [] })
        + map(
            regex_find_all(html, "<a [^>]*aria-hidden=\"true\"[^>]*>"),
            |m| finding("hidden-focus", p, m[0]),
        )
        + map(
            filter(
                regex_find_all(html, "<pre(\\s[^>]*)?>|<div class=\"table-wrap\"[^>]*>"),
                |m| !contains(m[0], "tabindex=\"0\""),
            ),
            |m| finding("code-focus", p, m[0]),
        )
        + copy_findings(p, html)
        + home_findings(p, html, if has(drafts, "style.css") { drafts["style.css"] } else { "" })
        + table_label_findings(p, html)
}

examples page_findings {
    case(
        "p.html",
        {"p.html": "<h1>a</h1><script>x</script>"},
    ) => [{rule: "script", at: "p.html", what: "<script>"}];
    case(
        "p.html",
        {"p.html": "<p>b</p>"},
    ) => [{rule: "one-title", at: "p.html", what: "0 h1 elements"}];
    case(
        "p.html",
        {"p.html": "<h1>a</h1><a href=\"https://example.org/\">b</a>"},
    ) => [{rule: "external-link", at: "p.html", what: "https://example.org/"}];
    case(
        "p.html",
        {
            "p.html": "<h1>a</h1><h2 id=\"x\"><a class=\"anchor\" href=\"#x\" \
                aria-hidden=\"true\">#</a>X</h2>",
        },
    ) => [
             {
                 rule: "hidden-focus",
                 at: "p.html",
                 what: "<a class=\"anchor\" href=\"#x\" aria-hidden=\"true\">",
             },
         ];
    case(
        "p.html",
        {"p.html": "<h1>a</h1><pre><code>x</code></pre><pre tabindex=\"0\"><code>y</code></pre>"},
    ) => [{rule: "code-focus", at: "p.html", what: "<pre>"}];
}

/// What a page's tables lack to stand on a phone (rule table-labels, UXF-018): a cell of a table
/// without a `data-label` that names its column, which the style sheet shows above the cell when
/// the row stands as its cells (layout guard table-stack).
fn table_label_findings(p: String, html: String) -> List<tutorial-design::Finding> {
    map(
        filter(
            regex_find_all(html, "<td(\\s[^>]*)?>"),
            |c| regex_find(default(c[1], ""), "data-label=\"[^\"]*[^\"\\s][^\"]*\"") == null,
        ),
        |c| finding("table-labels", p, c[0]),
    )
}

examples table_label_findings {
    case(
        "p.html",
        "<table><thead><tr><th>A</th></tr></thead><tbody><tr><td>x</td><td \
            data-label=\"\">y</td></tr></tbody></table>",
    ) => [
             {rule: "table-labels", at: "p.html", what: "<td>"},
             {rule: "table-labels", at: "p.html", what: "<td data-label=\"\">"},
         ];
    case(
        "p.html",
        "<table><thead><tr><th>A</th></tr></thead><tbody><tr><td \
            data-label=\"A\">x</td></tr></tbody></table>",
    ) => [];
}

// excerpt inspect
/// What inspecting the drafts finds: what each page breaks, a style sheet that loads from another
/// host, every pair of the theme below its least contrast: `text` for text, `mark` for any other
/// mark, and every font size of the style sheet that can set text under `size` CSS pixels.
fn inspect_findings(drafts: Map<String, String>, theme: tutorial-design::Theme, text: Number,
    mark: Number, size: Number) -> List<tutorial-design::Finding> {
    flatten(map(filter(keys(drafts), |p| endswith(p, ".html")), |p| page_findings(p, drafts)))
        + flatten(
            map(filter(keys(drafts), |p| endswith(p, ".html")), |p| bar_findings(p, drafts[p])),
        )
        + map(
            filter(
                keys(drafts),
                |p| endswith(p, ".css")
                    && regex_find(drafts[p], "url\\(\\s*['\"]?(?:[a-zA-Z]+:)?//|@import") != null,
            ),
            |p| finding("external-request", p, "the style sheet loads from another host"),
        )
        + contrast_findings(theme, text, mark)
        + flatten(map(filter(keys(drafts), |p| p == "style.css"), |p| layout_findings(drafts[p])))
        + flatten(
            map(filter(keys(drafts), |p| p == "style.css"), |p| type_findings(drafts[p], size)),
        )
        + nav_findings(drafts)
        + flatten(map(filter(keys(drafts), |p| p == "style.css"), |p| motion_findings(drafts[p])))
        + flatten(
            map(
                filter(keys(drafts), |p| p == "style.css"),
                |p| focus_findings(
                    drafts[p],
                    join_with(
                        map(filter(keys(drafts), |q| endswith(q, ".html")), |q| drafts[q]),
                        "",
                    ),
                )
                    + ring_findings(
                        drafts[p],
                        join_with(
                            map(filter(keys(drafts), |q| endswith(q, ".html")), |q| drafts[q]),
                            "",
                        ),
                    )
                    + edge_findings(drafts[p], theme, mark),
            ),
        )
        + flatten(
            map(
                filter(keys(drafts), |p| endswith(p, ".html")),
                |p| graph_label_findings(
                    p,
                    drafts[p],
                    if has(drafts, "style.css") { drafts["style.css"] } else { "" },
                    size,
                ),
            ),
        )
}

// end inspect
/// Whether the bar on top of a page holds a search field with a label (a `label` for its id, with
/// text) among its inputs.
fn bar_has_search(bar: String) -> Bool {
    any(
        filter(
            map(regex_find_all(bar, "<input\\s[^>]*>"), |m| m[0]),
            |t| contains(t, "type=\"search\""),
        ),
        |t| regex_captures(t, ".*\\sid=\"([^\"]+)\".*") != null
            && regex_find(
                bar,
                "<label\\s[^>]*for=\"" + regex_captures(t, ".*\\sid=\"([^\"]+)\".*")[1]
                    + "\"[^>]*>[^<]*[^<\\s][^<]*</label>",
            )
                != null,
    )
}

/// Whether the bar on top of a page holds a menu button: a button that says whether its menu is
/// open (`aria-expanded`), names the element of the page it opens (`aria-controls`), and has a name
/// (its text, or `aria-label`).
fn bar_has_menu(bar: String, html: String) -> Bool {
    let buttons = map(
        slice(split(bar, "<button "), 1, len(split(bar, "<button "))),
        |s| {
            attrs: split(s, ">")[0],
            text: regex_replace(
                slice(s, index_of(s, ">") + 1, len(split(s, "</button>")[0])),
                "<[^>]*>",
                "",
            ),
        },
    );
    any(
        buttons,
        |b| contains(b.attrs, "aria-expanded=\"")
            && regex_captures(b.attrs, ".*aria-controls=\"([^\"]+)\".*") != null
            && contains(
                html,
                "id=\"" + regex_captures(b.attrs, ".*aria-controls=\"([^\"]+)\".*")[1] + "\"",
            )
            && (trim(b.text) != ""
                || regex_find(b.attrs, "aria-label=\"[^\"]*[^\"\\s][^\"]*\"") != null),
    )
}

/// What the bar on top of a drawn page lacks (UXF-008): a labelled search field, at every width,
/// and the menu button that opens the parts and the chapters on a narrow screen.
fn bar_findings(p: String, html: String) -> List<tutorial-design::Finding> {
    let top = split(html, "<header class=\"top\">");
    let bar = if len(top) > 1 { split(top[1], "</header>")[0] } else { "" };
    (if bar_has_search(bar) {
        []
    } else {
        [finding("search-and-menu", p, "no labelled search field in the bar on top")]
    })
        + (if bar_has_menu(bar, html) {
            []
        } else {
            [finding("search-and-menu", p, "no named menu button in the bar on top")]
        })
}

examples bar_findings {
    case(
        "p.html",
        "<header class=\"top\"><a href=\"index.html\">Home</a></header>",
    ) => [
             {
                 rule: "search-and-menu",
                 at: "p.html",
                 what: "no labelled search field in the bar on top",
             },
             {
                 rule: "search-and-menu",
                 at: "p.html",
                 what: "no named menu button in the bar on top",
             },
         ];
    case(
        "p.html",
        "<header class=\"top\"><label for=\"q\">Search</label><input id=\"q\" \
            type=\"search\"><button type=\"button\" aria-expanded=\"false\" \
            aria-controls=\"m\"><span>Menu</span></button><div id=\"m\" hidden></div></header>",
    ) => [];
    case(
        "p.html",
        "<header class=\"top\"><label for=\"q\"></label><input id=\"q\" type=\"search\"><button \
            type=\"button\" aria-expanded=\"false\" aria-controls=\"m\"><svg \
            aria-hidden=\"true\"></svg></button><div id=\"m\" hidden></div></header>",
    ) => [
             {
                 rule: "search-and-menu",
                 at: "p.html",
                 what: "no labelled search field in the bar on top",
             },
             {
                 rule: "search-and-menu",
                 at: "p.html",
                 what: "no named menu button in the bar on top",
             },
         ];
}

/// The declarations of the style sheet that fixes of the UI rounds rest on (ux/findings), each with
/// what it keeps true: a later edit that drops one brings the defect back, so the production
/// refuses it.
fn layout_guards() -> List<LayoutGuard> {
    [
        {
            guard: "page-scroll",
            keeps: "no page scrolls sideways or is laid out wider than a phone",
            pattern: "html \\{[^}]*overflow-x: clip",
        },
        {
            guard: "code-scroll-cue",
            keeps: "a code block that scrolls shows shadows where it goes on",
            pattern: "\\.code pre \\{[^}]*background-attachment: local",
        },
        {
            guard: "code-wrap",
            keeps: "a long line wraps without changing its source or indentation",
            pattern: "\\.code pre \\{[^}]*white-space: pre-wrap;[^}]*overflow-wrap: \
                anywhere;[^}]*text-indent: 1\\.5ch hanging each-line",
        },
        {
            guard: "runner-result",
            keeps: "the live result has a row below the scenario and its expected answer",
            pattern: "\\.runner-live \\{[^}]*grid-area: 3 / 1 / auto / -1",
        },
        {
            guard: "brand-fit",
            keeps: "the search field leaves room for the full home link",
            pattern: "\\.brand \\{[^}]*flex: none",
        },
        {
            guard: "rail-cue",
            keeps: "the chapter list fades where it scrolls on",
            pattern: "\\.side, \\.toc \\{[^}]*mask-image",
        },
        {
            guard: "copy-in-bar",
            keeps: "a code block's Copy button stands in its bar, never over its text",
            pattern: "\\.code-copy \\{[^}]*grid-area: 1 / 3",
        },
        {
            guard: "text-measure",
            keeps: "a line of prose holds 60 to 75 characters",
            pattern: "\\.prose > p, [^{]*\\{[^}]*max-width: 3[0-4]em",
        },
        {
            guard: "chip-words",
            keeps: "an inline code chip breaks at its spaces only, never inside a word",
            pattern: "code\\.chip, \\.chip-words > span \\{[^}]*display: inline-block",
        },
        {
            guard: "table-scroll-cue",
            keeps: "a table that scrolls shows shadows where it goes on, in the colour of its \
                muted text",
            pattern: "\\.table-wrap \\{[^}]*linear-gradient\\(to left, \
                var\\(--muted\\)[^}]*background-attachment: local",
        },
        {
            guard: "control-edge",
            keeps: "the Menu button's edge stands out from the bar by 3:1 (the edge token)",
            pattern: "\\.menu-button \\{[^}]*border: 1px solid var\\(--edge\\)",
        },
        {
            guard: "control-edge",
            keeps: "a button's edge stands out from its ground by 3:1 (the edge token)",
            pattern: "\\.btn \\{[^}]*border: 1px solid var\\(--edge\\)",
        },
        {
            guard: "control-edge",
            keeps: "the Copy button's edge stands out from the code by 3:1 (code-muted)",
            pattern: "\\.code-copy \\{[^}]*border: 1px solid var\\(--code-muted\\)",
        },
        {
            guard: "control-edge",
            keeps: "a runner's field stands out from its ground by 3:1 (the edge token)",
            pattern: "\\.runner-field input \\{[^}]*border: 1px solid var\\(--edge\\)",
        },
        {
            guard: "code-edge",
            keeps: "a code block's edge stands out from the page by 3:1 in both schemes",
            pattern: "\\.code \\{[^}]*border: 1px solid var\\(--code-edge\\)",
        },
        {
            guard: "control-font",
            keeps: "a button sets its words in the page's face, not the browser's",
            pattern: "\\.btn \\{[^}]*font-family: inherit",
        },
        {
            guard: "bar-keeps-place",
            keeps: "typing in the bar on top, or its Menu button's focus, does not scroll the \
                page",
            pattern: "html:has\\(\\.top :focus\\) \\{[^}]*scroll-padding-top: 0",
        },
        {
            guard: "menu-cue",
            keeps: "the open menu shows shadows where it scrolls on, over its own ground",
            pattern: "\\.menu:not\\(\\[hidden\\]\\) \\{[^}]*background-attachment: local",
        },
        {
            guard: "bar-room",
            keeps: "on a phone the Menu button shows its mark alone, so the search field has room",
            pattern: "\\.menu-button span \\{[^}]*clip-path: inset\\(50%\\)",
        },
        {
            guard: "side-fit",
            keeps: "between 64rem and 76rem the list of chapters is set closer, so its chapters \
                stay in view",
            pattern: "\\.side \\.contents a \\{[^}]*line-height: 1\\.3",
        },
        {
            guard: "disclosure-edge",
            keeps: "the box of On this page stands out from the page by 3:1 (the edge token)",
            pattern: "\\.page-toc \\{[^}]*border: 1px solid var\\(--edge\\)",
        },
        {
            guard: "disclosure-edge",
            keeps: "a package box of a release stands out from its ground by 3:1 (the edge token)",
            pattern: "\\.rel-pkg \\{[^}]*border: 1px solid var\\(--edge\\)",
        },
        {
            guard: "disclosure-mark",
            keeps: "a package box of a release shows that it opens",
            pattern: "\\.rel-pkg summary::after \\{",
        },
        {
            guard: "tap-size",
            keeps: "on a phone a Copy button is 44 px tall",
            pattern: "\\.code-copy \\{[^}]*min-height: 2\\.75rem",
        },
        {
            guard: "table-stack",
            keeps: "on a phone a table row stands as its cells, each under the name of its column",
            pattern: "td::before \\{[^}]*content: attr\\(data-label\\)",
        },
    ]
}

/// What a style sheet lacks of the layout guards.
fn layout_findings(css: String) -> List<tutorial-design::Finding> {
    map(
        filter(layout_guards(), |g| regex_find(css, g.pattern) == null),
        |g| finding("layout", "style.css", g.guard + ": " + g.keeps),
    )
}

examples layout_findings {
    case(
        "html { overflow-x: clip; }",
    ) => [
             {
                 rule: "layout",
                 at: "style.css",
                 what: "code-scroll-cue: a code block that scrolls shows shadows where it goes on",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "code-wrap: a long line wraps without changing its source or indentation",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "runner-result: the live result has a row below the scenario and its \
                     expected answer",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "brand-fit: the search field leaves room for the full home link",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "rail-cue: the chapter list fades where it scrolls on",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "copy-in-bar: a code block's Copy button stands in its bar, never over \
                     its text",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "text-measure: a line of prose holds 60 to 75 characters",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "chip-words: an inline code chip breaks at its spaces only, never inside \
                     a word",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "table-scroll-cue: a table that scrolls shows shadows where it goes on, \
                     in the colour of its muted text",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-edge: the Menu button's edge stands out from the bar by 3:1 (the \
                     edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-edge: a button's edge stands out from its ground by 3:1 (the \
                     edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-edge: the Copy button's edge stands out from the code by 3:1 \
                     (code-muted)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-edge: a runner's field stands out from its ground by 3:1 (the \
                     edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "code-edge: a code block's edge stands out from the page by 3:1 in both \
                     schemes",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-font: a button sets its words in the page's face, not the \
                     browser's",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "bar-keeps-place: typing in the bar on top, or its Menu button's focus, \
                     does not scroll the page",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "menu-cue: the open menu shows shadows where it scrolls on, over its own \
                     ground",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "bar-room: on a phone the Menu button shows its mark alone, so the search \
                     field has room",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "side-fit: between 64rem and 76rem the list of chapters is set closer, so \
                     its chapters stay in view",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "disclosure-edge: the box of On this page stands out from the page by 3:1 \
                     (the edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "disclosure-edge: a package box of a release stands out from its ground \
                     by 3:1 (the edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "disclosure-mark: a package box of a release shows that it opens",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "tap-size: on a phone a Copy button is 44 px tall",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "table-stack: on a phone a table row stands as its cells, each under the \
                     name of its column",
             },
         ];
    case(
        "html { overflow-x: clip; }\n.code pre { white-space: pre-wrap; overflow-wrap: anywhere; \
            text-indent: 1.5ch hanging each-line; background-attachment: local; }\n.brand { \
            flex: none; }\n.runner-live { grid-area: 3 / 1 / auto / -1; }\n.side, .toc { \
            mask-image: none; }\n.prose > p, .prose > ul { max-width: 44em; }\ncode.chip, \
            .chip-words > span { display: inline-block; }",
    ) => [
             {
                 rule: "layout",
                 at: "style.css",
                 what: "copy-in-bar: a code block's Copy button stands in its bar, never over \
                     its text",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "text-measure: a line of prose holds 60 to 75 characters",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "table-scroll-cue: a table that scrolls shows shadows where it goes on, \
                     in the colour of its muted text",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-edge: the Menu button's edge stands out from the bar by 3:1 (the \
                     edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-edge: a button's edge stands out from its ground by 3:1 (the \
                     edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-edge: the Copy button's edge stands out from the code by 3:1 \
                     (code-muted)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-edge: a runner's field stands out from its ground by 3:1 (the \
                     edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "code-edge: a code block's edge stands out from the page by 3:1 in both \
                     schemes",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "control-font: a button sets its words in the page's face, not the \
                     browser's",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "bar-keeps-place: typing in the bar on top, or its Menu button's focus, \
                     does not scroll the page",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "menu-cue: the open menu shows shadows where it scrolls on, over its own \
                     ground",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "bar-room: on a phone the Menu button shows its mark alone, so the search \
                     field has room",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "side-fit: between 64rem and 76rem the list of chapters is set closer, so \
                     its chapters stay in view",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "disclosure-edge: the box of On this page stands out from the page by 3:1 \
                     (the edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "disclosure-edge: a package box of a release stands out from its ground \
                     by 3:1 (the edge token)",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "disclosure-mark: a package box of a release shows that it opens",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "tap-size: on a phone a Copy button is 44 px tall",
             },
             {
                 rule: "layout",
                 at: "style.css",
                 what: "table-stack: on a phone a table row stands as its cells, each under the \
                     name of its column",
             },
         ];
}

/// Whether the head of a code block (what stands between its figure and its text) holds a Copy
/// button a keyboard reaches, whose accessible name starts with the word it shows and says more,
/// and a live region that says it copied (UXF-007).
fn copy_control_ok(head: String) -> Bool {
    let bs = filter(
        regex_find_all(head, "<button([^>]*)>([^<]*)</button>"),
        |m| contains(m[1], "class=\"code-copy\""),
    );
    let name = if len(bs) == 1 {
        default(regex_captures(bs[0][1], ".*aria-label=\"([^\"]*)\".*"), ["", ""])[1]
    } else {
        ""
    };
    len(bs) == 1 && trim(bs[0][2]) != "" && startswith(name, trim(bs[0][2]) + " ")
        && contains(bs[0][1], "type=\"button\"")
        && !contains(bs[0][1], "tabindex=\"-1\"")
        && !contains(bs[0][1], " hidden")
        && !contains(bs[0][1], " disabled")
        && contains(head, "aria-live=\"polite\"")
}

/// What the code blocks of a drawn page break (rule copy-control): a block without its Copy button
/// (copy_control_ok), and a page with a Copy button that does not load copy.js.
fn copy_findings(p: String, html: String) -> List<tutorial-design::Finding> {
    let figures = split(html, "<figure class=\"code\"");
    map(
        filter(
            map(slice(figures, 1, len(figures)), |f| slice(f, 0, max(0, index_of(f, "<pre")))),
            |h| !copy_control_ok(h),
        ),
        |h| finding(
            "copy-control",
            p,
            "<figure class=\"code\"" + slice(h, 0, index_of(h, ">") + 1),
        ),
    )
        + (if contains(html, "class=\"code-copy\"") && !contains(html, "<script src=\"copy.js\"") {
            [finding("copy-control", p, "a Copy button without copy.js")]
        } else {
            []
        })
}

examples copy_findings {
    case(
        "p.html",
        "<figure class=\"code\" data-lang=\"sh\"><figcaption \
            class=\"code-bar\"><span>sh</span></figcaption><pre \
            tabindex=\"0\"><code>ls</code></pre></figure>",
    ) => [{rule: "copy-control", at: "p.html", what: "<figure class=\"code\" data-lang=\"sh\">"}];
    case(
        "p.html",
        "<script src=\"copy.js\" defer></script><figure class=\"code\" \
            data-lang=\"sh\"><figcaption class=\"code-bar\"><span>sh</span></figcaption><span \
            class=\"code-copied\" aria-live=\"polite\"></span><button class=\"code-copy\" \
            type=\"button\" aria-label=\"Copy the commands\">Copy</button><pre \
            tabindex=\"0\"><code>ls</code></pre></figure>",
    ) => [];
    case(
        "p.html",
        "<figure class=\"code\"><span class=\"code-copied\" aria-live=\"polite\"></span><button \
            class=\"code-copy\" type=\"button\" aria-label=\"Copy the \
            commands\">Copy</button><pre>",
    ) => [{rule: "copy-control", at: "p.html", what: "a Copy button without copy.js"}];
    case(
        "p.html",
        "<script src=\"copy.js\" defer></script><figure class=\"code\"><span \
            class=\"code-copied\" aria-live=\"polite\"></span><button class=\"code-copy\" \
            type=\"button\" aria-label=\"Copy\" tabindex=\"-1\">Copy</button><pre>",
    ) => [{rule: "copy-control", at: "p.html", what: "<figure class=\"code\">"}];
}

/// The links of the start page before its list of chapters that are not its one next step: the
/// primary link to the first chapter (rule one-action, UXF-012). The start page offers that one
/// step and puts every other text after the chapters; a page without the list, a second primary
/// link or none breaks it too.
fn action_findings(p: String, html: String) -> List<tutorial-design::Finding> {
    let start = max(0, index_of(html, "<main id=\"content\" class=\"home\""));
    let end = index_of(html, "id=\"chapters\"");
    let head = if end < start { slice(html, start, len(html)) } else { slice(html, start, end) };
    let cards = regex_find_all(html, "<a class=\"card\" href=\"([^\"]*)\"");
    let first = if len(cards) == 0 { "" } else { "href=\"" + cards[0][1] + "\"" };
    let links = map(regex_find_all(head, "<a [^>]*>"), |m| m[0]);
    let primary = filter(
        links,
        |l| contains(l, "btn-primary") && first != "" && contains(l, first),
    );
    map(filter(links, |l| !contains(primary, l)), |l| finding("one-action", p, l))
        + (if len(primary) != 1 {
            [finding("one-action", p, str(len(primary)) + " primary links to the first chapter")]
        } else {
            []
        })
        + (if end < start { [finding("one-action", p, "no list of chapters")] } else { [] })
        + (if contains(head, "class=\"home-prose") {
            [finding("one-action", p, "text before the list of chapters")]
        } else {
            []
        })
}

examples action_findings {
    case(
        "index.html",
        "<main id=\"content\" class=\"home\"><a class=\"btn btn-primary\" \
            href=\"a.html\">Start</a><section id=\"chapters\"><a class=\"card\" \
            href=\"a.html\">A</a></section>",
    ) => [];
    case(
        "index.html",
        "<main id=\"content\" class=\"home\"><a class=\"btn btn-primary\" \
            href=\"a.html\">Start</a><a class=\"btn\" href=\"#chapters\">Chapters</a><section \
            class=\"home-prose prose\"></section><section id=\"chapters\"><a class=\"card\" \
            href=\"a.html\">A</a></section>",
    ) => [
             {rule: "one-action", at: "index.html", what: "<a class=\"btn\" href=\"#chapters\">"},
             {rule: "one-action", at: "index.html", what: "text before the list of chapters"},
         ];
    case(
        "index.html",
        "<main id=\"content\" class=\"home\"><p>Go to <a href=\"b.html\">B</a>.</p><section \
            id=\"chapters\"><a class=\"card\" href=\"a.html\">A</a></section>",
    ) => [
             {rule: "one-action", at: "index.html", what: "<a href=\"b.html\">"},
             {rule: "one-action", at: "index.html", what: "0 primary links to the first chapter"},
         ];
}

/// Whether a card's summary, as the page holds it (escaped), is whole: it ends a sentence and holds
/// no more characters than a card shows (card_chars).
fn whole_summary(t: String) -> Bool {
    len(regex_replace(t, "&#?[a-zA-Z0-9]+;", "x")) <= card_chars()
        && matches_regex(t, "(?:.|\n)*[.!?](?:&[a-z0-9#]+;|\\))?")
}

/// What the cards of the start page break (rule card-summary, UXF-011): a summary that is no whole
/// sentence or longer than a card shows, and a style sheet that cuts a summary off.
fn summary_findings(p: String, html: String, css: String) -> List<tutorial-design::Finding> {
    map(
        filter(
            map(regex_find_all(html, "<span class=\"card-lead\">([^<]*)</span>"), |m| m[1]),
            |t| t != "" && !whole_summary(t),
        ),
        |t| finding("card-summary", p, slice(t, 0, 60)),
    )
        + (if regex_find(
            css,
            "\\.card-lead(?:[^-a-z0-9_{][^{]*)?\\{[^}]*(?:line-clamp|text-overflow)",
        )
            != null {
            [finding("card-summary", "style.css", "the style sheet cuts card summaries off")]
        } else {
            []
        })
}

examples summary_findings {
    case(
        "index.html",
        "<span class=\"card-lead\">One whole sentence of the shelf&#39;s.</span><span \
            class=\"card-lead\"></span>",
        ".card-lead { color: gray; }\n.x { line-clamp: 2; }",
    ) => [];
    case(
        "index.html",
        "<span class=\"card-lead\">Cut mid</span>",
        ".card-lead {\n  display: -webkit-box;\n  -webkit-line-clamp: 4;\n}",
    ) => [
             {rule: "card-summary", at: "index.html", what: "Cut mid"},
             {
                 rule: "card-summary",
                 at: "style.css",
                 what: "the style sheet cuts card summaries off",
             },
         ];
}

/// What the start page breaks: rule one-action (action_findings) and rule card-summary
/// (summary_findings). Any other page breaks neither.
fn home_findings(p: String, html: String, css: String) -> List<tutorial-design::Finding> {
    if contains(html, "<main id=\"content\" class=\"home\"") {
        action_findings(p, html) + summary_findings(p, html, css)
    } else {
        []
    }
}

/// What the navigation of the drawn pages lacks where the columns beside the text are gone, and for
/// a screen reader: a chapter's sections in a disclosure at its top (rule section-list, UXF-029),
/// the chapter named in the bar on top (rule current-chapter, UXF-030), a name for every side
/// landmark (rule named-aside, UXF-031), and the declarations of the style sheet that show the
/// first two on a narrow screen.
fn nav_findings(drafts: Map<String, String>) -> List<tutorial-design::Finding> {
    flatten(
        map(filter(keys(drafts), |p| endswith(p, ".html")), |p| page_nav_findings(p, drafts[p])),
    )
        + flatten(map(filter(keys(drafts), |p| p == "style.css"), |p| narrow_findings(drafts[p])))
}

/// What the navigation of one drawn page lacks: on a chapter page its sections in a disclosure and
/// its name in the bar on top; on any page a name for each side landmark.
fn page_nav_findings(p: String, html: String) -> List<tutorial-design::Finding> {
    (if contains(html, "<main id=\"content\" class=\"main\"") {
        section_findings(p, html) + here_findings(p, html)
    } else {
        []
    })
        + aside_findings(p, html)
}

/// What a chapter page lacks of its sections in a disclosure (rule section-list, UXF-029): a
/// `details` of class page-toc before its first section, with a summary that names it and a link to
/// every section (a heading h2 or h3 with an anchor). A chapter without sections needs none.
fn section_findings(p: String, html: String) -> List<tutorial-design::Finding> {
    let ids = map(regex_find_all(html, "<h[23] id=\"([^\"]+)\""), |m| m[1]);
    let at = index_of(html, "<details class=\"page-toc\"");
    let box = if at < 0 { "" } else { split(slice(html, at, len(html)), "</details>")[0] };
    if len(ids) == 0 {
        []
    } else if at < 0 || at > index_of(html, "<h2 id=\"") {
        [finding("section-list", p, "no disclosure of the sections before the first of them")]
    } else {
        (if regex_find(box, "<summary[^>]*>[^<]*[^<\\s][^<]*</summary>") == null {
            [finding("section-list", p, "a disclosure of the sections without a name")]
        } else {
            []
        })
            + map(
                filter(ids, |i| !contains(box, "href=\"#" + i + "\"")),
                |i| finding("section-list", p, "the disclosure of the sections lacks #" + i),
            )
            + listed_findings(p, html)
    }
}

examples section_findings {
    case("p.html", "<h1>A</h1><p>a</p>") => [];
    case(
        "p.html",
        "<h1>A</h1><h2 id=\"x\">X</h2>",
    ) => [
             {
                 rule: "section-list",
                 at: "p.html",
                 what: "no disclosure of the sections before the first of them",
             },
         ];
    case(
        "p.html",
        "<h1>A</h1><details class=\"page-toc\"><summary>On this page</summary><a \
            href=\"#x\">X</a><a href=\"#y\">Y</a></details><h2 id=\"x\">X</h2><h3 \
            id=\"y\">Y</h3>",
    ) => [];
    case(
        "p.html",
        "<h1>A</h1><details class=\"page-toc\"><summary> </summary><a \
            href=\"#x\">X</a></details><h2 id=\"x\">X</h2><h3 id=\"y\">Y</h3>",
    ) => [
             {
                 rule: "section-list",
                 at: "p.html",
                 what: "a disclosure of the sections without a name",
             },
             {rule: "section-list", at: "p.html", what: "the disclosure of the sections lacks #y"},
         ];
}

/// What the list of chapters beside a chapter lacks of its sections (rule section-list, UXF-047):
/// under the current chapter's item, a list of class contents-sections with a link to every section
/// of level two, so the sections are one click away wherever the reader is (the side column, and
/// the menu on a narrow screen). A page without the side column needs none.
fn listed_findings(p: String, html: String) -> List<tutorial-design::Finding> {
    let sides = split(html, "<aside class=\"side\"");
    let side = if len(sides) > 1 { split(sides[1], "</aside>")[0] } else { "" };
    let here = split(side, "aria-current=\"page\"");
    let item = if len(here) > 1 { split(here[1], "</ol>")[0] } else { "" };
    let ids = map(regex_find_all(html, "<h2 id=\"([^\"]+)\""), |m| m[1]);
    if side == "" {
        []
    } else if !contains(item, "<ol class=\"contents-sections\"") {
        [finding("section-list", p, "the list of chapters lists no section under the chapter")]
    } else {
        map(
            filter(ids, |i| !contains(item, "href=\"#" + i + "\"")),
            |i| finding(
                "section-list",
                p,
                "the list of chapters lacks #" + i + " under the chapter",
            ),
        )
    }
}

examples listed_findings {
    case("p.html", "<h1>A</h1><h2 id=\"x\">X</h2>") => [];
    case(
        "p.html",
        "<aside class=\"side\"><ol><li><a href=\"p.html\" \
            aria-current=\"page\">A</a></li></ol></aside><h2 id=\"x\">X</h2>",
    ) => [
             {
                 rule: "section-list",
                 at: "p.html",
                 what: "the list of chapters lists no section under the chapter",
             },
         ];
    case(
        "p.html",
        "<aside class=\"side\"><ol><li><a href=\"p.html\" aria-current=\"page\">A</a><ol \
            class=\"contents-sections\"><li><a href=\"#x\">X</a></li></ol></li></ol></aside><h2 \
            id=\"x\">X</h2><h2 id=\"y\">Y</h2><h3 id=\"z\">Z</h3>",
    ) => [
             {
                 rule: "section-list",
                 at: "p.html",
                 what: "the list of chapters lacks #y under the chapter",
             },
         ];
}

/// What the bar on top of a chapter page lacks (rule current-chapter, UXF-030): a line of class
/// top-here that names the chapter, with a word that says what it names, the chapter's number (of
/// the current item of the list of chapters) and its title (the page's h1).
fn here_findings(p: String, html: String) -> List<tutorial-design::Finding> {
    let top = split(html, "<header class=\"top\">");
    let bar = if len(top) > 1 { split(top[1], "</header>")[0] } else { "" };
    let lines = split(bar, "<p class=\"top-here\">");
    let line = if len(lines) > 1 { split(lines[1], "</p>")[0] } else { "" };
    let words = regex_find_all(line, "<span class=\"top-here-label\">([^<]*)</span>");
    let titles = map(regex_find_all(html, "<h1>([^<]*)</h1>"), |m| m[1]);
    let numbers = map(
        regex_find_all(html, "aria-current=\"page\"><span class=\"no\">([^<]*)</span>"),
        |m| m[1],
    );
    if len(words) == 1 && trim(words[0][1]) != "" && len(titles) == 1
        && contains(line, ">" + titles[0] + "<")
        && (len(numbers) == 0 || contains(line, ">" + numbers[0] + "<")) {
        []
    } else {
        [finding("current-chapter", p, "the bar on top does not name the chapter")]
    }
}

examples here_findings {
    case(
        "p.html",
        "<header class=\"top\"><p class=\"top-here\"><span \
            class=\"top-here-label\">Chapter</span> <span class=\"top-here-no\">03</span> <span \
            class=\"top-here-title\">A</span></p></header><a href=\"p.html\" \
            aria-current=\"page\"><span class=\"no\">03</span><span>A</span></a><h1>A</h1>",
    ) => [];
    case(
        "p.html",
        "<header class=\"top\"><p class=\"top-here\"><span class=\"top-here-label\"></span> \
            <span class=\"top-here-no\">03</span> <span \
            class=\"top-here-title\">A</span></p></header><h1>A</h1>",
    ) => [
             {
                 rule: "current-chapter",
                 at: "p.html",
                 what: "the bar on top does not name the chapter",
             },
         ];
    case(
        "p.html",
        "<header class=\"top\"><a href=\"index.html\">Home</a></header><h1>A</h1>",
    ) => [
             {
                 rule: "current-chapter",
                 at: "p.html",
                 what: "the bar on top does not name the chapter",
             },
         ];
}

/// The side landmarks of a page without a name (rule named-aside, UXF-031): an `aside` outside the
/// page's main (inside it an aside is no landmark) with no `aria-label` that says something.
fn aside_findings(p: String, html: String) -> List<tutorial-design::Finding> {
    let outside = split(html, "<main")[0]
        + (if contains(html, "</main>") { split(html, "</main>")[1] } else { "" });
    map(
        filter(
            map(regex_find_all(outside, "<aside(?:\\s[^>]*)?>"), |m| m[0]),
            |t| regex_find(t, "aria-label=\"[^\"]*[^\"\\s][^\"]*\"") == null,
        ),
        |t| finding("named-aside", p, t),
    )
}

examples aside_findings {
    case(
        "p.html",
        "<aside class=\"side\"><nav></nav></aside><main id=\"content\"><aside \
            class=\"callout\"></aside></main><aside class=\"toc\" aria-label=\"On this \
            page\"></aside><aside class=\"x\" aria-label=\"\"></aside>",
    ) => [
             {rule: "named-aside", at: "p.html", what: "<aside class=\"side\">"},
             {rule: "named-aside", at: "p.html", what: "<aside class=\"x\" aria-label=\"\">"},
         ];
}

/// What the style sheet lacks to show a chapter's place on a narrow screen: the disclosure of its
/// sections below 76rem, where the column of its headings goes (rule section-list), and the line
/// naming it below 64rem, where the list of chapters goes into the menu (rule current-chapter).
fn narrow_findings(css: String) -> List<tutorial-design::Finding> {
    (if regex_find(
        css,
        "@media \\(max-width: 76rem\\) \\{\\s*(?:\\.page-toc|\\[data-eui-layout=\"compact\"\\]) \
            \\{ display: block",
    )
        == null {
        [finding("section-list", "style.css", "no disclosure of the sections below 76rem")]
    } else {
        []
    })
        + (if regex_find(
            css,
            "@media \\(max-width: 63\\.99rem\\) \\{\\s*\\.top-here \\{ display: flex",
        )
            == null {
            [finding("current-chapter", "style.css", "no line naming the chapter below 64rem")]
        } else {
            []
        })
}

examples narrow_findings {
    case(
        ".page-toc { display: none; }",
    ) => [
             {
                 rule: "section-list",
                 at: "style.css",
                 what: "no disclosure of the sections below 76rem",
             },
             {
                 rule: "current-chapter",
                 at: "style.css",
                 what: "no line naming the chapter below 64rem",
             },
         ];
    case(
        "@media (max-width: 76rem) {\n  .page-toc { display: block; }\n}\n@media (max-width: \
            63.99rem) {\n  .top-here { display: flex; }\n}",
    ) => [];
}

/// The rules of a style sheet, comments dropped: each its selector and its declarations.
fn css_rules(css: String) -> List<CssRule> {
    map(
        regex_find_all(
            regex_replace(css, "/\\*[^*]*\\*+(?:[^/*][^*]*\\*+)*/", ""),
            "([^{}]*)\\{([^{}]*)\\}",
        ),
        |r| {selector: trim(r[1]), body: r[2]},
    )
}

/// The values a style sheet gives `property` in the rules whose selector list names one of
/// `selectors`, in their order.
fn css_values(css: String, selectors: List<String>, property: String) -> List<String> {
    flatten(
        map(
            filter(
                css_rules(css),
                |r| any(split(r.selector, ","), |s| contains(selectors, trim(s))),
            ),
            |r| map(
                regex_find_all(r.body, "(?:^|;)\\s*" + property + "\\s*:\\s*([^;]*)"),
                |m| trim(m[1]),
            ),
        ),
    )
}

/// The states a page's script or control is in only after the reader acted, each with what sets it.
/// An animation without end runs only under one of them (rule endless-motion).
fn reader_states() -> List<ReaderState> {
    [
        {state: ":checked", set_by: "the reader turns a control on (a state graph's Play)"},
        {state: "[data-busy=\"true\"]", set_by: "runner.js, while a run the reader started goes"},
        {
            state: "[data-state=\"running\"]",
            set_by: "runner.js, while a scenario of that run goes",
        },
    ]
}

/// What a style sheet breaks of WCAG 2.2.2 (rule endless-motion, UXF-024): a rule that runs an
/// animation without end (`infinite`) under a selector that names none of the reader's states
/// (reader_states), so it starts by itself and nothing on the page stops it. Each finding names the
/// selector.
fn motion_findings(css: String) -> List<tutorial-design::Finding> {
    map(
        filter(
            css_rules(css),
            |r| regex_find(r.body, "(?:^|;)\\s*animation(?:-iteration-count)?\\s*:[^;]*infinite")
                != null
                && !any(reader_states(), |s| contains(r.selector, s.state)),
        ),
        |r| finding("endless-motion", "style.css", r.selector),
    )
}

examples motion_findings {
    case(
        "/* a: b */\n.a::before {\n  animation: live 2.2s ease-out \
            infinite;\n}\n.r[data-busy=\"true\"] .a::before { animation: live 1s infinite; }\n.c \
            { animation: enter .35s ease-out both; }",
    ) => [{rule: "endless-motion", at: "style.css", what: ".a::before"}];
    case(
        "@media (x) {\n  .d { animation-iteration-count: infinite; }\n}\n.e:has(input:checked) \
            .f { animation: m 1s linear infinite; }",
    ) => [{rule: "endless-motion", at: "style.css", what: ".d"}];
}

/// The classes a rule of the style sheet draws at opacity 0: the last class of each selector of a
/// rule whose declarations set `opacity: 0`.
fn faded_classes(css: String) -> List<String> {
    set(
        flatten(
            map(
                filter(
                    css_rules(css),
                    |r| regex_find(r.body, "(?:^|;)\\s*opacity\\s*:\\s*0\\s*(?:;|$)") != null,
                ),
                |r| flatten(
                    map(
                        split(r.selector, ","),
                        |s| map(regex_find_all(trim(s), "\\.([A-Za-z0-9_-]+)$"), |m| m[1]),
                    ),
                ),
            ),
        ),
    )
}

/// Whether a rule of the style sheet draws class `c` again at opacity 1 when it, or a box around
/// it, has the keyboard's focus (`.c:focus`, `.c:focus-visible`, `:focus-within .c`).
fn shown_on_focus(css: String, c: String) -> Bool {
    any(
        css_rules(css),
        |r| regex_find(r.body, "(?:^|;)\\s*opacity\\s*:\\s*1\\s*(?:;|$)") != null
            && any(
                split(r.selector, ","),
                |s| contains(s, "." + c + ":focus")
                    || regex_find(s, ":focus-within\\s[^,]*\\." + c + "(?:$|[^A-Za-z0-9_-])")
                        != null,
            ),
    )
}

/// What the style sheet hides of the keyboard's focus (rule focus-visible, UXF-045): a class the
/// pages `html` put on a link or a button that a rule draws at opacity 0, with no rule that draws
/// it again under focus. Its focus ring would be drawn at opacity 0: WCAG 2.4.7.
fn focus_findings(css: String, html: String) -> List<tutorial-design::Finding> {
    map(
        filter(
            faded_classes(css),
            |c| regex_find(
                html,
                "<(?:a|button)\\s[^>]*class=\"(?:[^\"]*\\s)?" + c + "(?:\\s[^\"]*)?\"",
            )
                != null
                && !shown_on_focus(css, c),
        ),
        |c| finding(
            "focus-visible",
            "style.css",
            "." + c + ": a link or button drawn at opacity 0, and at opacity 0 under focus",
        ),
    )
}

examples focus_findings {
    case(
        ".anchor { opacity: 0; }\n.h:hover .anchor { opacity: 1; }",
        "<h2><a class=\"anchor\" href=\"#x\">#</a>X</h2>",
    ) => [
             {
                 rule: "focus-visible",
                 at: "style.css",
                 what: ".anchor: a link or button drawn at opacity 0, and at opacity 0 under \
                     focus",
             },
         ];
    case(
        ".anchor { opacity: 0; }\n.anchor:focus-visible { opacity: 1; }",
        "<h2><a class=\"anchor\" href=\"#x\">#</a>X</h2>",
    ) => [];
    case(
        ".anchor { opacity: 0; }\n.h:focus-within .anchor { opacity: 1; }",
        "<h2><a class=\"anchor\" href=\"#x\">#</a>X</h2>",
    ) => [];
    case(".fade { opacity: 0; }", "<p class=\"fade\">x</p>") => [];
}

/// What the style sheet leaves to the browser of the keyboard's focus (rule focus-visible,
/// UXF-055): for each of a button and a field (`input`) the pages hold, no rule of the style sheet
/// for `button:focus-visible` or `input:focus-visible` that draws a solid outline. The browser's
/// own ring is 1 px at no offset and can vanish into a button's fill.
fn ring_findings(css: String, html: String) -> List<tutorial-design::Finding> {
    map(
        filter(
            ["button", "input"],
            |t| contains(html, "<" + t + " ")
                && !any(
                    css_rules(css),
                    |r| any(split(r.selector, ","), |s| trim(s) == t + ":focus-visible")
                        && regex_find(r.body, "(?:^|;)\\s*outline\\s*:[^;]*solid") != null,
                ),
        ),
        |t| finding(
            "focus-visible",
            "style.css",
            t + ": no ring of the site under focus, so the browser's own shows",
        ),
    )
}

examples ring_findings {
    case(
        "a:focus-visible { outline: 2px solid red; }",
        "<button type=\"button\">Run</button>",
    ) => [
             {
                 rule: "focus-visible",
                 at: "style.css",
                 what: "button: no ring of the site under focus, so the browser's own shows",
             },
         ];
    case(
        "a:focus-visible, button:focus-visible { outline: 2px solid red; }",
        "<button type=\"button\">Run</button><input type=\"text\" value=\"c-1\">",
    ) => [
             {
                 rule: "focus-visible",
                 at: "style.css",
                 what: "input: no ring of the site under focus, so the browser's own shows",
             },
         ];
    case(
        "button:focus-visible, input:focus-visible { outline: 2px solid red; }",
        "<button type=\"button\">Run</button><input type=\"text\" value=\"c-1\">",
    ) => [];
    case("a:focus-visible { outline: 2px solid red; }", "<a href=\"x.html\">X</a>") => [];
}

/// A colour laid over its ground at opacity `a`, channel by channel.
fn laid_over(top: List<Number>, ground: List<Number>, a: Number) -> List<Number> {
    map(range(3), |i| round(top[i] * a + ground[i] * (1 - a)))
}

/// The opacity the style sheet draws a state graph's edges at (`.sg-edge`), 1 when it sets none.
fn edge_opacity(css: String) -> Number {
    let o = css_values(css, [".sg-edge"], "opacity");
    if len(o) == 0 {
        1
    } else {
        default(parse_number(if startswith(o[0], ".") { "0" + o[0] } else { o[0] }), 1)
    }
}

/// What a state graph's edges break of the contrast of a mark (rule low-contrast, UXF-046): each
/// colour of a move (act_1 to act_4), laid over the graph's ground (surface) at the opacity the
/// style sheet draws edges at, against that ground, below `mark`, in both schemes.
fn edge_findings(css: String, theme: tutorial-design::Theme,
    mark: Number) -> List<tutorial-design::Finding> {
    let a = edge_opacity(css);
    flatten(
        map(
            ["light", "dark"],
            |s| map(
                filter(
                    ["act_1", "act_2", "act_3", "act_4"],
                    |t| contrast(laid_over(theme[s][t], theme[s].surface, a), theme[s].surface)
                        < mark,
                ),
                |t| finding(
                    "low-contrast",
                    "style.css",
                    ".sg-edge " + t + " at opacity " + str(a) + " on surface, " + s + ": "
                        + str(
                            contrast(
                                laid_over(theme[s][t], theme[s].surface, a),
                                theme[s].surface,
                            ),
                        )
                        + " < "
                        + str(mark),
                ),
            ),
        ),
    )
}

examples edge_findings {
    case(
        ".sg-edge { stroke-width: 1.7; }",
        {
            light: {
                surface: [255, 255, 255],
                act_1: [15, 157, 134],
                act_2: [124, 58, 237],
                act_3: [180, 83, 9],
                act_4: [37, 99, 235],
            },
            dark: {
                surface: [11, 26, 35],
                act_1: [45, 212, 191],
                act_2: [167, 139, 250],
                act_3: [251, 191, 36],
                act_4: [96, 165, 250],
            },
        },
        3,
    ) => [];
    case(
        ".sg-edge { fill: none; opacity: .8; }",
        {
            light: {
                surface: [255, 255, 255],
                act_1: [15, 157, 134],
                act_2: [124, 58, 237],
                act_3: [180, 83, 9],
                act_4: [37, 99, 235],
            },
            dark: {
                surface: [11, 26, 35],
                act_1: [45, 212, 191],
                act_2: [167, 139, 250],
                act_3: [251, 191, 36],
                act_4: [96, 165, 250],
            },
        },
        3,
    ) => [
             {
                 rule: "low-contrast",
                 at: "style.css",
                 what: ".sg-edge act_1 at opacity 0.8 on surface, light: 2.63 < 3",
             },
         ];
}

/// The width in CSS pixels that a state graph's canvas gives its drawing at 390 px, the narrowest
/// viewport the UI rounds gate (UXF-028: measured in R-03).
fn narrow_canvas() -> Number {
    316
}

/// What a state graph drawing `w` units wide breaks on a phone (graph_label_findings): its labels
/// are `label` units; `sheet` says whether the style sheet lets it shrink to its canvas (`shrinks`)
/// and whether a canvas that scrolls shows where it goes on (`cue`); its canvas's attributes are
/// `attrs`.
fn drawing_findings(p: String, attrs: String, w: Number, label: Number, sheet: CanvasSheet,
    least: Number) -> List<tutorial-design::Finding> {
    let wide = w > narrow_canvas();
    let shown = if sheet.shrinks && wide { label * narrow_canvas() / w } else { label };
    let scrolls = !sheet.shrinks && wide;
    (if shown < least {
        [
            finding(
                "graph-label",
                p,
                "the labels of a " + str(w) + "-unit drawing render at "
                    + str(round(shown * 100) / 100)
                    + " px in a "
                    + str(narrow_canvas())
                    + " px canvas",
            ),
        ]
    } else {
        []
    })
        + (if scrolls && !contains(attrs, "tabindex=\"0\"") {
            [
                finding(
                    "graph-label",
                    p,
                    "a " + str(w) + "-unit drawing scrolls in a canvas the keyboard cannot reach",
                ),
            ]
        } else {
            []
        })
        + (if scrolls && !sheet.cue {
            [
                finding(
                    "graph-label",
                    p,
                    "a " + str(w)
                        + "-unit drawing scrolls in a canvas with no cue where it goes on",
                ),
            ]
        } else {
            []
        })
}

/// What the state graphs of a drawn page break on a phone (rule graph-label, UXF-028), with the
/// style sheet `css`: labels that render under `least` CSS pixels, and a drawing that scrolls in a
/// canvas the keyboard cannot reach or that shows no cue. A drawing wider than narrow_canvas()
/// shrinks to it when the style sheet lets it (a `max-width` of `.sg-svg` other than `none`), and
/// its labels (the least `font-size` of `.sg-label` and `.sg-ticks text`, in the drawing's units;
/// 16 when none is in `px`) shrink with it. A drawing that does not shrink scrolls: its canvas
/// takes the keyboard's focus and shows shadows where it goes on (`background-attachment: local` on
/// `.sg-canvas`, as a code block does).
fn graph_label_findings(p: String, html: String, css: String,
    least: Number) -> List<tutorial-design::Finding> {
    let sizes = map(
        filter(
            map(
                css_values(css, [".sg-label", ".sg-ticks text"], "font-size"),
                |v| regex_captures(v, "([0-9]*\\.?[0-9]+)px"),
            ),
            |m| m != null,
        ),
        |m| parse_number(m[1]),
    );
    let sheet = {
        shrinks: any(css_values(css, [".sg-svg"], "max-width"), |v| v != "none"),
        cue: any(
            css_values(css, [".sg-canvas"], "background-attachment"),
            |v| startswith(v, "local"),
        ),
    };
    flatten(
        map(
            regex_find_all(
                html,
                "<div class=\"sg-canvas\"([^>]*)><svg class=\"sg-svg\" viewBox=\"0 0 ([0-9.]+) ",
            ),
            |m| drawing_findings(
                p,
                m[1],
                parse_number(m[2]),
                if len(sizes) == 0 { 16 } else { min(sizes) },
                sheet,
                least,
            ),
        ),
    )
}

examples graph_label_findings {
    case(
        "p.html",
        "<div class=\"sg-canvas\"><svg class=\"sg-svg\" viewBox=\"0 0 464 284\" width=\"464\">",
        ".sg-svg { max-width: 100%; height: auto; }\n.sg-ticks text { fill: red; font-size: \
            14px; }\n.sg-label { font-size: 14px; }",
        14,
    ) => [
             {
                 rule: "graph-label",
                 at: "p.html",
                 what: "the labels of a 464-unit drawing render at 9.53 px in a 316 px canvas",
             },
         ];
    case(
        "p.html",
        "<div class=\"sg-canvas\"><svg class=\"sg-svg\" viewBox=\"0 0 464 284\" width=\"464\">",
        ".sg-svg { max-width: none; }\n.sg-label { font-size: 14px; }",
        14,
    ) => [
             {
                 rule: "graph-label",
                 at: "p.html",
                 what: "a 464-unit drawing scrolls in a canvas the keyboard cannot reach",
             },
             {
                 rule: "graph-label",
                 at: "p.html",
                 what: "a 464-unit drawing scrolls in a canvas with no cue where it goes on",
             },
         ];
    case(
        "p.html",
        "<div class=\"sg-canvas\" tabindex=\"0\"><svg class=\"sg-svg\" viewBox=\"0 0 464 284\" \
            width=\"464\"><div class=\"sg-canvas\"><svg class=\"sg-svg\" viewBox=\"0 0 300 100\" \
            width=\"300\">",
        ".sg-canvas {\n  overflow-x: auto;\n  background-attachment: local, local, scroll, \
            scroll;\n}\n.sg-svg { max-width: none; }\n.sg-label { font-size: 14px; }",
        14,
    ) => [];
}
