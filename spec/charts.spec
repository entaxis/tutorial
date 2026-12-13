/// The state graphs of the tutorial's pages: the reachable states of a system as the model checker
/// wrote them (entaxis:systems-mcgraph/1), kept as records (GraphRecord) and laid out as a drawing.
/// A ```` ```graph name=<record> <param>=<value> ```` block of a text becomes a drawing here
/// (graph_block); it is drawn by the component StateGraph (pages.spec) and styled by charts.css.
/// Every number a drawing shows is computed from its record; no page counts anything by hand.
package tutorial-charts;
use boundary, design-science, tutorial-markdown;

/// The records the drawings are made from, as the tutorial keeps them.
domain tutorial-records within design-science::design-process;

/// A state graph record (entaxis:systems-mcgraph/1, graph_record): the system and its graphs, one
/// for each set of params. The members a drawing reads; the others are the model checker's, so it
/// is open.
#[open(true)]
struct GraphDoc {
    format: String,
    system: String,
    graphs: List<Graph>,
}

/// The reachable states of a system built with its params: the states, each field's values and
/// which state holds which, the transitions as a flat list of triples of from, to and action, the
/// actions, the labels (where an invariant fails) and the verdict of each property. A param's value
/// and a field's are of the type the system declares, so any.
#[open(true)]
struct Graph {
    params: Map<String, Any>,
    states: GraphStates,
    fields: List<GraphField>,
    edges: List<Int>,
    actions: List<GraphAction>,
    labels: List<GraphLabel>,
    verdicts: List<GraphVerdict>,
}

/// The states of a graph: how many, the depth of each, and the start states.
#[open(true)]
struct GraphStates {
    count: Int,
    depth: List<Int>,
    init: List<Int>,
}

/// A field of the states: its name, its values, and the index of the value each state holds.
#[open(true)]
struct GraphField {
    name: String,
    values: List<Any>,
    of: List<Int>,
}

/// An action of a graph: the operation it takes.
#[open(true)]
struct GraphAction {
    do: String,
}

/// A label of a graph: an atom and the states it fails in or holds in.
#[open(true)]
struct GraphLabel {
    atom: String,
    fails_in: List<Int>?,
    holds_in: List<Int>?,
}

/// The verdict of a property: its name and formula, what it gave, what was expected and whether
/// that is what it gave; a path to a state where it breaks, and the actions of that path.
#[open(true)]
struct GraphVerdict {
    property: String,
    formula: String,
    verdict: String,
    expect: String,
    ok: Bool,
    path: List<Int>?,
    actions: List<Int>?,
}

/// The words of a state graph (tutorial_labels, its `graph`).
struct GraphLabels {
    figure: String,
    across: String,
    down: String,
    states: String,
    moves: String,
    start: String,
    broken: String,
    path: String,
    params: String,
    property: String,
    verdict: String,
    steps: String,
    as_expected: String,
    expected: String,
    play: String,
}

/// The grid of a drawing, in pixels: the centre of the first cell, the distance between two cells
/// across and down, the radius of a state's circle.
struct Grid {
    left: Int,
    top: Int,
    across: Int,
    down: Int,
    radius: Int,
}

/// A place in a drawing: a cell of its grid, or a point in pixels.
struct Point {
    x: Number,
    y: Number,
}

/// A transition of a graph: the states it goes from and to, and the index of its action.
struct Transition {
    from: Int,
    to: Int,
    action: Int,
}

/// What a drawing is made of (drawing_plan): its name, grid and axes, where each state is, the path
/// of its counterexample and its steps (`from>to`), the states that break an invariant, the start
/// states, the moves between two states and the actions they take, and its size.
struct Plan {
    name: String,
    grid: Grid,
    axes: List<GraphField>,
    at: List<Point>,
    path: List<Int>,
    steps: List<String>,
    bad: List<Int>,
    init: List<Int>,
    moves: List<Transition>,
    used: List<Int>,
    width: String,
    height: String,
}

