/// The tools that keep the tutorial's records current, each a system run by `entaxis-systems run
/// --execute`: the state graphs the pages draw (Graphs), what changed in a release (ReleaseRecord),
/// and the deployed shelf and library, their images and the sessions the pages show (ShelfDeploy,
/// LibraryDeploy). The installed programs they start, `entaxis-systems` and `docker`, are vendor
/// packages; what they read, write and ask over HTTP is here. Under `test` no call is made; the
/// scenarios whose steps carry recorded answers replay each tool offline.
package tutorial-tools;
layer world;
use design-science, boundary, boundary-http, http, tutorial-charts, entaxis-cli, docker;

/// Keeping the records the tutorial shows current with the things they record.
domain tutorial-upkeep within design-science::design-process;

/// The directory of a side of a release record: `b` the release, `a` the release before it.
fn rr_dir(side: String, dist: String, prev: String) -> String {
    if side == "a" { prev } else { dist }
}

/// Where an unpacked release keeps its packages: `systems/specs`, or `systems` in a release that
/// has no such directory (0.2.0).
fn rr_specs(dir: String, kind: String) -> String {
    if kind == "dir" { dir + "/systems/specs" } else { dir + "/systems" }
}

examples rr_specs {
    case("r", "dir") => "r/systems/specs";
    case("r", "") => "r/systems";
}

/// The package a file declares: the name of its first `package <name>;` line; empty when none.
fn rr_package(text: String) -> String {
    let line = find(lines(text), |l| regex_find(l, "^package [a-z0-9_-]*;") != null);
    if line == null { "" } else { regex_find(line, "^package ([a-z0-9_-]*);")[1] }
}

examples rr_package {
    case("/// A.\npackage a-b_1;\nuse c;\n") => "a-b_1";
    case("part kernel;\n") => "";
}

/// Package names once each, in the order of the records: dashes and underscores weigh nothing
/// first, as in the collation the first records were sorted by (`event-rules` after `eventing`).
fn rr_order(names: List<String>) -> List<String> {
    sort_by(set(names), |n| [replace(replace(n, "-", ""), "_", ""), n])
}

examples rr_order {
    case(
        ["repo-rules", "event-rules", "eventing", "a", "reporting", "a"],
    ) => ["a", "eventing", "event-rules", "reporting", "repo-rules"];
}

/// The file of a package on one side, null when that side has none.
fn rr_file(index: List<Any>, side: String, name: String) -> Any {
    find(index, |e| e.side == side && e.name == name)
}

/// The pairs a record compares, one per package name in order: its root (the release's, else the
/// one before), the file on each side, and a stub of the name in `none` where a side has none.
fn rr_pairs(index: List<Any>, none: String) -> List<Any> {
    map(
        rr_order(filter(pluck(index, "name"), |n| n != "")),
        |n| {
            name: n,
            root: default(rr_file(index, "b", n), rr_file(index, "a", n)).root,
            a: if rr_file(index, "a", n) == null {
                none + "/" + n + ".spec"
            } else {
                rr_file(index, "a", n).path
            },
            b: if rr_file(index, "b", n) == null {
                none + "/" + n + ".spec"
            } else {
                rr_file(index, "b", n).path
            },
            stub: rr_file(index, "a", n) == null || rr_file(index, "b", n) == null,
        },
    )
}

examples rr_pairs {
    case(
        [
            {name: "y", side: "b", root: "std", path: "B/std/y.spec"},
            {name: "x", side: "b", root: "std", path: "B/std/x.spec"},
            {name: "x", side: "a", root: "pillars", path: "A/pillars/x.spec"},
        ],
        "w/none",
    ) => [
             {name: "x", root: "std", a: "A/pillars/x.spec", b: "B/std/x.spec", stub: false},
             {name: "y", root: "std", a: "w/none/y.spec", b: "B/std/y.spec", stub: true},
         ];
}

/// A difference as the record keeps it: each operand named after its side, `a/` the release before,
/// `b/` the release, `none/` a stub, in place of the directory it was given.
fn rr_operands(text: String, specs: Map<String>, none: String) -> String {
    fold(
        [["none", none], ["a", default(specs.a, "")], ["b", default(specs.b, "")]],
        text,
        |t, s| if s[1] == "" {
            t
        } else {
            replace(t, "\"operand\": \"" + s[1] + "/", "\"operand\": \"" + s[0] + "/")
        },
    )
}

examples rr_operands {
    case(
        "{\"a\": {\"operand\": \"A/s/std/x.spec\"}, \"b\": {\"operand\": \"w/none/x.spec\"}}",
        {a: "A/s", b: "B/s"},
        "w/none",
    ) => "{\"a\": {\"operand\": \"a/std/x.spec\"}, \"b\": {\"operand\": \"none/x.spec\"}}";
}

/// The day a commit was written, `YYYY-MM-DD` in UTC; empty when its time is not known.
fn rr_date(at: Int) -> String {
    if at > 0 { slice(local_iso(at, "UTC"), 0, 10) } else { "" }
}

examples rr_date {
    case(1796567079) => "2026-12-06";
    case(0) => "";
}

/// A text as a JSON value, null when empty.
fn rr_json_or_null(text: String) -> String {
    if text == "" { "null" } else { to_json(text) }
}

