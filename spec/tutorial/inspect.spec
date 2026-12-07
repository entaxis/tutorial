part tutorial;

/// Whether a link leaves the site: it names a scheme (`https:`, `mailto:`) or another host (`//`).
fn leaves_site(l: String) -> Bool {
    matches_regex(l, "(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//).*")
}

/// Whether a link of page `p` reaches a file of the drafts and, with a fragment, an element of that
/// id there. A link that leaves the site is not followed (rule external-link).
fn link_reaches(l: String, p: String, drafts: Any) -> Bool {
    let file = if startswith(l, "#") { p } else { split(l, "#")[0] };
    let frag = if contains(l, "#") { slice(l, index_of(l, "#") + 1, len(l)) } else { "" };
    leaves_site(l)
        || has(drafts, file) && (frag == "" || contains(drafts[file], "id=\"" + frag + "\""))
}

/// Whether a script element is a file of the drafts: it names a `src` the drafts hold.
fn script_is_site_file(attrs: String, drafts: Any) -> Bool {
    regex_captures(attrs, ".*src=\"([^\"]*)\".*") != null
        && has(drafts, regex_captures(attrs, ".*src=\"([^\"]*)\".*")[1])
}

/// What the links of a drawn page break: a link that reaches nothing, a link to another host.
fn link_findings(p: String, drafts: Any) -> List<Any> {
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
fn page_findings(p: String, drafts: Any) -> List<Any> {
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

// excerpt inspect
/// What inspecting the drafts finds: what each page breaks, a style sheet that loads from another
/// host, every pair of the theme below its least contrast: `text` for text, `mark` for any other
/// mark, and every font size of the style sheet that can set text under `size` CSS pixels.
fn inspect_findings(drafts: Any, theme: Any, text: Number, mark: Number,
    size: Number) -> List<Any> {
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
fn bar_findings(p: String, html: String) -> List<Any> {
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
fn layout_guards() -> List<Any> {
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
    ]
}

/// What a style sheet lacks of the layout guards.
fn layout_findings(css: String) -> List<Any> {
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
         ];
    case(
        "html { overflow-x: clip; }\n.code pre { background-attachment: local; }\n.side, .toc { \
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
fn copy_findings(p: String, html: String) -> List<Any> {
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
fn action_findings(p: String, html: String) -> List<Any> {
    let start = max(0, index_of(html, "<main id=\"content\" class=\"home\">"));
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
fn summary_findings(p: String, html: String, css: String) -> List<Any> {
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
fn home_findings(p: String, html: String, css: String) -> List<Any> {
    if contains(html, "<main id=\"content\" class=\"home\">") {
        action_findings(p, html) + summary_findings(p, html, css)
    } else {
        []
    }
}