/// A state graph as a page draws it (component StateGraph): the drawing's name, the system and its
/// params, its size, whether a state breaks an invariant and whether a path is lit, its states,
/// moves, arrow tips, key, ticks and axes, the counts, the verdicts and its words.
struct Drawing {
    kind: String,
    name: String,
    system: String,
    params: String,
    width: String,
    height: String,
    view: String,
    broken: Bool,
    walked: Bool,
    nodes: List<DrawnState>,
    edges: List<DrawnMove>,
    markers: List<ArrowTip>,
    legend: List<KeyEntry>,
    ticks: List<Tick>,
    axes: String,
    counts: String,
    verdicts: List<VerdictLine>,
    labels: GraphLabels,
}

/// A state drawn: its circle's centre, where its label stands, the label and its classes.
struct DrawnState {
    x: String,
    y: String,
    ty: String,
    label: String,
    cls: String,
}

/// A move drawn: its arc, its classes, its arrow tip, and for a step of the counterexample its
/// place in the path (`style`).
struct DrawnMove {
    d: String,
    cls: String,
    marker: String,
    style: String?,
}

/// An arrow tip of a drawing: its id and classes.
struct ArrowTip {
    id: String,
    cls: String,
}

/// An entry of a drawing's key: an action and its classes.
struct KeyEntry {
    name: String,
    cls: String,
}

/// A value of an axis written along the grid.
struct Tick {
    x: String,
    y: String,
    text: String,
}

/// The verdict of a property under a drawing: its formula, what it gave, a note of what was
/// expected, the classes, and the actions of its path.
struct VerdictLine {
    property: String,
    formula: String,
    verdict: String,
    vcls: String,
    note: String,
    cls: String,
    steps: String,
}

/// A coordinate as the drawing writes it: rounded to a whole pixel.
fn px(v: Number) -> String {
    str(round(v))
}

examples px {
    case(12.4) => "12";
    case(12.6) => "13";
    case(-3.5) => "-4";
}

/// The grid of a drawing, in pixels: the centre of the first cell, the distance between two cells
/// across and down, and the radius of a state's circle.
fn grid() -> Grid {
    {left: 64, top: 56, across: 112, down: 92, radius: 21}
}

/// The fields of a graph that take more than one value: the axes of its drawing.
fn graph_axes(g: Graph) -> List<GraphField> {
    filter(g.fields, |f| len(f.values) > 1)
}

/// Where state `i` of a graph is drawn, in cells: by its value of each axis (one axis: a row, two:
/// a grid), else by its depth and its place among the states of that depth.
fn state_cell(g: Graph, axes: List<GraphField>, i: Int) -> Point {
    if len(axes) == 1 {
        {x: axes[0].of[i], y: 0}
    } else if len(axes) == 2 {
        {x: axes[0].of[i], y: axes[1].of[i]}
    } else {
        {x: g.states.depth[i], y: count(range(i), |j| g.states.depth[j] == g.states.depth[i])}
    }
}

/// The transitions of a graph: its flat list of edges read as triples of from, to and action.
fn transitions(g: Graph) -> List<Transition> {
    map(
        range(floor(len(g.edges) / 3)),
        |k| {from: g.edges[3 * k], to: g.edges[3 * k + 1], action: g.edges[3 * k + 2]},
    )
}

examples transitions {
    case({edges: [0, 1, 0, 1, 0, 1]}) => [{from: 0, to: 1, action: 0}, {from: 1, to: 0, action: 1}];
}

