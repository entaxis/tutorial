part tutorial;

// excerpt render
/// The files of the site: every page drawn by the component Doc, the style sheet from the theme and
/// the rules of each kind of block, the icon, the script of the bar on top with the search index it
/// reads, the runner's files when a page holds a runner, and the script of the Copy buttons when a
/// page holds a code block.
fn site_files(pages: List<tutorial-pages::Page>, nav: tutorial-pages::Nav,
    theme: tutorial-design::Theme, runtime: tutorial-runner::Runtime) -> Map<String, String> {
    from_entries(
        entries(from_entries(map(pages, |p| {key: p.path, value: Doc(p, nav)})))
            + [
                {
                    key: "style.css",
                    value: style_sheet(theme, [runner_css(), charts_css(), releases_css()]),
                },
                {key: "mark.svg", value: Icon(theme)},
            ]
            + [
                {key: "nav.js", value: nav_js()},
                {key: "search-index.js", value: search_index_js(pages)},
            ]
            + (if any(pages, |p| p.runners > 0) { entries(runner_files(runtime)) } else { [] })
            + (if any(pages, |p| p.codes > 0) { [{key: "copy.js", value: copy_js()}] } else { [] }),
    )
}
// end render
