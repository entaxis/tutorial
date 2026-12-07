part tutorial;

// excerpt render
/// The files of the site: every page drawn by the component Doc, the style sheet from the theme and
/// the rules of each kind of block, the icon, and the runner's files when a page holds a runner.
fn site_files(pages: List<Any>, nav: Any, theme: Any, runtime: Any) -> Any {
    from_entries(
        entries(from_entries(map(pages, |p| {key: p.path, value: Doc(p, nav)})))
            + [
                {
                    key: "style.css",
                    value: style_sheet(theme, [runner_css(), charts_css(), releases_css()]),
                },
                {key: "mark.svg", value: Icon(theme)},
            ]
            + (if any(pages, |p| p.runners > 0) { entries(runner_files(runtime)) } else { [] }),
    )
}
// end render
