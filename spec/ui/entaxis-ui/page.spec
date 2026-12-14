part entaxis-ui;

/// A page projection contains resolved values. Only the application constructs these records.
/// Children are in reading order. An ID is unique within one page, independent of list order.
struct PageNode {
    id: String,
    kind: String,
    role: String?,
    style: String?,
    layout: String?,
    text: String?,
    label: String?,
    href: String?,
    current: Bool?,
    slot: String?,
    children: List<PageNode>?,
    card: ChapterView?,
}

/// Logical pixels at the default text size. Tracks are equal shares (0), fixed extents (>0), or
/// withheld children (-1). A lone -1 hides the region. A Grid repeats tracks. A Row with one track
/// wraps its children. Zero limit leaves the frame unbounded. Inset is per edge inside that limit.
/// Bounded regions are centered unless leading requests alignment with the reading edge.
struct PageVariant {
    max: Int,
    tracks: List<Int>,
    gap: Int,
    limit: Int,
    inset: Int,
    leading: Bool?,
}

/// The first inclusive upper bound that matches wins. The final zero bound is the default.
struct PageLayout {
    name: String,
    variants: List<PageVariant>,
}

/// Enumerate the levels of a finite value without allowing a truncated projection. A remaining
/// frontier is a depth error, never a partial render.
struct PageWalk {
    nodes: List<PageNode>,
    frontier: List<PageNode>,
}

/// One reusable breakpoint, independent of any target's units.
fn frame(upper: Int, tracks: List<Int>, gap: Int, limit: Int, inset: Int) -> PageVariant {
    {max: upper, tracks: tracks, gap: gap, limit: limit, inset: inset}
}

/// Resolve the same layout for an observation, a fixture or a host.
fn page_frame(layout: PageLayout, width: Int) -> PageVariant {
    find(layout.variants, |v| v.max == 0 || width <= v.max)
}

/// Reject ambiguous precedence, unsafe selector names and impossible tracks before emission.
fn valid_layout(rule: PageLayout) -> Bool {
    let vs = rule.variants;
    matches_regex(rule.name, "^[a-z][a-z0-9-]*$") && len(vs) > 0 && last(vs).max == 0
        && all(
            range(len(vs)),
            |i| i == len(vs) - 1 || vs[i].max > 0 && (i == 0 || vs[i - 1].max < vs[i].max),
        )
        && all(
            vs,
            |v| v.gap >= 0 && v.inset >= 0 && (v.limit == 0 || v.limit > 2 * v.inset)
                && len(v.tracks) > 0
                && all(v.tracks, |w| w >= -1)
                && (any(v.tracks, |w| w >= 0) || v.tracks == [-1]),
        )
}

examples valid_layout {
    case(
        {
            name: "tiles",
            variants: [
                {max: 864, tracks: [0], gap: 0, limit: 0, inset: 0},
                {max: 0, tracks: [0, 0], gap: 16, limit: 0, inset: 0},
            ],
        },
    ) => true;
    case(
        {
            name: "x",
            variants: [
                {max: 0, tracks: [0], gap: 0, limit: 0, inset: 0},
                {max: 300, tracks: [0], gap: 0, limit: 0, inset: 0},
            ],
        },
    ) => false;
    case({name: "x", variants: [{max: 0, tracks: [-1, -1], gap: 0, limit: 0, inset: 0}]}) => false;
}

/// The profile admits sixteen levels, including the root.
fn page_walk(root: PageNode) -> PageWalk {
    fold(
        range(16),
        {nodes: [], frontier: [root]},
        |a, i| {
            nodes: a.nodes + a.frontier,
            frontier: flatten(map(a.frontier, |n| default(n.children, []))),
        },
    )
}

/// A profile lists its host leaves explicitly. Links stay within the application.
fn supported_node(node: PageNode, layouts: List<String>, slots: List<String>) -> Bool {
    let kids = default(node.children, []);
    let kind = node.kind;
    node.id != "" && (default(node.layout, "") == "" || contains(layouts, node.layout))
        && (if contains(["Column", "Row", "Grid"], kind) {
            default(node.children, null) != null
        } else if kind == "Link" {
            matches_regex(default(node.href, ""), "^([a-zA-Z0-9_-]+[.]html|#[a-zA-Z0-9_-]+)$")
                && (if len(kids) == 0 {
                    trim(default(node.text, "")) != ""
                } else {
                    default(node.text, "") == "" && all(
                        kids,
                        |c| c.kind == "Text" && default(c.layout, "") == "",
                    )
                        && any(kids, |c| trim(default(c.text, "")) != "")
                })
        } else if kind == "Text" {
            len(kids) == 0 && default(node.text, null) != null
        } else if kind == "Slot" {
            len(kids) == 0 && contains(slots, node.slot)
                && (default(node.layout, "") == "" || node.slot == "outline")
        } else if kind == "Card" {
            len(kids) == 0 && default(node.layout, "") == "" && default(node.card, null) != null
                && eui_valid_chapter(node.card)
        } else {
            false
        })
}

/// Reject unsupported hosts, duplicate identities and unresolved layout references.
fn valid_page(root: PageNode, layouts: List<String>, slots: List<String>) -> Bool {
    let walk = page_walk(root);
    len(walk.frontier) == 0 && len(set(pluck(walk.nodes, "id"))) == len(walk.nodes)
        && all(walk.nodes, |node| supported_node(node, layouts, slots))
}

examples valid_page {
    case(
        {
            id: "x",
            kind: "Link",
            href: "a.html",
            text: "A",
            children: [{id: "y", kind: "Text", text: "B"}],
        },
        [],
        [],
    ) => false;
    case(
        {
            id: "x",
            kind: "Link",
            href: "a.html",
            children: [{id: "y", kind: "Link", href: "b.html", text: "Read"}],
        },
        [],
        [],
    ) => false;
    case(
        {
            id: "x",
            kind: "Column",
            children: [{id: "y", kind: "Text", text: "Read", layout: "aside"}],
        },
        ["aside"],
        [],
    ) => true;
    case(
        {
            id: "start",
            kind: "Row",
            layout: "pair",
            children: [{id: "greeting", kind: "Text", text: "A & B"}],
        },
        ["pair"],
        [],
    ) => true;
    case(
        {id: "start", kind: "Column", children: [{id: "start", kind: "Text", text: "B"}]},
        [],
        [],
    ) => false;
    case({id: "open", kind: "Link", text: "Read", href: "javascript:void(0)"}, [], []) => false;
    case({id: "one", kind: "Slot", slot: "unknown"}, [], ["blocks"]) => false;
    case({id: "one", kind: "Grid", layout: "missing", children: []}, [], []) => false;
    case({id: "one", kind: "Unknown"}, [], []) => false;
}