/// The record of a release: its version, the release before (null for the first), the day of its
/// commit, the tool that compared, the release's own `release.json`, and for each package its root
/// and its difference as `diff --json` printed it.
fn rr_record(version: String, previous: String, date: String, tool: String, release: String,
    pairs: List<Any>, diffs: List<String>) -> String {
    "{\n\"version\": " + to_json(version) + ",\n\"previous\": " + rr_json_or_null(previous)
        + ",\n\"date\": "
        + rr_json_or_null(date)
        + ",\n\"tool\": "
        + to_json(tool)
        + ",\n\"release\": "
        + release
        + ",\n\"packages\": [\n"
        + join_with(
            map(
                range(len(pairs)),
                |i| "{\"package\": " + to_json(pairs[i].name) + ", \"root\": "
                    + to_json(pairs[i].root)
                    + ", \"diff\": "
                    + diffs[i]
                    + "}",
            ),
            ",\n",
        )
        + "\n]\n}\n"
}

/// Seconds since 1970 to the millisecond, as `docker logs --since` reads an instant.
fn ss_since(ms: Int) -> String {
    str(floor(ms / 1000)) + "." + slice(str(mod(ms, 1000) + 1000), 1, 4)
}

examples ss_since {
    case(1796659870046) => "1796659870.046";
    case(0) => "0.000";
}

/// An answer as `curl --write-out` shows it after the body: the status in brackets, 000 when no
/// answer came.
fn ss_answer(content: String, status: Int) -> String {
    content + " (" + (if status == 0 { "000" } else { str(status) }) + ")"
}

examples ss_answer {
    case("null", 201) => "null (201)";
    case("", 0) => " (000)";
}

/// The two lines a page of the desk shows, and its status.
fn ls_page(content: String, status: Int) -> String {
    default(regex_find(content, "Checked out: [0-9]*"), [""])[0] + " · "
        + ss_answer(default(regex_find(content, "Left on the shelf: [0-9]*"), [""])[0], status)
}

examples ls_page {
    case(
        "<p>Checked out: 2</p><p>Left on the shelf: 1</p>",
        200,
    ) => "Checked out: 2 · Left on the shelf: 1 (200)";
}

/// A failed exchange as a line of the failures.
fn ss_failure(what: String, failure: String) -> List<String> {
    if failure == "" { [] } else { [what + ": " + failure] }
}

/// The state graphs the pages draw: `check-model --graph` of `library/Shelf` and `library/Branch`,
/// then the record of each written by GraphRecord (its graphs in the order of their params, without
/// what differs from run to run) and the model checker's file removed. `task graphs` writes them
/// into records/graphs; `task check` into build/graphs-check, and compares.
#[domain(tutorial-upkeep)]
system Graphs {
    params {
        /// The directory of the records.
        out: String = "records/graphs";
        /// The directory of the release's binaries.
        bin: String = "";
    }

    part cli: entaxis-cli::EntaxisSystems { bin: params.bin };

    part shelf: tutorial-charts::GraphRecord {
        from: params.out + "/shelf.raw.json",
        to: params.out + "/shelf.json",
    };

    part branch: tutorial-charts::GraphRecord {
        from: params.out + "/branch.raw.json",
        to: params.out + "/branch.json",
    };

    /// Both graphs written.
    scenario write {
        step cli.check-model(
            world: [],
            system: "library/Shelf",
            graph: parts.shelf.params.from,
        );
        step shelf.read();
        step shelf.write();
        step shelf.remove();
        step cli.check-model(
            world: [],
            system: "library/Branch",
            graph: parts.branch.params.from,
        );
        step branch.read();
        step branch.write();
        step branch.remove();
        expect {
            parts.cli.failures == [];
        }
    }

    /// A model check that fails is kept with its error.
    scenario a-failed-model-check-is-kept {
        step cli.check-model(
            world: [],
            system: "library/Shelf",
            exit: 1,
            stdout: "",
            stderr: "property p: expected holds\n",
            graph: parts.shelf.params.from,
        );
        expect {
            parts.cli.failures == [
                "check-model library/Shelf: exit 1: property p: expected holds",
            ];
            parts.cli.graphs == [];
        }
    }

    /// What the model checker wrote is read back and becomes the record, replayed from recorded
    /// answers.
    scenario a-graph-is-recorded {
        step cli.check-model(
            world: [],
            system: "library/Shelf",
            exit: 0,
            stdout: "",
            stderr: "",
            graph: parts.shelf.params.from,
        );
        step shelf.read(
            content: "{\"written\": 9, \"graphs\": [{\"params\": {\"keep\": 1}, \"profile\": \
                {\"ms\": 3}}, {\"params\": {\"keep\": 0}}]}",
            found: true,
        );
        step shelf.write(ok: true);
        step shelf.remove(ok: true);
        expect {
            parts.cli.graphs == ["records/graphs/shelf.raw.json"];
            graph_record_text(parts.shelf.raw)
                == "{\"graphs\":[{\"params\":{\"keep\":0}},{\"params\":{\"keep\":1},\"profile\"\
                    :{}}]}\n";
            parts.shelf.written && parts.shelf.removed;
        }
    }
}

