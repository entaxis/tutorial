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

/// A value of a unit's state as a page shows it: a text as it is, anything else as JSON.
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
/// their inputs, and the state it starts from. A block naming no unit stays a code block.
fn runner_block(b: Any, runtime: Any, labels: Any) -> Any {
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
fn runner_files(runtime: Any) -> Any {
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
