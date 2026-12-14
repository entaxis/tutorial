part tutorial;

/// The same typed projection is used for validation and drawing.
fn valid_card(c: tutorial-pages::ChapterCard) -> Bool {
    eui_valid_chapter(chapter_view(c))
}

/// Validate links against composed chapter pages before rendering any drafts.
fn card_route_problems(pages: List<tutorial-pages::Page>,
    nav: tutorial-pages::Nav) -> List<String> {
    let routes = from_entries(
        map(filter(pages, |p| p.kind == "chapter"), |p| {key: p.id, value: p.path}),
    );
    filter(
        map(flatten(pluck(nav.parts, "chapters")), |c| eui_route_problem(c.id, c.href, routes)),
        |r| r != "",
    )
}

// excerpt render
/// The files of the site: every page drawn by the component Doc, the style sheet from the theme and
/// the rules of each kind of block, the icon, the script of the bar on top with the search index it
/// reads, the runner's files when a page holds a runner, and the script of the Copy buttons when a
/// page holds a code block.
fn site_files(edition: ReaderEdition, nav: tutorial-pages::Nav, theme: tutorial-design::Theme,
    runtime: tutorial-runner::Runtime) -> Map<String, String> {
    let pages = pluck(edition.pages, "page");
    from_entries(
        entries(
            from_entries(
                map(
                    edition.pages,
                    |view| {key: view.page.path, value: Doc(view.page, nav, view.root)},
                ),
            ),
        )
            + [
                {
                    key: "style.css",
                    value: style_sheet(
                        theme,
                        [runner_css(), charts_css(), releases_css(), page_styles(edition.layouts)]
                            + (if default(nav.original_cards, false) {
                                []
                            } else {
                                [eui_chapter_style()]
                            }),
                    ),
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
