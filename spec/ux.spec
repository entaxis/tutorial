/// The UI rounds of the tutorial (ux/README.md): the check of the finding records in
/// `ux/findings/`. A closed S1 or S2 finding names the regression asset that fails before its fix
/// and passes after it; `task check` runs `Findings` over the records on every build.
package tutorial-ux;
use boundary, design-science;

/// The UI rounds of the tutorial and their records.
domain tutorial-ux-rounds within design-science::design-process;

/// The header of a finding record: its lines between the first line `---` and the next; none when
/// the record does not start with `---`.
fn ux_header(text: String) -> List<String> {
    if startswith(text, "---\n") {
        lines(split(slice(text, 4, len(text)), "\n---")[0])
    } else {
        []
    }
}

/// A field of a finding record's header: what follows `<key>:` on its line, trimmed, its quotes
/// taken off; null when the header has no such line.
fn ux_field(text: String, key: String) -> String? {
    let line = find(ux_header(text), |l| startswith(l, key + ":"));
    let value = if line == null { "" } else { trim(slice(line, len(key) + 1, len(line))) };
    if line == null {
        null
    } else if startswith(value, "\"") && endswith(value, "\"") && len(value) >= 2 {
        slice(value, 1, len(value) - 1)
    } else {
        value
    }
}

examples ux_field {
    case("---\nid: UXF-001\nstatus: closed (R-01)\n---\n# t\n", "status") => "closed (R-01)";
    case(
        "---\nregression_asset: \"rule code-focus\"\n---\n",
        "regression_asset",
    ) => "rule code-focus";
    case("---\nid: UXF-001\n---\nstatus: closed\n", "status") => null;
    case("# no header\nstatus: closed\n", "status") => null;
}

/// Whether a regression asset is named: a text that is not empty and not `none` (`none yet` and any
/// other `none ...` included).
fn ux_asset_named(asset: String?) -> Bool {
    let a = lower(trim(default(asset, "")));
    a != "" && a != "none" && !startswith(a, "none ")
}

examples ux_asset_named {
    case("rule hidden-focus") => true;
    case("none") => false;
    case("none yet") => false;
    case("") => false;
    case(null) => false;
}

/// What a finding record breaks: a header without `status` or `severity`, and a closed S1 or S2
/// finding whose `regression_asset` is missing, empty or none. Each problem a line naming the file.
fn ux_record_problems(file: String, text: String) -> List<String> {
    let status = ux_field(text, "status");
    let severity = ux_field(text, "severity");
    (if status == null { [file + ": no status"] } else { [] })
        + (if severity == null { [file + ": no severity"] } else { [] })
        + (if status != null && startswith(status, "closed")
            && (severity == "S1" || severity == "S2")
            && !ux_asset_named(ux_field(text, "regression_asset")) {
            [file + ": closed " + severity + " without a regression asset"]
        } else {
            []
        })
}

examples ux_record_problems {
    case(
        "UXF-001.md",
        "---\nseverity: S1\nstatus: closed (R-01)\nregression_asset: \"rule code-focus\"\n---\n",
    ) => [];
    case(
        "UXF-002.md",
        "---\nseverity: S2\nstatus: closed (R-02)\nregression_asset: none\n---\n",
    ) => ["UXF-002.md: closed S2 without a regression asset"];
    case(
        "UXF-003.md",
        "---\nseverity: S1\nstatus: closed\n---\n",
    ) => ["UXF-003.md: closed S1 without a regression asset"];
    case(
        "UXF-004.md",
        "---\nseverity: S2\nstatus: open\nregression_asset: \"none yet\"\n---\n",
    ) => [];
    case(
        "UXF-005.md",
        "---\nseverity: S3\nstatus: closed (R-02)\nregression_asset: none\n---\n",
    ) => [];
    case("UXF-006.md", "# no header\n") => ["UXF-006.md: no status", "UXF-006.md: no severity"];
}

/// The check of the finding records: every `.md` file of `dir` read, each held to
/// `ux_record_problems`. `task check` runs scenario check: `entaxis-systems run --system
/// tutorial-ux/Findings --scenario check --execute`, exit 1 when a record breaks the rule.
#[domain(tutorial-ux-rounds)]
system Findings {
    effects fs;

    params {
        /// The directory of the finding records.
        dir: String = "ux/findings";
    }

    state {
        /// The record files found, by name.
        files: List<String> = [];
        at: Int = 0;
        problems: List<String> = [];
    }

    /// The record files of the directory: its `.md` files, by name.
    operation list() answers { entries: Map<String, String>, found: Bool }
        via boundary::fs_list {
            path: params.dir,
            recursive: false,
        }
    {
        let entries = default(answer.entries, {});
        update {
            files: sorted(filter(keys(entries), |k| endswith(k, ".md") && entries[k] != "dir")),
            problems: state.problems
                + (if default(answer.found, true) { [] } else { ["no directory " + params.dir] }),
        }
    }

    /// Read the next record and hold it to the rule.
    operation read() answers { content: String, found: Bool }
        via boundary::fs_read {
            path: params.dir + "/" + state.files[state.at],
        }
    {
        require state.at < len(state.files) else all-read;
        update {
            at: state.at + 1,
            problems: state.problems + ux_record_problems(
                state.files[state.at],
                default(answer.content, ""),
            ),
        }
    }

    /// Every record of the directory holds to the rule.
    scenario check {
        step list();
        step read() until state.at >= len(state.files);
        expect {
            state.problems == [];
        }
    }

    /// A closed S2 record whose regression asset is none is refused, replayed from recorded
    /// answers; an open record without one and a closed one with one pass.
    scenario a-closed-record-without-asset-is-refused {
        step list() answers {
            entries: {"UXF-001.md": "a", "UXF-002.md": "b", "UXF-003.md": "c", notes: "dir"},
            found: true,
        };
        step read() answers {
            content: "---\nseverity: S1\nstatus: closed (R-01)\nregression_asset: \"rule \
                code-focus\"\n---\n",
            found: true,
        };
        step read() answers {
            content: "---\nseverity: S2\nstatus: closed (R-02)\nregression_asset: none\n---\n",
            found: true,
        };
        step read() answers {
            content: "---\nseverity: S2\nstatus: open\nregression_asset: \"none yet\"\n---\n",
            found: true,
        };
        expect {
            state.files == ["UXF-001.md", "UXF-002.md", "UXF-003.md"];
            state.problems == ["UXF-002.md: closed S2 without a regression asset"];
        }
    }

    confine {
        read_only: ["ux/findings"];
    }
}