/// The files of a release record: what the release and the one before say of themselves, where each
/// keeps its packages, the package each file declares, the pairs to compare, the stubs a pair
/// needs, and the record. Both releases are read where they are unpacked: the environment names
/// them (`TUTORIAL_RELEASE`, `TUTORIAL_RELEASE_BEFORE`) as the roots it may read.
#[domain(tutorial-upkeep)]
system ReleaseFiles {
    effects fs;

    params {
        /// The unpacked release.
        dist: String = "";
        /// The unpacked release before it; empty for the first.
        prev: String = "";
        /// The directory of the records.
        out: String = "records/releases";
        /// The directory of the stubs and of the runs of the differences.
        work: String = "build/release-record";
    }

    state {
        version: String = "";
        previous: String = "";
        /// The release's commit, of the repository the release is built from.
        commit: String = "";
        /// The release's `release.json` as written.
        release: String = "";
        /// Where each side keeps its packages.
        specs: Map<String> = {};
        /// The package files found, to read.
        files: List<Any> = [];
        at: Int = 0;
        /// Each file with the package it declares.
        index: List<Any> = [];
        pairs: List<Any> = [];
        stubs: List<String> = [];
        stubbed: Int = 0;
        record: String = "";
        written: String = "";
        failures: List<String> = [];
    }

    /// Read what a release says of itself: of the release its version, commit and text, of the
    /// release before its version.
    operation read-release(side: String) answers { content: String, found: Bool }
        via boundary::fs_read {
            path: rr_dir(side, params.dist, params.prev) + "/release.json",
        }
    {
        let text = default(answer.content, "");
        let doc = if trim(text) == "" { {} } else { parse_document(text) };
        update {
            commit: if side == "b" { default(doc["release"], "") } else { state.commit },
            failures: state.failures
                + (if default(answer.found, true) {
                    []
                } else {
                    ["no release.json in " + rr_dir(side, params.dist, params.prev)]
                }),
            previous: if side == "a" { default(doc["version"], "") } else { state.previous },
            release: if side == "b" { trim(text) } else { state.release },
            version: if side == "b" { default(doc["version"], "") } else { state.version },
        }
    }

    /// Where a release keeps its packages.
    operation find-specs(side: String) answers { found: Bool, kind: String, size: Int }
        via boundary::fs_stat {
            path: rr_dir(side, params.dist, params.prev) + "/systems/specs",
        }
    {
        update {
            specs: put(
                state.specs,
                side,
                rr_specs(rr_dir(side, params.dist, params.prev), default(answer.kind, "dir")),
            ),
        }
    }

    /// The package files of one root of a release, all levels down; none when it has no such root.
    operation list(side: String, root: String) answers { entries: Map<String>, found: Bool }
        via boundary::fs_list {
            path: state.specs[side] + "/" + root,
            recursive: true,
        }
    {
        update {
            files: state.files + map(
                sorted(filter(keys(default(answer.entries, {})), |k| endswith(k, ".spec"))),
                |k| {side: side, root: root, path: state.specs[side] + "/" + root + "/" + k},
            ),
        }
    }

    /// Read the package the next file declares.
    operation read-head() answers { content: String, found: Bool }
        via boundary::fs_read {
            path: state.files[state.at].path,
        }
    {
        require state.at < len(state.files) else all-read;
        update {
            at: state.at + 1,
            index: state.index + [
                {
                    name: rr_package(default(answer.content, "")),
                    side: state.files[state.at].side,
                    root: state.files[state.at].root,
                    path: state.files[state.at].path,
                },
            ],
        }
    }

    /// Pair the files by package.
    operation plan() {
        let pairs = rr_pairs(state.index, params.work + "/none");
        update {
            pairs: pairs,
            stubs: pluck(filter(pairs, |p| p.stub), "name"),
        }
    }

    /// Write the stub of the next package one side lacks: a package of that name and nothing else.
    operation stub() answers { ok: Bool }
        via boundary::fs_write {
            path: params.work + "/none/" + state.stubs[state.stubbed] + ".spec",
            content: "package " + state.stubs[state.stubbed] + ";\n",
        }
    {
        require state.stubbed < len(state.stubs) else all-written;
        update {
            stubbed: state.stubbed + 1,
        }
    }

    /// Put the record together from the tool's words, the time of the release's commit and the
    /// differences, in the order of the pairs.
    operation compose(tool: String, time: Int, diffs: List<String>) {
        require len(diffs) == len(state.pairs) else differences-missing;
        update {
            record: rr_record(
                state.version,
                state.previous,
                rr_date(time),
                tool,
                state.release,
                state.pairs,
                map(diffs, |d| rr_operands(d, state.specs, params.work + "/none")),
            ),
        }
    }

    /// Write the record, `<version>.json`.
    operation write() answers { ok: Bool }
        via boundary::fs_write {
            path: params.out + "/" + state.version + ".json",
            content: state.record,
        }
    {
        update {
            failures: state.failures
                + (if default(answer.ok, true) {
                    []
                } else {
                    ["cannot write " + params.out + "/" + state.version + ".json"]
                }),
            written: params.out + "/" + state.version + ".json",
        }
    }

    confine {
        roots: ["build", "records/releases"];
        homes: [{env: "TUTORIAL_RELEASE"}, {env: "TUTORIAL_RELEASE_BEFORE"}];
    }
}

