/// Entaxis UI chapter subset. The tutorial can build it with its own pinned distribution.
package entaxis-ui;

/// Ordered children refer to local IDs. Only the typed chapter definition supplies expressions.
struct UiNode {
    id: String,
    kind: String,
    role: String?,
    label: String?,
    text: String?,
    route: String?,
    argument: String?,
    children: List<String>?,
    layout: Map<String, String>?,
}

/// A component with a locally addressed root and ordered node table.
struct UiDefinition {
    schema: String,
    symbol: String,
    root: String,
    nodes: List<UiNode>,
}

/// One resolved text run with its presentation role.
struct UiRun {
    id: String,
    role: String,
    text: String,
}

/// Application route intent, independent of the web address.
struct UiRoute {
    route: String,
    id: String,
}

/// Resolved, keyed link with an ordered reading sequence.
struct ChapterView {
    instance: List<String>,
    role: String,
    name: String,
    content: List<UiRun>,
    destination: UiRoute,
    href: String,
    available: Bool,
}

/// The view is independent of the tutorial's site, records, URL scheme and list owner.
fn eui_chapter_definition() -> UiDefinition {
    {
        schema: "entaxis:ui/1",
        symbol: "ChapterLink",
        root: "open",
        nodes: [
            {
                id: "open",
                kind: "Link",
                label: "c.title",
                route: "chapter",
                argument: "c.id",
                children: ["body"],
            },
            {
                id: "body",
                kind: "Column",
                layout: {width: "fill", gap: "space.sm", padding: "space.lg"},
                children: ["number", "title", "lead", "minutes"],
            },
            {id: "number", kind: "Text", role: "label", text: "c.number"},
            {id: "title", kind: "Text", role: "title", text: "c.title"},
            {id: "lead", kind: "Text", role: "body", text: "c.lead"},
            {id: "minutes", kind: "Text", role: "secondary", text: "c.minutes"},
        ],
    }
}

/// Resolve a local ID in a checked definition.
fn eui_node(d: UiDefinition, id: String) -> UiNode {
    find(d.nodes, |n| n.id == id)
}

/// The tutorial accepts site-local chapter documents only. The table comes from the pages.
fn eui_route_problem(id: String, href: String, routes: Map<String, String>) -> String {
    if id == "" || !has(routes, id) {
        "unmapped-chapter"
    } else if routes[id] != href {
        "chapter-path-mismatch"
    } else if !matches_regex(href, "^[a-zA-Z0-9_-]+[.]html$") {
        "unsafe-chapter-path"
    } else {
        ""
    }
}

examples eui_route_problem {
    case("a", "a.html", {a: "a.html"}) => "";
    case("a", "a.html", {}) => "unmapped-chapter";
    case("a", "x.html", {a: "a.html"}) => "chapter-path-mismatch";
    case("a", "../a.html", {a: "../a.html"}) => "unsafe-chapter-path";
    case("a", "javascript:go()", {a: "javascript:go()"}) => "unsafe-chapter-path";
}

/// Every target checks the supplied projection at its boundary. The title link must have one
/// visible title with the same accessible name and a registered local document.
fn eui_valid_chapter(c: ChapterView) -> Bool {
    let id = c.destination.id;
    c.available && c.role == "link" && c.destination.route == "chapter" && id != ""
        && c.instance == ["chapters", id, "open"]
        && matches_regex(c.href, "^[a-zA-Z0-9_-]+[.]html$")
        && trim(c.name) != ""
        && pluck(c.content, "role") == ["label", "title", "body", "secondary"]
        && pluck(c.content, "id") == ["number", "title", "lead", "minutes"]
        && c.content[1].text == c.name
        && all(c.content, |r| len(r.text) <= 16384)
}

/// Project the checked chapter definition with its typed input. The site validates the supplied
/// href against its page table before accepting a build.
fn eui_chapter(id: String, number: String, title: String, lead: String, minutes: String,
    href: String) -> ChapterView {
    let d = eui_chapter_definition();
    let link = eui_node(d, d.root);
    let col = eui_node(d, link.children[0]);
    let scope = {c: {id: id, number: number, title: title, lead: lead, minutes: minutes}};
    let key = eval_expr(link.argument, scope);
    let name = eval_expr(link.label, scope);
    let valid = trim(name) != "" && key != "" && matches_regex(href, "^[a-zA-Z0-9_-]+[.]html$");
    {
        instance: ["chapters", key, link.id],
        role: lower(link.kind),
        name: name,
        content: map(col.children, |ref| eui_chapter_run(eui_node(d, ref), scope.c)),
        destination: {route: link.route, id: key},
        href: if valid { href } else { "" },
        available: valid,
    }
}

examples eui_chapter {
    case(
        "intro",
        "01",
        "Start here",
        "First steps",
        "4 min",
        "intro.html",
    ) => {
             instance: ["chapters", "intro", "open"],
             role: "link",
             name: "Start here",
             content: [
                 {id: "number", role: "label", text: "01"},
                 {id: "title", role: "title", text: "Start here"},
                 {id: "lead", role: "body", text: "First steps"},
                 {id: "minutes", role: "secondary", text: "4 min"},
             ],
             destination: {route: "chapter", id: "intro"},
             href: "intro.html",
             available: true,
         };
}

/// Resolve one text field from the chapter snapshot.
fn eui_chapter_run(node: UiNode, c: Map<String, String>) -> UiRun {
    {id: node.id, role: node.role, text: eval_expr(node.text, {c: c})}
}
