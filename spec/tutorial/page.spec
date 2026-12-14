part tutorial;

/// The host's published page data and the ordered, platform-independent view that consumes it.
struct ReaderView {
    page: tutorial-pages::Page,
    root: entaxis-ui::PageNode,
}

/// One complete publication for both targets. No HTML, CSS or executable templates.
struct ReaderEdition {
    schema: String,
    layouts: List<entaxis-ui::PageLayout>,
    pages: List<ReaderView>,
}

/// One place to change page widths, side columns and wrapping. Frames give the inclusive upper
/// bound, tracks, gap, maximum width and inset in logical pixels at the default text size. The two
/// compact indexes take over when the right-hand outline is withheld.
fn tutorial_layouts() -> List<entaxis-ui::PageLayout> {
    [
        {name: "overview", variants: [frame(864, [0], 0, 1248, 20), frame(0, [0], 0, 1248, 32)]},
        {
            name: "introduction",
            variants: [frame(960, [0], 24, 0, 0), frame(0, [0, 528], 40, 0, 0)],
        },
        {
            name: "tiles",
            variants: [
                frame(736, [0], 16, 0, 0),
                frame(1088, [0, 0], 16, 0, 0),
                frame(0, [0, 0, 0], 16, 0, 0),
            ],
        },
        {name: "pair", variants: [frame(736, [0], 16, 0, 0), frame(0, [0, 0], 16, 0, 0)]},
        {
            name: "reading",
            variants: [
                frame(864, [-1, 0, -1], 0, 1376, 20),
                frame(1023, [-1, 0, -1], 52, 1376, 32),
                frame(1216, [288, 0, -1], 28, 1376, 32),
                frame(0, [264, 0, 216], 40, 1376, 32),
            ],
        },
        {name: "compact", variants: [frame(1216, [0], 0, 0, 0), frame(0, [-1], 0, 0, 0)]},
        {
            name: "neighbours",
            variants: [
                put(frame(864, [0], 16, 704, 0), "leading", true),
                put(frame(0, [0, 0], 16, 704, 0), "leading", true),
            ],
        },
    ]
}

/// A reusable hierarchy of ordered regions. Its role is semantic, its style a theme reference.
fn page_region(id: String, kind: String, role: String, style: String,
    children: List<entaxis-ui::PageNode>) -> entaxis-ui::PageNode {
    {id: id, kind: kind, role: role, style: style, children: children}
}

/// One resolved run. Targets escape ordinary text.
fn words_node(id: String, role: String, style: String, text: String) -> entaxis-ui::PageNode {
    {id: id, kind: "Text", role: role, style: style, text: text}
}

/// Rich text, examples and the search toolbar require registered host capabilities.
fn page_slot(id: String) -> entaxis-ui::PageNode {
    {id: id, kind: "Slot", slot: id}
}

/// A part title is the same on the overview and in the contents.
fn part_heading(p: tutorial-pages::NavPart) -> entaxis-ui::PageNode {
    let k = "part-" + p.number;
    page_region(
        k,
        "Row",
        "paragraph",
        "part-title",
        [
            words_node(k + "-number", "number", "part-no", p.number),
            words_node(k + "-title", "title", "", p.title),
        ],
    )
}

/// The part owns the list. The chapter definition owns the link inside its item.
fn part_grid(p: tutorial-pages::NavPart) -> entaxis-ui::PageNode {
    let k = "group-" + p.number;
    let items = map(
        p.chapters,
        |c| page_region(
            "item-" + c.id,
            "Column",
            "item",
            "",
            [{id: "card-" + c.id, kind: "Card", card: chapter_view(c)}],
        ),
    );
    page_region(
        k,
        "Column",
        "group",
        "part-cards",
        [
            part_heading(p),
            {
                id: k + "-cards",
                kind: "Grid",
                role: "list",
                style: "cards",
                layout: if len(items) == 2 { "pair" } else { "tiles" },
                children: items,
            },
        ],
    )
}