/// What changed in a release of entaxis: the semantic difference (`diff --json`) of every package
/// of its `pillars` and `std`, found at every level and paired by package name, with the package of
/// the release before, computed by the release's own binary; the first release is compared with
/// nothing, so every package is added. Writes `<out>/<version>.json`. `task release` runs scenario
/// record: `entaxis-systems run --system tutorial-tools/ReleaseRecord --scenario record -p
/// dist=<unpacked release> -p prev=<unpacked release before it> --execute`, the two directories
/// also named by the environment (ReleaseFiles).
#[domain(tutorial-upkeep)]
system ReleaseRecord {
    params {
        /// The unpacked release.
        dist: String = "";
        /// The unpacked release before it; empty for the first.
        prev: String = "";
        /// The repository the release's commit is in; empty: two levels above the release.
        repo: String = "";
        /// The directory of the records.
        out: String = "records/releases";
        /// The directory of the stubs and of the runs of the differences.
        work: String = "build/release-record";
        /// How many differences run at once; 0: as many as there are processors.
        at_once: Int = 1;
    }

    part files: ReleaseFiles {
        dist: params.dist,
        prev: params.prev,
        out: params.out,
        work: params.work,
    };

    part cli: entaxis-cli::EntaxisSystems { bin: params.dist + "/bin" };

    /// The record of the release `dist`.
    scenario record {
        step files.read-release(side: "b");
        step files.read-release(side: "a") when params.prev != "";
        step files.find-specs(side: "b");
        step files.find-specs(side: "a") when params.prev != "";
        step files.list(side: "b", root: "pillars");
        step files.list(side: "b", root: "std");
        step files.list(side: "a", root: "pillars") when params.prev != "";
        step files.list(side: "a", root: "std") when params.prev != "";
        step files.read-head() until parts.files.at >= len(parts.files.files);
        step files.plan();
        step files.stub() until parts.files.stubbed >= len(parts.files.stubs);
        step cli.diff-all(
            pairs: parts.files.pairs,
            world: [parts.files.specs.b + "/pillars", parts.files.specs.b + "/std"],
            home: params.work + "/run",
            at_once: params.at_once,
        ) when len(parts.files.pairs) > 0;
        step cli.version();
        step cli.commit-time(
            repo: if params.repo == "" { params.dist + "/../.." } else { params.repo },
            commit: parts.files.commit,
        );
        step files.compose(
            tool: parts.cli.version,
            time: parts.cli.commit_time,
            diffs: parts.cli.diffs,
        );
        step files.write() when parts.cli.failures == [] && parts.files.failures == [];
        expect {
            parts.cli.failures == [];
            parts.files.failures == [];
        }
    }

    /// A release of two packages against the one before, which had one of them in another root,
    /// replayed from recorded answers: the stub stands in for the package it lacked, each operand
    /// is named after its side, and the tool's words are a JSON string.
    scenario a-release-is-recorded {
        given { params: {dist: "r91", prev: "r90"} }
        step files.read-release(
            side: "b",
            content: "{\"version\":\"9.1.0\",\"release\":\"c91\"}\n",
            found: true,
        );
        step files.read-release(
            side: "a",
            content: "{\"version\":\"9.0.0\",\"release\":\"c90\"}\n",
            found: true,
        );
        step files.find-specs(side: "b", found: true, kind: "dir", size: 0);
        step files.find-specs(side: "a", found: false, kind: "", size: 0);
        step files.list(
            side: "b",
            root: "pillars",
            entries: {"x.spec": "sha256:1"},
            found: true,
        );
        step files.list(
            side: "b",
            root: "std",
            entries: {"k/y.spec": "sha256:2", "k/y.json": "sha256:3"},
            found: true,
        );
        step files.list(side: "a", root: "pillars", entries: {}, found: false);
        step files.list(
            side: "a",
            root: "std",
            entries: {"x.spec": "sha256:4"},
            found: true,
        );
        step files.read-head(content: "/// X.\npackage x;\n", found: true);
        step files.read-head(content: "package y;\nuse x;\n", found: true);
        step files.read-head(content: "package x;\n", found: true);
        step files.plan();
        step files.stub(ok: true);
        step cli.diff-all(
            results: [
                {
                    exit: 0,
                    stdout: "{\n  \"a\": {\"operand\": \"r90/systems/std/x.spec\"},\n  \"b\": \
                        {\"operand\": \"r91/systems/specs/pillars/x.spec\"}\n}\n",
                    stderr: "",
                },
                {
                    exit: 0,
                    stdout: "{\n  \"a\": {\"operand\": \"build/release-record/none/y.spec\"},\
                        \n  \"b\": {\"operand\": \"r91/systems/specs/std/k/y.spec\"}\n}\n",
                    stderr: "",
                },
            ],
            pairs: parts.files.pairs,
            world: [parts.files.specs.b + "/pillars", parts.files.specs.b + "/std"],
            home: params.work + "/run",
            at_once: params.at_once,
        );
        step cli.version(exit: 0, stdout: "entaxis-systems 9.1.0 (\"c91\")\n", stderr: "");
        step cli.commit-time(
            exit: 0,
            stdout: "1796567079\n",
            stderr: "",
            repo: params.dist + "/../..",
            commit: parts.files.commit,
        );
        step files.compose(
            tool: parts.cli.version,
            time: parts.cli.commit_time,
            diffs: parts.cli.diffs,
        );
        step files.write(ok: true);
        expect {
            parts.files.stubs == ["y"];
            parts.files.written == "records/releases/9.1.0.json";
            parts.files.record
                == "{\n\"version\": \"9.1.0\",\n\"previous\": \"9.0.0\",\n\"date\": \
                    \"2026-12-06\",\n\"tool\": \"entaxis-systems 9.1.0 \
                    (\\\"c91\\\")\",\n\"release\": \
                    {\"version\":\"9.1.0\",\"release\":\"c91\"},\n\"packages\": [\n{\"package\": \
                    \"x\", \"root\": \"pillars\", \"diff\": {\n  \"a\": {\"operand\": \
                    \"a/std/x.spec\"},\n  \"b\": {\"operand\": \
                    \"b/pillars/x.spec\"}\n}\n},\n{\"package\": \"y\", \"root\": \"std\", \
                    \"diff\": {\n  \"a\": {\"operand\": \"none/y.spec\"},\n  \"b\": \
                    {\"operand\": \"b/std/k/y.spec\"}\n}\n}\n]\n}\n";
        }
    }
}

