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
}
// end inspect