/// The introductory example is optional in the smaller books used by production tests.
fn introduction(p: tutorial-pages::Page, nav: tutorial-pages::Nav) -> entaxis-ui::PageNode {
    let copy = page_region(
        "welcome",
        "Column",
        "group",
        "hero-text",
        [
            words_node("title", "heading", "", p.title),
            page_region("summary", "Column", "paragraph", "tagline", [page_slot("lead")]),
            page_region(
                "start",
                "Column",
                "paragraph",
                "cta",
                [
                    {
                        id: "begin",
                        kind: "Link",
                        role: "primary",
                        style: "btn btn-primary",
                        text: nav.labels.start,
                        href: nav.first.href,
                    },
                ],
            ),
        ],
    );
    let example = if p.showcase == null {
        []
    } else {
        [
            page_region(
                "example",
                "Column",
                "group",
                "hero-code",
                [page_slot("showcase")]
                    + (if len(p.note) > 0 {
                        [
                            page_region(
                                "commentary",
                                "Column",
                                "paragraph",
                                "hero-note",
                                [page_slot("note")],
                            ),
                        ]
                    } else {
                        []
                    }),
            ),
        ]
    };
    {
        id: "introduction",
        kind: "Row",
        role: "section",
        style: "hero",
        layout: "introduction",
        children: [copy] + example,
    }
}

/// The entire start page, including its heading, example, ordered part grids and closing prose.
fn overview_view(p: tutorial-pages::Page, nav: tutorial-pages::Nav) -> entaxis-ui::PageNode {
    {
        id: "content",
        kind: "Column",
        role: "main",
        style: "home",
        layout: "overview",
        children: [
            introduction(p, nav),
            page_region(
                "chapters",
                "Column",
                "section",
                "parts",
                [words_node("parts-heading", "subheading", "parts-title", nav.labels.chapters)]
                    + map(nav.parts, |part| part_grid(part)),
            ),
            page_region("closing", "Column", "section", "home-prose prose", [page_slot("blocks")]),
        ],
    }
}

/// A table of contents entry always links to the ID composed from the source heading.
fn heading_link(prefix: String, t: tutorial-pages::TocEntry,
    style: String) -> entaxis-ui::PageNode {
    let k = prefix + t.id;
    page_region(
        k,
        "Column",
        "item",
        style,
        [{id: "jump-" + k, kind: "Link", role: "link", text: t.text, href: "#" + t.id}],
    )
}

/// The narrower chapter list includes direct section links under the current chapter.
fn reader_link(c: tutorial-pages::ChapterCard, p: tutorial-pages::Page) -> entaxis-ui::PageNode {
    let k = "entry-" + c.id;
    let sections = if c.id == p.id { filter(p.toc, |t| t.level <= 2) } else { [] };
    let link = {
        id: "open-" + c.id,
        kind: "Link",
        role: "navigation",
        href: c.href,
        label: c.title,
        current: c.id == p.id,
        children: [
            words_node("no-" + c.id, "number", "no", c.number),
            words_node("name-" + c.id, "title", "", c.title),
        ],
    };
    let nested = if len(sections) == 0 {
        []
    } else {
        [
            {
                id: "sections",
                kind: "Column",
                role: "list",
                style: "contents-sections",
                layout: "compact",
                children: map(sections, |t| heading_link("section-", t, "")),
            },
        ]
    };
    page_region(k, "Column", "item", "", [link] + nested)
}

/// A navigation landmark with one group per part and stable chapter keys.
fn chapter_navigation(p: tutorial-pages::Page, nav: tutorial-pages::Nav) -> entaxis-ui::PageNode {
    let groups = map(
        nav.parts,
        |part| page_region(
            "group-" + part.number,
            "Column",
            "group",
            "part",
            [
                part_heading(part),
                page_region(
                    "list-" + part.number,
                    "Column",
                    "list",
                    "",
                    map(part.chapters, |c| reader_link(c, p)),
                ),
            ],
        ),
    );
    {
        id: "contents",
        kind: "Column",
        role: "navigation",
        style: "contents",
        label: nav.labels.contents,
        children: groups,
    }
}