/// The session with the shelf's container, as a reader would have it: the digest of the package the
/// image holds, each command a reader types and what it answers, and the container's log.
#[domain(tutorial-upkeep)]
system ShelfSession {
    effects fs, network, clock;

    params {
        /// The record to write.
        out: String = "records/deploy/shelf-session.txt";
    }

    state {
        record: String = "";
        url: String = "";
        /// The instant the next log is read from.
        since: String = "";
        written: Bool = false;
        failures: List<String> = [];
    }

    /// The first line: the digest of the package the image holds.
    operation digest() answers { entries: Map<String>, found: Bool }
        via boundary::fs_list {
            path: "spec/examples",
            recursive: false,
        }
    {
        update {
            record: state.record + "library " + default(answer.entries["library.spec"], "") + "\n",
        }
    }

    /// A line of the record as it is: the command a reader types for what comes next.
    operation say(text: String) {
        update {
            record: state.record + text + "\n",
        }
    }

    /// Note the instant, so the log is read from here on.
    operation mark() answers { ms: Int }
        via boundary::clock {
        }
    {
        update {
            since: ss_since(default(answer.ms, 0)),
        }
    }

    /// Where the service answers now.
    operation reach(address: String) {
        update {
            url: if address == "" { "" } else { "http://" + address },
        }
    }

    /// One request to the service, written as curl writes it, and its answer.
    operation call(method: String, path: String)
        answers { response: http::Response, failure: String }
        via boundary-http::http {
            request: {method: method, target: state.url + path, headers: {}, content: ""},
        }
    {
        update {
            failures: state.failures + ss_failure(
                method + " " + path,
                default(answer.failure, ""),
            ),
            record: state.record + "$ curl -s -X " + method + " $URL" + path + "\n"
                + ss_answer(
                    default(answer.response.content, ""),
                    default(answer.response.status, 0),
                )
                + "\n",
        }
    }

    /// The container's log, as it is.
    operation log(text: String) {
        update {
            record: state.record + text,
        }
    }

    /// Write the record.
    operation write() answers { ok: Bool }
        via boundary::fs_write {
            path: params.out,
            content: state.record,
        }
    {
        update {
            written: default(answer.ok, false),
        }
    }

    confine {
        roots: ["records/deploy", "build"];
        read_only: ["spec/examples"];
    }
}