/// The arc of a transition from (x1, y1) to (x2, y2) between circles of radius `r`: bent to the
/// right of its way, so the way there and the way back are two arcs.
fn arc_path(x1: Number, y1: Number, x2: Number, y2: Number, r: Number) -> String {
    let dx = x2 - x1;
    let dy = y2 - y1;
    let d = sqrt(dx * dx + dy * dy);
    let ux = dx / d;
    let uy = dy / d;
    let nx = 0 - uy;
    let ny = ux;
    "M" + px(x1 + ux * r + nx * 6) + " " + px(y1 + uy * r + ny * 6) + " Q"
        + px((x1 + x2) / 2 + nx * 16)
        + " "
        + px((y1 + y2) / 2 + ny * 16)
        + " "
        + px(x2 - ux * (r + 3) + nx * 6)
        + " "
        + px(y2 - uy * (r + 3) + ny * 6)
}

examples arc_path {
    case(0, 0, 100, 0, 20) => "M20 6 Q50 16 77 6";
    case(100, 0, 0, 0, 20) => "M80 -6 Q50 -16 23 -6";
}

/// The verdict of a graph that carries a path to a state where its property breaks: a
/// counterexample, or the witness of a break a property expects. Null when none does.
fn counterexample(g: Graph) -> GraphVerdict? {
    find(g.verdicts, |v| len(default(v.path, [])) > 0)
}

/// The graph a graph block names: of the record `name=<record>`, the graph built with the params
/// the block's other attributes give (none: the graph of no params). Null when there is none.
fn graph_named(attrs: Map<String, String>, graphs: Map<String, GraphDoc>) -> Graph? {
    let doc = default(graphs[default(attrs.name, "")], null);
    let want = filter(entries(attrs), |e| e.key != "name");
    if doc == null {
        null
    } else {
        find(
            doc.graphs,
            |g| len(keys(g.params)) == len(want) && all(
                want,
                |e| has(g.params, e.key) && str(g.params[e.key]) == e.value,
            ),
        )
    }
}

/// The words of a graph block's info string after `graph`, as written: `branch keep=0`.
fn graph_words(attrs: Map<String, String>) -> String {
    join_with(
        map(entries(attrs), |e| if e.key == "name" { e.value } else { e.key + "=" + e.value }),
        " ",
    )
}

// excerpt graph-block
/// A graph block (a code block of the language `graph` naming `name=<record>` and the params) as
/// the drawing of that state graph (a Drawing), named after the record and the params
/// (`branch-keep-0`); a block naming no graph stays the code block it is.
fn graph_block(b: tutorial-markdown::Block, graphs: Map<String, GraphDoc>,
    labels: GraphLabels) -> tutorial-markdown::Drawn {
    let g = graph_named(b.attrs, graphs);
    if g == null {
        b
    } else {
        graph_drawing(
            join_with(
                map(
                    entries(b.attrs),
                    |e| if e.key == "name" { e.value } else { e.key + "-" + e.value },
                ),
                "-",
            ),
            graphs[b.attrs.name].system,
            g,
            labels,
        )
    }
}

// end graph-block
// excerpt state-graph
/// A state graph laid out for a page: every state a circle at its cell (the start marked, a state
/// that breaks an invariant marked), every transition between two states an arc coloured by its
/// action (a step that stays in its state is not drawn), the steps of a counterexample marked, the
/// axes with their values, and the verdict of each property.
fn graph_drawing(name: String, system: String, g: Graph, labels: GraphLabels) -> Drawing {
    let d = drawing_plan(name, g);
    {
        kind: "graph",
        name: name,
        system: system,
        params: join_with(map(entries(g.params), |e| e.key + " = " + str(e.value)), ", "),
        width: d.width,
        height: d.height,
        view: "0 0 " + d.width + " " + d.height,
        broken: len(d.bad) > 0,
        walked: len(d.path) > 0,
        nodes: map(range(g.states.count), |i| drawn_state(d, i)),
        edges: map(d.moves, |e| drawn_move(d, e)),
        markers: arrow_tips(d),
        legend: map(
            range(len(d.used)),
            |k| {name: g.actions[d.used[k]].do, cls: "sg-k sg-a" + str(k)},
        ),
        ticks: axis_ticks(d),
        axes: join_with(
            map(
                range(len(d.axes)),
                |k| d.axes[k].name + " " + (if k == 0 { labels.across } else { labels.down }),
            ),
            " · ",
        ),
        counts: str(g.states.count) + " " + labels.states + ", " + str(len(d.moves)) + " "
            + labels.moves,
        verdicts: map(g.verdicts, |v| verdict_line(v, g, labels)),
        labels: labels,
    }
}

