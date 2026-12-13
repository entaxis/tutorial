/// The scenario runner of the tutorial's pages: the interpreter of the language, built as
/// WebAssembly, runs in the reader's page. A page that holds a runner loads `runner/runner.js`; the
/// interpreter (`runner/module.js`, the module as base64) and the browser units (`runner/units.js`,
/// what `synthesize --target browser` wrote) load only when the reader asks for a run. The
/// interpreter takes the requests of a browser unit (format § 13.7, Browser view): `load` keeps
/// the unit's world, `placed` answers one scenario's row of the report the command line computed,
/// `steps` what each command of a scenario did, `session` the steps a reader takes. Everything is
/// read from files of the site, so the page also runs from the file system.
///
/// A ```` ```runner system=<placed system> ```` block of a text becomes a runner here
/// (runner_block); it is drawn by the component Runner (pages.spec), styled by runner.css, and run
/// by runner.js.
package tutorial-runner;
use tutorial-markdown;

/// The runtime of the runner: the commit of core its interpreter module was built from, the module
/// as base64 text, and the browser units by placed system.
struct Runtime {
    commit: String,
    module: String,
    units: Map<String, Unit>,
}

/// A browser unit as `synthesize --target browser` wrote it (format § 13.7, Browser view): the
/// members a runner reads; the others are the interpreter's, so it is open.
#[open(true)]
struct Unit {
    expected: UnitExpected,
    view: UnitView,
}

/// What the command line computed for a unit: the build that computed it and each scenario's row.
#[open(true)]
struct UnitExpected {
    by: UnitBuild,
    scenarios: List<UnitScenario>,
}

/// The build that computed a unit: its commit of core.
#[open(true)]
struct UnitBuild {
    commit: String,
}

/// A scenario's row as the command line computed it: its name and whether it passed.
#[open(true)]
struct UnitScenario {
    scenario: String,
    ok: Bool,
}

/// What a unit offers a page: its controls and the state it holds before the first step.
#[open(true)]
struct UnitView {
    controls: List<UnitControl>,
    held: UnitHeld,
}

/// A control of a unit: the operation it takes (`do`), its name and summary, and the input it
/// starts with, each value of the type its operation declares.
#[open(true)]
struct UnitControl {
    do: String,
    name: String?,
    summary: String?,
    input: Map<String, Any>?,
}

/// The steps a unit holds before a reader acts.
#[open(true)]
struct UnitHeld {
    steps: List<UnitStep>,
}

/// A step a unit holds: the state of each part, field by field, and the measures, each value of the
/// type its system declares.
#[open(true)]
struct UnitStep {
    parts: Map<String, Map<String, Any>>,
    measures: Map<String, Any>,
}

/// The words of a runner (tutorial_labels, its `runner`).
struct RunnerLabels {
    live: String,
    note: String,
    scenarios: String,
    run: String,
    idle: String,
    try: String,
    reset: String,
    measures: String,
    loading: String,
    ready: String,
    in_worker: String,
    on_page: String,
    passed: String,
    failed: String,
    confirmed: String,
    differs: String,
    accepted: String,
    refused: String,
    error: String,
    expect_pass: String,
    expect_fail: String,
}

/// A runner as a page draws it (component Runner): the placed system, its words (also as JSON, for
/// runner.js), its scenarios, its controls and the state it starts from, part by part, then the
/// measures.
struct RunnerBlock {
    kind: String,
    system: String,
    labels: RunnerLabels,
    labels_json: String,
    scenarios: List<ScenarioRow>,
    controls: List<Control>,
    parts: List<StatePart>,
}

/// A scenario of a runner: its name and what the command line gave.
struct ScenarioRow {
    name: String,
    expected: String,
}

/// A control of a runner: the step it takes, its summary and the fields of its input.
struct Control {
    name: String,
    summary: String,
    fields: List<ControlField>,
}

/// A field of a control's input: its name, its value as shown, and whether runner.js reads it back
/// as a text (`string`) or as JSON (`json`).
struct ControlField {
    name: String,
    value: String,
    kind: String,
}

/// A part of the placed system with its state as shown, or the measures.
struct StatePart {
    name: String,
    title: String,
    fields: List<StateValue>,
}

/// A value of the state a runner shows: its field and the value as shown.
struct StateValue {
    name: String,
    value: String,
}

/// A value of a unit's state as a page shows it: a text as it is, anything else as JSON. The value
/// is of the type its field declares, so any.
fn shown_value(v: Any) -> String {
    if type_of(v) == "string" { v } else { to_json(v) }
}

examples shown_value {
    case("c-1") => "c-1";
    case(3) => "3";
}

// excerpt runner-block
/// A runner block (a code block of the language `runner` naming `system=<placed system>`) as the
/// runner of that browser unit: its scenarios with what the command line gave, its controls with
/// their inputs, and the state it starts from (a RunnerBlock). A block naming no unit stays the
/// code block it is.
fn runner_block(b: tutorial-markdown::Block, runtime: Runtime,
    labels: RunnerLabels) -> tutorial-markdown::Drawn {
    let unit = default(runtime.units[default(b.attrs.system, "")], null);
    let held = if unit == null { null } else { last(unit.view.held.steps) };
    if unit == null {
        b
    } else {
        {
            kind: "runner",
            system: b.attrs.system,
            labels: labels,
            labels_json: to_json(labels),
            scenarios: map(
                unit.expected.scenarios,
                |s| {
                    name: s.scenario,
                    expected: if s.ok { labels.expect_pass } else { labels.expect_fail },
                },
            ),
            controls: map(
                unit.view.controls,
                |c| {
                    name: default(c.name, c.do),
                    summary: default(c.summary, ""),
                    fields: map(
                        keys(default(c.input, {})),
                        |k| {
                            name: k,
                            value: shown_value(c.input[k]),
                            kind: if type_of(c.input[k]) == "string" { "string" } else { "json" },
                        },
                    ),
                },
            ),
            parts: map(
                keys(held.parts),
                |p| {
                    name: p,
                    title: p,
                    fields: map(
                        keys(held.parts[p]),
                        |k| {name: k, value: shown_value(held.parts[p][k])},
                    ),
                },
            )
                + [
                    {
                        name: "measures",
                        title: labels.measures,
                        fields: map(
                            keys(held.measures),
                            |k| {name: k, value: shown_value(held.measures[k])},
                        ),
                    },
                ],
        }
    }
}

// end runner-block
/// The files a runner loads: its script, the browser units, and the interpreter as base64 text,
/// each a script that sets one value; a page from the file system can load a script, not fetch.
fn runner_files(runtime: Runtime) -> Map<String, String> {
    {
        "runner/runner.js": runner_js(),
        "runner/units.js": "self.ENTAXIS_UNITS = " + to_json(runtime.units) + ";\n",
        "runner/module.js": "self.ENTAXIS_MODULE = '" + trim(runtime.module) + "';\n",
    }
}

/// The script of a page that holds a runner (runner.js). The words it shows come from the runner's
/// `data-labels`; the units and the module from the two files beside it.
data-input runner_js {
    file: "runner.js";
}

/// The rules of the style sheet for a runner (runner.css).
data-input runner_css {
    file: "runner.css";
}