/// The shelf as a web service in a container (deploy/shelf/Dockerfile.txt). Scenario image builds
/// the image from the directory `context` (`task image` fills it); scenario session runs it, calls
/// the service, restarts the container, calls it again, records the session (ShelfSession) and
/// removes container and volume. The record's first line names the digest of the package
/// (production rule stale-record).
#[domain(tutorial-upkeep)]
system ShelfDeploy {
    params {
        /// The image's tag.
        image: String = "entaxis-tutorial/shelf:0.3.0";
        /// The directory the image is built from.
        context: String = "build/shelf-image";
        /// The record to write.
        out: String = "records/deploy/shelf-session.txt";
        /// The name of the container and of its volume.
        name: String = "entaxis-tutorial-shelf-session";
        /// The label the container carries (`key=value`); empty: none.
        label: String = "";
    }

    part docker: docker::Docker { label: params.label };

    part session: ShelfSession { out: params.out };

    /// The image.
    scenario image {
        step docker.build(
            file: "deploy/shelf/Dockerfile.txt",
            context: params.context,
            tag: params.image,
        );
        expect {
            parts.docker.failures == [];
        }
    }

    /// The session, written into `out` when every command succeeded.
    scenario session {
        step session.digest();
        step session.say(
            text: "$ docker run -d --name shelf -p 8080:8080 -v shelf-data:/data " + params.image,
        );
        step session.mark();
        step docker.run(
            ports: ["8080"],
            name: params.name,
            image: params.image,
            volumes: [params.name + ":/data"],
        );
        step docker.follow(
            text: "command(s) replayed",
            timeout_ms: 60000,
            name: params.name,
            since: parts.session.since,
        );
        step docker.unfollow() when parts.docker.follower != 0;
        step docker.port(port: "8080", name: params.name);
        step session.reach(address: parts.docker.address);
        step session.call(method: "GET", path: "/shelf") when parts.session.url != "";
        step session.call(method: "POST", path: "/loans") * 4 when parts.session.url != "";
        step session.call(method: "DELETE", path: "/loans") when parts.session.url != "";
        step session.call(method: "GET", path: "/shelf") when parts.session.url != "";
        step session.say(text: "$ docker restart shelf");
        step session.mark();
        step docker.restart(name: params.name);
        step docker.follow(
            text: "command(s) replayed",
            timeout_ms: 60000,
            name: params.name,
            since: parts.session.since,
        );
        step docker.unfollow() when parts.docker.follower != 0;
        step docker.port(port: "8080", name: params.name);
        step session.reach(address: parts.docker.address);
        step session.call(method: "GET", path: "/shelf") when parts.session.url != "";
        step session.say(text: "$ docker logs shelf");
        step docker.logs(name: params.name);
        step session.log(text: parts.docker.log);
        step docker.remove(name: params.name);
        step docker.remove-volume(name: params.name);
        step session.write() when parts.docker.failures == [] && parts.session.failures == [];
        expect {
            parts.docker.failures == [];
            parts.session.failures == [];
        }
    }

    /// A short session replayed from recorded answers: the commands as a reader types them, each
    /// answer with its status, the address taken again after the restart, and the log as the
    /// container wrote it.
    scenario a-session-is-replayed {
        step session.digest(
            entries: {"library.spec": "sha256:ab", "x.spec": "sha256:cd"},
            found: true,
        );
        step session.say(text: "$ docker run " + params.image);
        step session.mark(ms: 1796659870046);
        step docker.run(
            ports: ["8080"],
            exit: 0,
            stdout: "c0ffee\n",
            stderr: "",
            name: params.name,
            image: params.image,
            volumes: [params.name + ":/data"],
        );
        step docker.follow(
            text: "command(s) replayed",
            timeout_ms: 60000,
            process: 41,
            line: "serve: store dir:/data, 0 command(s) replayed",
            failure: "",
            name: params.name,
            since: parts.session.since,
        );
        step docker.unfollow(exit: 143) when parts.docker.follower != 0;
        step docker.port(
            port: "8080",
            exit: 0,
            stdout: "127.0.0.1:32768\n[::1]:32768\n",
            stderr: "",
            name: params.name,
        );
        step session.reach(address: parts.docker.address);
        step session.call(
            method: "POST",
            path: "/loans",
            response: {status: 201, headers: {}, content: "null"},
            failure: "",
        ) when parts.session.url != "";
        step session.mark(ms: 1796659871046);
        step docker.restart(exit: 0, stdout: "x\n", stderr: "", name: params.name);
        step docker.port(
            port: "8080",
            exit: 0,
            stdout: "127.0.0.1:32769\n",
            stderr: "",
            name: params.name,
        );
        step session.reach(address: parts.docker.address);
        step session.call(
            method: "GET",
            path: "/shelf",
            response: {status: 200, headers: {}, content: "{\"on_loan\":1}"},
            failure: "",
        ) when parts.session.url != "";
        step docker.logs(
            exit: 0,
            stdout: "",
            stderr: "serving\nserve: 1 command(s) replayed\n",
            name: params.name,
        );
        step session.log(text: parts.docker.log);
        step docker.remove(exit: 0, stdout: "x\n", stderr: "", name: params.name);
        step session.write(
            ok: true,
        ) when parts.docker.failures == [] && parts.session.failures == [];
        expect {
            parts.session.url == "http://127.0.0.1:32769";
            parts.session.since == "1796659871.046";
            parts.session.written;
            parts.session.record
                == "library sha256:ab\n$ docker run entaxis-tutorial/shelf:0.3.0\n$ curl -s -X \
                    POST $URL/loans\nnull (201)\n$ curl -s -X GET $URL/shelf\n{\"on_loan\":1} \
                    (200)\nserving\nserve: 1 command(s) replayed\n";
        }
    }

    /// A container that does not start: no address, no request, no record.
    scenario a-failed-start-writes-nothing {
        step docker.run(
            ports: ["8080"],
            exit: 125,
            stdout: "",
            stderr: "Conflict. The name is in use.\n",
            name: params.name,
            image: params.image,
            volumes: [params.name + ":/data"],
        );
        step docker.port(
            port: "8080",
            exit: 1,
            stdout: "",
            stderr: "No such container\n",
            name: params.name,
        );
        step session.reach(address: parts.docker.address);
        step session.call(method: "GET", path: "/shelf") when parts.session.url != "";
        step session.write() when parts.docker.failures == [] && parts.session.failures == [];
        expect {
            parts.docker.failures == [
                "run entaxis-tutorial-shelf-session: exit 125: Conflict. The name is in use.",
                "port entaxis-tutorial-shelf-session: exit 1: No such container",
            ];
            parts.session.record == "";
            !parts.session.written;
        }
    }
}