// end state-graph
/// What a drawing of graph `g` is made of: its axes, where each state is (in pixels, on the grid),
/// the path of its counterexample and its steps (`from>to`), the states that break an invariant,
/// the moves between two states and the actions they take, and the drawing's size.
fn drawing_plan(name: String, g: Graph) -> Plan {
    let s = grid();
    let axes = graph_axes(g);
    let cells = map(range(g.states.count), |i| state_cell(g, axes, i));
    let cex = counterexample(g);
    let path = if cex == null { [] } else { cex.path };
    let moves = filter(transitions(g), |e| e.from != e.to);
    {
        name: name,
        grid: s,
        axes: axes,
        at: map(cells, |c| {x: s.left + c.x * s.across, y: s.top + c.y * s.down}),
        path: path,
        steps: map(range(max(len(path) - 1, 0)), |k| str(path[k]) + ">" + str(path[k + 1])),
        bad: flatten(map(g.labels, |l| default(l.fails_in, []))),
        init: g.states.init,
        moves: moves,
        used: set(map(moves, |e| e.action)),
        width: px(s.left * 2 + max(map(cells, |c| c.x)) * s.across),
        height: px(s.top + max(map(cells, |c| c.y)) * s.down + 44),
    }
}

/// State `i` of a drawing: its circle, its label (its value of each axis, else its number) and its
/// marks: the start, a break of an invariant, a step of the counterexample.
fn drawn_state(d: Plan, i: Int) -> DrawnState {
    {
        x: px(d.at[i].x),
        y: px(d.at[i].y),
        ty: px(d.at[i].y + 5),
        label: if len(d.axes) == 0 {
            str(i)
        } else {
            join_with(map(d.axes, |a| str(a.values[a.of[i]])), ",")
        },
        cls: "sg-node" + (if contains(d.init, i) { " sg-init" } else { "" })
            + (if contains(d.bad, i) { " sg-bad" } else { "" })
            + (if contains(d.path, i) { " sg-on" } else { "" }),
    }
}

/// A move `e` of a drawing: its arc in the colour of its action, or lit as the `k`th step of the
/// counterexample.
fn drawn_move(d: Plan, e: Transition) -> DrawnMove {
    let step = str(e.from) + ">" + str(e.to);
    let tone = str(index_of(d.used, e.action));
    {
        d: arc_path(d.at[e.from].x, d.at[e.from].y, d.at[e.to].x, d.at[e.to].y, d.grid.radius),
        cls: "sg-edge sg-a" + tone + (if contains(d.steps, step) { " sg-on" } else { "" }),
        marker: if contains(d.steps, step) {
            "url(#sg-" + d.name + "-on)"
        } else {
            "url(#sg-" + d.name + "-" + tone + ")"
        },
        style: if contains(d.steps, step) { "--k: " + str(index_of(d.steps, step)) } else { null },
    }
}

/// The arrow tips of a drawing: one in the colour of each action, and one for the counterexample.
fn arrow_tips(d: Plan) -> List<ArrowTip> {
    map(range(len(d.used)), |k| {id: "sg-" + d.name + "-" + str(k), cls: "sg-tip sg-a" + str(k)})
        + (if len(d.path) > 0 {
            [{id: "sg-" + d.name + "-on", cls: "sg-tip sg-tip-on"}]
        } else {
            []
        })
}