/// The section list uses the actual heading levels and labels.
fn outline_view(p: tutorial-pages::Page, label: String) -> List<entaxis-ui::PageNode> {
    if len(p.toc) == 0 {
        []
    } else {
        [
            {
                id: "headings",
                kind: "Column",
                role: "navigation",
                label: label,
                children: [
                    words_node("headings-title", "paragraph", "toc-title", label),
                    page_region(
                        "headings-list",
                        "Column",
                        "list",
                        "",
                        map(p.toc, |t| heading_link("toc-", t, "toc-l" + str(t.level))),
                    ),
                ],
            },
        ]
    }
}

/// Keep each direction and its destination together even when only one neighbour exists.
fn neighbour(k: String, role: String, label: String,
    link: tutorial-pages::Link?) -> List<entaxis-ui::PageNode> {
    if link == null {
        []
    } else {
        [
            {
                id: k,
                kind: "Link",
                role: role,
                style: "pager-" + k,
                href: link.href,
                label: label + " " + link.title,
                children: [
                    words_node(k + "-dir", "label", "pager-dir", label),
                    words_node(k + "-title", "title", "pager-title", link.title),
                ],
            },
        ]
    }
}

/// The chapter article and its navigation are siblings in the main reading column.
fn article_view(p: tutorial-pages::Page, labels: tutorial-outline::Labels) -> entaxis-ui::PageNode {
    let head = page_region(
        "heading",
        "Column",
        "header",
        "chapter-head",
        [
            words_node("kicker", "paragraph", "kicker", p.kicker),
            words_node("title", "heading", "", p.title),
            page_region(
                "meta",
                "Row",
                "paragraph",
                "meta",
                [
                    words_node("minutes", "secondary", "", p.minutes),
                    words_node("words", "secondary", "", p.words),
                ],
            ),
        ]
            + neighbour("forward", "next", labels.next, p.next),
    );
    let local = if len(p.toc) > 0 {
        [
            {
                id: "local",
                kind: "Slot",
                slot: "outline",
                label: labels.on_this_page,
                layout: "compact",
            },
        ]
    } else {
        []
    };
    let article = page_region(
        "article",
        "Column",
        "article",
        "prose",
        [head] + local + [page_slot("blocks")],
    );
    let onward = if p.next != null {
        neighbour("next", "next", labels.next, p.next)
    } else {
        neighbour("finish", "home", labels.finish, {href: "index.html", title: labels.overview})
    };
    let pager = {
        id: "neighbours",
        kind: "Grid",
        role: "navigation",
        style: "pager",
        layout: "neighbours",
        label: labels.pager,
        children: neighbour("prev", "previous", labels.previous, p.prev) + onward,
    };
    page_region("content", "Column", "main", "main", [article, pager])
}

// excerpt reading-view
/// The main reading layout. Breakpoint choices live in tutorial_layouts, never in the targets.
fn reading_view(p: tutorial-pages::Page, nav: tutorial-pages::Nav) -> entaxis-ui::PageNode {
    let labels = nav.labels;
    {
        id: "reading",
        kind: "Row",
        role: "group",
        style: "shell",
        layout: "reading",
        children: [
            {
                id: "rail",
                kind: "Column",
                role: "complementary",
                style: "side",
                label: labels.contents,
                children: [chapter_navigation(p, nav)],
            },
            article_view(p, labels),
            {
                id: "outline",
                kind: "Column",
                role: "complementary",
                style: "toc",
                label: labels.on_this_page,
                children: outline_view(p, labels.on_this_page),
            },
        ],
    }
}

