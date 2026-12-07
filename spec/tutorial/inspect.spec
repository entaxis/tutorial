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
/// host, and every pair of the theme below its least contrast: `text` for text, `mark` for any
/// other mark.
fn inspect_findings(drafts: Any, theme: Any, text: Number, mark: Number) -> List<Any> {
    flatten(map(filter(keys(drafts), |p| endswith(p, ".html")), |p| page_findings(p, drafts)))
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
}

// end inspect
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
         ];
}