/// The session with the library's two containers, as a browser and a reader would have it: the
/// digests of the packages the image holds, each command and what it answers; of a page, the two
/// lines it shows.
#[domain(tutorial-upkeep)]
system LibrarySession {
    effects fs, network, clock;

    params {
        /// The record to write.
        out: String = "records/deploy/library-session.txt";
    }

    state {
        record: String = "";
        front: String = "";
        back: String = "";
        /// The instant the next log is read from.
        since: String = "";
        written: Bool = false;
        failures: List<String> = [];
    }

    /// The first line: the digests of the two packages the image holds.
    operation digest() answers { entries: Map<String>, found: Bool }
        via boundary::fs_list {
            path: "spec/examples",
            recursive: false,
        }
    {
        update {
            record: state.record + "library " + default(answer.entries["library.spec"], "")
                + " library-web "
                + default(answer.entries["library-web.spec"], "")
                + "\n",
        }
    }

    /// A line of the record as it is: the command a reader types for what comes next.
    operation say(text: String) {
        update {
            record: state.record + text + "\n",
        }
    }

    /// Note the instant, so the logs are read from here on.
    operation mark() answers { ms: Int }
        via boundary::clock {
        }
    {
        update {
            since: ss_since(default(answer.ms, 0)),
        }
    }

    /// Where the front answers now.
    operation reach-front(address: String) {
        update {
            front: if address == "" { "" } else { "http://" + address },
        }
    }

    /// Where the back answers now.
    operation reach-back(address: String) {
        update {
            back: if address == "" { "" } else { "http://" + address },
        }
    }

    /// The page at the front, as a browser asks for it (a form's card posted when given): the two
    /// lines it shows, and its status.
    operation page(path: String, card: String) answers { response: http::Response, failure: String }
        via boundary-http::http {
            request: {
                method: if card == "" { "GET" } else { "POST" },
                target: state.front + path,
                headers: if card == "" {
                    {accept: "text/html"}
                } else {
                    {accept: "text/html", "content-type": "application/x-www-form-urlencoded"}
                },
                content: if card == "" { "" } else { "card=" + card },
            },
        }
    {
        update {
            failures: state.failures + ss_failure("page " + path, default(answer.failure, "")),
            record: state.record + "$ curl -s -H \"Accept: text/html\" "
                + (if card == "" { "" } else { "-d card=" + card + " " })
                + "$FRONT"
                + path
                + "\n"
                + ls_page(
                    default(answer.response.content, ""),
                    default(answer.response.status, 0),
                )
                + "\n",
        }
    }

    /// A request to the front (`front`) or the back, a card posted when given, and its answer.
    operation call(at: String, path: String, card: String)
        answers { response: http::Response, failure: String }
        via boundary-http::http {
            request: {
                method: if card == "" { "GET" } else { "POST" },
                target: (if at == "front" { state.front } else { state.back }) + path,
                headers: if card == "" {
                    {accept: "*/*"}
                } else {
                    {accept: "*/*", "content-type": "application/x-www-form-urlencoded"}
                },
                content: if card == "" { "" } else { "card=" + card },
            },
        }
    {
        update {
            failures: state.failures + ss_failure(at + " " + path, default(answer.failure, "")),
            record: state.record + "$ curl -s "
                + (if card == "" { "" } else { "-d card=" + card + " " })
                + (if at == "front" { "$FRONT" } else { "$BACK" })
                + path
                + "\n"
                + ss_answer(
                    default(answer.response.content, ""),
                    default(answer.response.status, 0),
                )
                + "\n",
        }
    }

    /// Write the record.
    operation write() answers { ok: Bool }
        via boundary::fs_write {
            path: params.out,
            content: state.record,
        }
    {
        update {
            written: default(answer.ok, false),
        }
    }

    confine {
        roots: ["records/deploy", "build"];
        read_only: ["spec/examples"];
    }
}