// end reading-view
/// The footer carries the same provenance and destination on every target.
fn page_footer(p: tutorial-pages::Page, nav: tutorial-pages::Nav) -> entaxis-ui::PageNode {
    let source_line = page_region(
        "origin",
        "Row",
        "paragraph",
        "",
        [
            words_node("written", "body", "", nav.labels.written_in),
            words_node("source", "code", "", p.source),
            words_node("algorithm", "body", "", "sha256"),
            words_node("digest", "code", "", p.digest),
        ],
    );
    let production = page_region(
        "production",
        "Row",
        "paragraph",
        "",
        [
            words_node("produced", "body", "", nav.labels.produced_by),
            words_node("producer", "code", "", nav.site.producer),
            {
                id: "making",
                kind: "Link",
                role: "link",
                text: nav.making.title,
                href: nav.making.href,
            },
        ],
    );
    page_region(
        "footer",
        "Column",
        "footer",
        "foot",
        [page_region("credits", "Row", "group", "foot-in", [source_line, production])],
    )
}

/// The two bodies share the skip target, host toolbar and footer.
fn tutorial_page(p: tutorial-pages::Page, nav: tutorial-pages::Nav) -> entaxis-ui::PageNode {
    let body = if p.kind == "home" { overview_view(p, nav) } else { reading_view(p, nav) };
    page_region(
        "document",
        "Column",
        "document",
        "",
        [
            {
                id: "skip",
                kind: "Link",
                role: "skip",
                style: "skip",
                href: "#content",
                text: nav.labels.skip,
            },
            {
                id: "toolbar",
                kind: "Slot",
                slot: "toolbar",
                label: nav.site.name,
                text: nav.labels.find.hint,
                href: "index.html",
            },
            body,
            page_footer(p, nav),
        ],
    )
}

/// Snapshot once. The browser and the offline reader receive these exact bound trees.
fn reader_edition(pages: List<tutorial-pages::Page>, nav: tutorial-pages::Nav) -> ReaderEdition {
    {
        schema: "entaxis:pages/1",
        layouts: tutorial_layouts(),
        pages: map(pages, |p| {page: p, root: tutorial_page(p, nav)}),
    }
}

/// A missing capability or layout is a production refusal before writing any file.
fn supported_edition(book: ReaderEdition) -> Bool {
    let names = pluck(book.layouts, "name");
    book.schema == "entaxis:pages/1" && len(set(names)) == len(names)
        && all(book.layouts, |rule| valid_layout(rule))
        && all(
            book.pages,
            |view| valid_page(
                view.root,
                names,
                ["toolbar", "lead", "showcase", "note", "blocks", "outline"],
            ),
        )
}

/// The two Next links agree on a chapter. The book ends with one way back to the overview.
fn matching_next(view: ReaderView) -> Bool {
    let nodes = page_walk(view.root).nodes;
    let links = filter(nodes, |n| n.kind == "Link" && n.role == "next");
    let finish = filter(nodes, |n| n.kind == "Link" && n.id == "finish");
    let heading = find(nodes, |n| n.id == "heading");
    if view.page.next == null {
        len(links) == 0 && pluck(finish, "href") == ["index.html"]
    } else {
        len(finish) == 0 && len(links) == 2 && contains(pluck(heading.children, "id"), "forward")
            && all(
                links,
                |n| n.href == view.page.next.href && last(n.children).text == view.page.next.title,
            )
    }
}

/// Read tracks at the inclusive width boundaries independently of any renderer.
fn observed_tracks(name: String, width: Int) -> List<Int> {
    page_frame(find(tutorial_layouts(), |r| r.name == name), width).tracks
}

examples observed_tracks {
    case("reading", 375) => [-1, 0, -1];
    case("reading", 1023) => [-1, 0, -1];
    case("reading", 1024) => [288, 0, -1];
    case("reading", 1216) => [288, 0, -1];
    case("reading", 1217) => [264, 0, 216];
    case("compact", 1216) => [0];
    case("compact", 1217) => [-1];
    case("tiles", 736) => [0];
    case("tiles", 737) => [0, 0];
    case("tiles", 1088) => [0, 0];
    case("tiles", 1089) => [0, 0, 0];
    case("tiles", 1280) => [0, 0, 0];
    case("pair", 736) => [0];
    case("pair", 737) => [0, 0];
    case("pair", 1280) => [0, 0];
    case("introduction", 960) => [0];
    case("introduction", 961) => [0, 528];
    case("neighbours", 864) => [0];
    case("neighbours", 865) => [0, 0];
}
