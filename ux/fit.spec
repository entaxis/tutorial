/// Check the chapter grids against the search in Entaxis UI. The input is the published edition.
package tutorial-fit;
use entaxis-ui, entaxis-ui-fitting, entaxis-ui-page-check;

/// Keep the measured alternatives with the decision so a new chapter can be reviewed.
struct ChapterFit {
    accepted: Bool,
    search: entaxis-ui-fitting::FitReport,
}

/// Each part starts a new row. A pair fills its row even on a three-column screen.
fn chapter_fit(book: entaxis-ui-page-check::PageEdition) -> ChapterFit {
    let home = find(book.pages, |p| p.page.path == "index.html");
    let grids = filter(page_walk(home.root).nodes, |n| n.kind == "Grid" && n.role == "list");
    let tiles = find(book.layouts, |l| l.name == "tiles");
    let pair = find(book.layouts, |l| l.name == "pair");
    let groups = map(grids, |g| len(g.children));
    let gap = tiles.variants[0].gap;
    let result = eui_fit_climb({min_card: 320, gap: gap, groups: groups});
    {
        accepted: result.best.feasible && tiles == result.layout
            && sum(groups) == len(book.pages) - 1
            && pair.variants == [tiles.variants[0], frame(0, [0, 0], gap, 0, 0)]
            && all(grids, |g| g.layout == (if len(g.children) == 2 { "pair" } else { "tiles" })),
        search: result,
    }
}