/// The library in two containers of one image (deploy/library/Dockerfile.txt), started by compose
/// (deploy/library/compose.yaml.txt). Scenario image builds the image from `context` (`task
/// library-image` fills it); scenario session starts both, uses the page at the front the way a
/// browser does, looks at the shelf at the back, restarts both, stops the back for one check-out,
/// records the session (LibrarySession) and removes containers, network and volumes. Both ports are
/// published on free ports of the loopback address.
#[domain(tutorial-upkeep)]
system LibraryDeploy {
    params {
        /// The image's tag.
        image: String = "entaxis-tutorial/library:0.3.0";
        /// The directory the image is built from.
        context: String = "build/library-image";
        /// The record to write.
        out: String = "records/deploy/library-session.txt";
        /// The compose project.
        project: String = "entaxis-tutorial-library-session";
        /// The directory of the compose file that labels the services.
        work: String = "build/library-session";
        /// The label each container carries (`key=value`); empty: none.
        label: String = "";
    }

    part docker: docker::Docker { label: params.label };

    part session: LibrarySession { out: params.out };

    /// The image.
    scenario image {
        step docker.build(
            file: "deploy/library/Dockerfile.txt",
            context: params.context,
            tag: params.image,
        );
        expect {
            parts.docker.failures == [];
        }
    }

    /// The session, written into `out` when every command succeeded.
    scenario session {
        step session.digest();
        step docker.label-services(
            services: ["back", "front"],
            path: params.work + "/labels.json",
        );
        step session.say(text: "$ docker compose up -d");
        step session.mark();
        step docker.compose(
            files: ["deploy/library/compose.yaml.txt"],
            args: ["up", "--detach"],
            env: {FRONT_PORT: "127.0.0.1:", BACK_PORT: "127.0.0.1:"},
            project: params.project,
        );
        step docker.compose-follow(
            files: ["deploy/library/compose.yaml.txt"],
            service: "back",
            text: "command(s) replayed",
            timeout_ms: 60000,
            project: params.project,
            since: parts.session.since,
        );
        step docker.unfollow() when parts.docker.follower != 0;
        step docker.compose-follow(
            files: ["deploy/library/compose.yaml.txt"],
            service: "front",
            text: "command(s) replayed",
            timeout_ms: 60000,
            project: params.project,
            since: parts.session.since,
        );
        step docker.unfollow() when parts.docker.follower != 0;
        step docker.compose-port(
            files: ["deploy/library/compose.yaml.txt"],
            service: "front",
            port: "8080",
            project: params.project,
        );
        step session.reach-front(address: parts.docker.address);
        step docker.compose-port(
            files: ["deploy/library/compose.yaml.txt"],
            service: "back",
            port: "8080",
            project: params.project,
        );
        step session.reach-back(address: parts.docker.address);
        step session.page(path: "/", card: "") when parts.session.front != "";
        step session.page(path: "/check-out", card: "c-1") when parts.session.front != "";
        step session.page(path: "/check-out", card: "c-2") when parts.session.front != "";
        step session.page(path: "/check-out", card: "c-3") when parts.session.front != "";
        step session.page(path: "/check-out", card: "c-4") when parts.session.front != "";
        step session.call(
            at: "front",
            path: "/check-out",
            card: "c-4",
        ) when parts.session.front != "";
        step session.call(
            at: "back",
            path: "/shelf",
            card: "",
        ) when parts.session.back != "";
        step session.page(path: "/check-in", card: "c-1") when parts.session.front != "";
        step session.call(
            at: "back",
            path: "/shelf",
            card: "",
        ) when parts.session.back != "";
        step session.say(text: "$ docker compose restart");
        step session.mark();
        step docker.compose(
            files: ["deploy/library/compose.yaml.txt"],
            args: ["restart"],
            env: {FRONT_PORT: "127.0.0.1:", BACK_PORT: "127.0.0.1:"},
            project: params.project,
        );
        step docker.compose-follow(
            files: ["deploy/library/compose.yaml.txt"],
            service: "back",
            text: "command(s) replayed",
            timeout_ms: 60000,
            project: params.project,
            since: parts.session.since,
        );
        step docker.unfollow() when parts.docker.follower != 0;
        step docker.compose-follow(
            files: ["deploy/library/compose.yaml.txt"],
            service: "front",
            text: "command(s) replayed",
            timeout_ms: 60000,
            project: params.project,
            since: parts.session.since,
        );
        step docker.unfollow() when parts.docker.follower != 0;
        step docker.compose-port(
            files: ["deploy/library/compose.yaml.txt"],
            service: "front",
            port: "8080",
            project: params.project,
        );
        step session.reach-front(address: parts.docker.address);
        step docker.compose-port(
            files: ["deploy/library/compose.yaml.txt"],
            service: "back",
            port: "8080",
            project: params.project,
        );
        step session.reach-back(address: parts.docker.address);
        step session.page(path: "/", card: "") when parts.session.front != "";
        step session.call(
            at: "back",
            path: "/shelf",
            card: "",
        ) when parts.session.back != "";
        step session.say(text: "$ docker compose stop back");
        step docker.compose(
            files: ["deploy/library/compose.yaml.txt"],
            args: ["stop", "back"],
            env: {FRONT_PORT: "127.0.0.1:", BACK_PORT: "127.0.0.1:"},
            project: params.project,
        );
        step session.call(
            at: "front",
            path: "/check-out",
            card: "c-5",
        ) when parts.session.front != "";
        step session.say(text: "$ docker compose start back");
        step session.mark();
        step docker.compose(
            files: ["deploy/library/compose.yaml.txt"],
            args: ["start", "back"],
            env: {FRONT_PORT: "127.0.0.1:", BACK_PORT: "127.0.0.1:"},
            project: params.project,
        );
        step docker.compose-follow(
            files: ["deploy/library/compose.yaml.txt"],
            service: "back",
            text: "command(s) replayed",
            timeout_ms: 60000,
            project: params.project,
            since: parts.session.since,
        );
        step docker.unfollow() when parts.docker.follower != 0;
        step docker.compose-port(
            files: ["deploy/library/compose.yaml.txt"],
            service: "back",
            port: "8080",
            project: params.project,
        );
        step session.reach-back(address: parts.docker.address);
        step session.page(path: "/check-out", card: "c-5") when parts.session.front != "";
        step session.call(
            at: "back",
            path: "/shelf",
            card: "",
        ) when parts.session.back != "";
        step session.say(text: "$ docker compose down --volumes");
        step docker.compose(
            files: ["deploy/library/compose.yaml.txt"],
            args: ["down", "--volumes"],
            env: {FRONT_PORT: "127.0.0.1:", BACK_PORT: "127.0.0.1:"},
            project: params.project,
        );
        step session.write() when parts.docker.failures == [] && parts.session.failures == [];
        expect {
            parts.docker.failures == [];
            parts.session.failures == [];
        }
    }

    /// The page and the back replayed from recorded answers: a page shows its two lines, a refused
    /// check-out its reason, a back that is down a failure that leaves no record.
    scenario a-session-is-replayed {
        step session.digest(
            entries: {"library.spec": "sha256:ab", "library-web.spec": "sha256:cd"},
            found: true,
        );
        step session.reach-front(address: "127.0.0.1:32770");
        step session.reach-back(address: "127.0.0.1:32771");
        step session.page(
            path: "/check-out",
            card: "c-4",
            response: {
                status: 409,
                headers: {},
                content: "<p>Checked out: 3</p><p>Left on the shelf: 0</p>",
            },
            failure: "",
        );
        step session.call(
            at: "front",
            path: "/check-out",
            card: "c-4",
            response: {status: 409, headers: {}, content: "{\"reason\":\"none-left\"}"},
            failure: "",
        );
        step session.call(
            at: "back",
            path: "/shelf",
            card: "",
            response: {status: 0, headers: {}, content: ""},
            failure: "connection refused",
        );
        step session.write() when parts.docker.failures == [] && parts.session.failures == [];
        expect {
            parts.session.record
                == "library sha256:ab library-web sha256:cd\n$ curl -s -H \"Accept: text/html\" \
                    -d card=c-4 $FRONT/check-out\nChecked out: 3 · Left on the shelf: 0 \
                    (409)\n$ curl -s -d card=c-4 $FRONT/check-out\n{\"reason\":\"none-left\"} \
                    (409)\n$ curl -s $BACK/shelf\n (000)\n";
            parts.session.failures == ["back /shelf: connection refused"];
            !parts.session.written;
        }
    }

    /// The compose file that labels each service: the label as compose writes labels.
    scenario the-services-are-labelled {
        given { params: {label: "owner.pid=7"} }
        step docker.label-services(
            services: ["back", "front"],
            ok: true,
            path: params.work + "/labels.json",
        );
        expect {
            parts.docker.override == "build/library-session/labels.json";
            dk_labels(parts.docker.params.label) == {"owner.pid": "7"};
        }
    }
}