/// The values of a grid's two axes, written along its top and its left side; none for a row or
/// layers.
fn axis_ticks(d: Plan) -> List<Tick> {
    if len(d.axes) != 2 {
        []
    } else {
        map(
            range(len(d.axes[0].values)),
            |v| {x: px(d.grid.left + v * d.grid.across), y: "22", text: str(d.axes[0].values[v])},
        )
            + map(
                range(len(d.axes[1].values)),
                |v| {
                    x: "18",
                    y: px(d.grid.top + v * d.grid.down + 5),
                    text: str(d.axes[1].values[v]),
                },
            )
    }
}

/// The verdict of a property under a drawing: its formula, what it gave and what was expected, and
/// the actions of its path.
fn verdict_line(v: GraphVerdict, g: Graph, labels: GraphLabels) -> VerdictLine {
    {
        property: v.property,
        formula: v.formula,
        verdict: v.verdict,
        vcls: "sg-v-" + v.verdict,
        note: if v.ok { labels.as_expected } else { labels.expected + " " + v.expect },
        cls: if v.ok { "sg-verdict sg-ok" } else { "sg-verdict sg-broken" },
        steps: if len(default(v.path, [])) > 0 {
            join_with(map(v.actions, |a| g.actions[a].do), " → ")
        } else {
            ""
        },
    }
}

/// A state graph record as the pages read it: the graphs in the order of their params (check-model
/// writes them in no fixed order), without the two fields that differ from run to run: when the
/// record was written, and the milliseconds in each graph's profile.
fn graph_record(raw: GraphDoc) -> GraphDoc {
    put(
        remove(raw, "written"),
        "graphs",
        sort_by(
            map(
                raw.graphs,
                |g| if has(g, "profile") { put(g, "profile", remove(g.profile, "ms")) } else { g },
            ),
            |g| to_json(g.params),
        ),
    )
}

examples graph_record {
    case(
        {
            format: "f",
            written: 7,
            graphs: [
                {params: {}, profile: {fields: [], ms: {keep: 1}}},
                {params: {keep: 0}, profile: {ms: {}}},
            ],
        },
    ) => {
             format: "f",
             graphs: [{params: {keep: 0}, profile: {}}, {params: {}, profile: {fields: []}}],
         };
}

/// The text of a record, from the text check-model wrote; nothing from nothing.
fn graph_record_text(raw: String) -> String {
    if trim(raw) == "" { "" } else { to_json(graph_record(parse_document(raw))) + "\n" }
}

/// Writes a state graph record from the file `check-model --graph` wrote, then removes that file.
/// `tutorial-tools/Graphs` holds one for each graph and runs it after the model checker; alone:
/// `entaxis-systems run --system tutorial-charts/GraphRecord --scenario record -p from=<the model
/// checker's file> -p to=<record> --execute`.
#[domain(tutorial-records)]
system GraphRecord {
    effects fs;

    params {
        /// The file check-model wrote.
        from: String = "build/graph.raw.json";
        /// The record to write.
        to: String = "build/graph.json";
    }

    state {
        raw: String = "";
        written: Bool = false;
        removed: Bool = false;
    }

    /// Read what check-model wrote; a file that is not there is refused.
    operation read() answers { content: String, found: Bool }
        via boundary::fs_read {
            path: params.from,
        }
    {
        require default(answer.found, true) else not-found;
        update {
            raw: default(answer.content, ""),
        }
    }

    /// Write the record.
    operation write() answers { ok: Bool }
        via boundary::fs_write {
            path: params.to,
            content: graph_record_text(state.raw),
        }
    {
        update {
            written: default(answer.ok, false),
        }
    }

    /// Remove the file check-model wrote.
    operation remove() answers { ok: Bool }
        via boundary::fs_delete {
            path: params.from,
        }
    {
        update {
            removed: default(answer.ok, false),
        }
    }

    scenario record {
        step read();
        step write();
        step remove();
    }

    confine {
        roots: ["build", "records/graphs"];
    }
}

/// The rules of the style sheet for a state graph (charts.css).
data-input charts_css {
    file: "charts.css";
}
