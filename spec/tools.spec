/// The tools that keep the tutorial's records current, each a system run by `entaxis-systems run
/// --execute`: the state graphs the pages draw (Graphs), what changed in a release of the tutorial
/// (ReleaseRecord), and the deployed shelf and library, their images and the sessions the pages
/// show (ShelfDeploy, LibraryDeploy). The installed programs they start, `entaxis-systems` and
/// `docker`, are vendor packages; what they read, write and ask over HTTP is here. Under `test` no
/// call is made; the scenarios whose steps carry recorded answers replay each tool offline.
package tutorial-tools;
layer world;
use design-science, boundary, boundary-http, http, tutorial-charts, tutorial-releases, entaxis-cli,
    docker;

/// Keeping the records the tutorial shows current with the things they record.
domain tutorial-upkeep within design-science::design-process;

/// A package file of one side of a release record: the side (`a` the release before, `b` the
/// release), its path under the repository, and where it lies in the side's tree.
struct SpecFile {
    side: String,
    file: String,
    path: String,
}

/// A package file read: its side, path and place in the tree, the package it declares (empty for a
/// part), the package it adds a part to (empty for a root file), and its text on the side before
/// (empty on the release's side, which the world loads by name).
struct IndexEntry {
    side: String,
    file: String,
    path: String,
    package: String,
    part: String,
    text: String,
}

/// A page of one side of a release record: its side, its file under `content/`, where it lies in
/// the side's tree, and the digest of its text.
struct PageFile {
    side: String,
    file: String,
    path: String,
    digest: String,
}

/// A package a record compares (rr_pairs): its name, the file of its root, the operand of the side
/// before (its root file, or a stub) and of the release (its name, or a stub), and whether a stub
/// stands in for a side.
struct PackagePair {
    name: String,
    file: String,
    a: String,
    b: String,
    stub: Bool,
}

/// A file written before the differences run (rr_joins): its path and its text.
struct JoinedFile {
    path: String,
    content: String,
}

/// The tree a side of a release record is read from: `b` the release, `a` the release before it.
/// Empty: the working tree.
fn rr_dir(side: String, tree: String, before: String) -> String {
    if side == "a" { before } else { tree }
}

/// A path of the repository as it lies in a tree: under the tree's directory, or as it is in the
/// working tree.
fn rr_in(dir: String, path: String) -> String {
    if dir == "" { path } else { dir + "/" + path }
}

examples rr_in {
    case("", "spec") => "spec";
    case("build/b", "spec/x.spec") => "build/b/spec/x.spec";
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

/// The package a part file adds to: its first line, `part <name>;`; empty for a file that is no
/// part.
fn rr_part(text: String) -> String {
    let m = regex_find(split(text, "\n")[0], "^part ([a-z0-9_-]*);");
    if m == null { "" } else { m[1] }
}

examples rr_part {
    case("part tutorial;\n\nfn f() -> Int {\n    1\n}\n") => "tutorial";
    case("/// A.\npackage a;\n") => "";
}

/// A part's declarations: its text without its first line, which names the package.
fn rr_part_body(text: String) -> String {
    let ls = split(text, "\n");
    join_with(slice(ls, 1, len(ls)), "\n")
}

examples rr_part_body {
    case("part t;\n\nfn f() -> Int {\n    1\n}\n") => "\nfn f() -> Int {\n    1\n}\n";
}

/// A package as one file: its root file's text, then each part's declarations (rr_part_body), so
/// one file holds what the package's files hold.
fn rr_joined(root: String, parts: List<String>) -> String {
    root + join_with(map(parts, |p| "\n" + rr_part_body(p)), "")
}

examples rr_joined {
    case(
        "package t;\n",
        ["part t;\n\nfn f() -> Int {\n    1\n}\n"],
    ) => "package t;\n\n\nfn f() -> Int {\n    1\n}\n";
    case("package t;\n", []) => "package t;\n";
}

/// The root file of a package on one side, null when that side has none.
fn rr_root(index: List<IndexEntry>, side: String, name: String) -> IndexEntry? {
    find(index, |e| e.side == side && e.package == name)
}

/// The pairs a record compares, one per package name in order: the file of its root (the release's,
/// else the one before), the release's side as the package of the world by its name, the side
/// before as its root file (its parts joined to it, rr_joins), and a stub of the name in `none`
/// where a side has none.
fn rr_pairs(index: List<IndexEntry>, none: String) -> List<PackagePair> {
    map(
        sorted(set(filter(pluck(index, "package"), |n| n != ""))),
        |n| {
            name: n,
            file: default(rr_root(index, "b", n), rr_root(index, "a", n)).file,
            a: if rr_root(index, "a", n) == null {
                none + "/" + n + ".spec"
            } else {
                rr_root(index, "a", n).path
            },
            b: if rr_root(index, "b", n) == null { none + "/" + n + ".spec" } else { n },
            stub: rr_root(index, "a", n) == null || rr_root(index, "b", n) == null,
        },
    )
}

examples rr_pairs {
    case(
        [
            {side: "b", file: "spec/y.spec", path: "spec/y.spec", package: "y", part: ""},
            {side: "b", file: "spec/x.spec", path: "spec/x.spec", package: "x", part: ""},
            {side: "a", file: "spec/x.spec", path: "w/a/spec/x.spec", package: "x", part: ""},
            {side: "a", file: "spec/x/p.spec", path: "w/a/spec/x/p.spec", package: "", part: "x"},
        ],
        "w/none",
    ) => [
             {name: "x", file: "spec/x.spec", a: "w/a/spec/x.spec", b: "x", stub: false},
             {name: "y", file: "spec/y.spec", a: "w/none/y.spec", b: "y", stub: true},
         ];
}

/// The files written before the differences run: the root file of each package of the release
/// before that has parts, as the whole package (rr_joined), in its place.
fn rr_joins(index: List<IndexEntry>) -> List<JoinedFile> {
    map(
        filter(
            index,
            |e| e.side == "a" && e.package != "" && any(
                index,
                |p| p.side == "a" && p.part == e.package,
            ),
        ),
        |e| {
            path: e.path,
            content: rr_joined(
                e.text,
                pluck(filter(index, |p| p.side == "a" && p.part == e.package), "text"),
            ),
        },
    )
}

/// The title of a page: its first line, a level-one heading, without its mark; empty when it has
/// none.
fn rr_title(text: String) -> String {
    let m = regex_find(split(text, "\n")[0], "^# (.*)$");
    if m == null { "" } else { m[1] }
}

examples rr_title {
    case("# What changed\n\nText.\n") => "What changed";
    case("Text.\n") => "";
}

/// The pages whose title a record takes: every page of the release, and each page of the release
/// before that the release no longer has.
fn rr_reads(pages: List<PageFile>) -> List<PageFile> {
    filter(pages, |p| p.side == "b" || !any(pages, |q| q.side == "b" && q.file == p.file))
}

/// What became of a page: added (nothing before it), removed (nothing after it), changed (its text
/// differs) or the same.
fn rr_page_status(a: PageFile?, b: PageFile?) -> String {
    if a == null {
        "added"
    } else if b == null {
        "removed"
    } else if a.digest != b.digest {
        "changed"
    } else {
        "same"
    }
}

/// Every page of either side by file name, with its title and what became of it.
fn rr_pages(pages: List<PageFile>, titles: Map<String>) -> List<tutorial-releases::PageRecord> {
    map(
        sorted(set(pluck(pages, "file"))),
        |f| {
            file: f,
            title: default(titles[f], ""),
            status: rr_page_status(
                find(pages, |p| p.side == "a" && p.file == f),
                find(pages, |p| p.side == "b" && p.file == f),
            ),
        },
    )
}

examples rr_pages {
    case(
        [
            {side: "a", file: "a.md", digest: "sha256:1"},
            {side: "a", file: "b.md", digest: "sha256:2"},
            {side: "b", file: "a.md", digest: "sha256:3"},
            {side: "b", file: "c.md", digest: "sha256:4"},
        ],
        {"a.md": "A", "b.md": "B", "c.md": "C"},
    ) => [
             {file: "a.md", title: "A", status: "changed"},
             {file: "b.md", title: "B", status: "removed"},
             {file: "c.md", title: "C", status: "added"},
         ];
}

/// The world the differences run in: the roots the release's world file names, in its tree (a root
/// outside the repository, `../`, is the same for every revision), then the pillars and std of the
/// language release `dist`.
fn rr_world(roots: List<String>, tree: String, dist: String) -> List<String> {
    map(roots, |r| if startswith(r, "../") || startswith(r, "/") { r } else { rr_in(tree, r) })
        + [dist + "/systems/specs/pillars", dist + "/systems/specs/std"]
}

examples rr_world {
    case(
        ["spec", "../d/x.spec"],
        "w/b",
        "../d",
    ) => ["w/b/spec", "../d/x.spec", "../d/systems/specs/pillars", "../d/systems/specs/std"];
}

/// A difference as the record keeps it: each operand of the work directory named after its side,
/// `a/` the release before, `none/` a stub; the release's side is the package's name.
fn rr_operands(text: String, work: String) -> String {
    replace(
        replace(text, "\"operand\": \"" + work + "/a/", "\"operand\": \"a/"),
        "\"operand\": \"" + work + "/none/",
        "\"operand\": \"none/",
    )
}

examples rr_operands {
    case(
        "{\"a\": {\"operand\": \"w/a/spec/x.spec\"}, \"b\": {\"operand\": \"w/none/x.spec\"}}",
        "w",
    ) => "{\"a\": {\"operand\": \"a/spec/x.spec\"}, \"b\": {\"operand\": \"none/x.spec\"}}";
}

/// The day a commit was written, `YYYY-MM-DD` in UTC; empty when its time is not known.
fn rr_date(at: Int) -> String {
    if at > 0 { slice(local_iso(at, "UTC"), 0, 10) } else { "" }
}

examples rr_date {
    case(1796664094) => "2026-12-07";
    case(0) => "";
}

/// A text as a JSON value, null when empty.
fn rr_json_or_null(text: String) -> String {
    if text == "" { "null" } else { to_json(text) }
}

/// A behaviour note of a difference as the record keeps it: whole for a scenario's verdict, without
/// `before` and `after` otherwise. Those are the values a scenario ends with, up to a production's
/// whole state; the chapter counts them and lists only the verdicts (releases.spec).
fn rr_note(i: tutorial-releases::DiffItem) -> tutorial-releases::DiffItem {
    if endswith(default(i.what, ""), ": verdict") {
        i
    } else {
        remove(remove(i, "before"), "after")
    }
}

examples rr_note {
    case(
        {what: "s: verdict", before: "passes", after: "fails"},
    ) => {what: "s: verdict", before: "passes", after: "fails"};
    case(
        {what: "s: state.book", kind: "changed", before: "x", after: "y"},
    ) => {what: "s: state.book", kind: "changed"};
}

/// A package's difference as `diff --json` printed it, with its behaviour notes as `rr_note` keeps
/// them; the text unchanged when it holds no declarations.
fn rr_trimmed(diff: String) -> String {
    let d = parse_document(diff);
    if d == null || !has(d, "declarations") {
        diff
    } else {
        to_json(
            merge(
                d,
                {
                    declarations: map(
                        d.declarations,
                        |x| if has(x, "behaviour") {
                            merge(x, {behaviour: map(x.behaviour, |i| rr_note(i))})
                        } else {
                            x
                        },
                    ),
                },
            ),
        )
    }
}

examples rr_trimmed {
    case("null") => "null";
    case(
        "{\"declarations\": [{\"a\": \"p/S\", \"behaviour\": [{\"what\": \"s: verdict\", \
            \"after\": \"fails\"}, {\"what\": \"s: state.x\", \"after\": \"big\"}]}]}",
    ) => "{\"declarations\":[{\"a\":\"p/S\",\"behaviour\":[{\"after\":\"fails\",\"what\":\"s: \
             verdict\"},{\"what\":\"s: state.x\"}]}]}";
}

/// The record of a release of the tutorial: its version, the release before (null for the first),
/// its day, the tool that compared, every page with its title and what became of it, and for each
/// package the file of its root and its difference as `diff --json` printed it, its behaviour notes
/// trimmed (`rr_trimmed`).
fn rr_record(version: String, previous: String, date: String, tool: String,
    pages: List<tutorial-releases::PageRecord>, pairs: List<PackagePair>,
    diffs: List<String>) -> String {
    "{\n\"version\": " + to_json(version) + ",\n\"previous\": " + rr_json_or_null(previous)
        + ",\n\"date\": "
        + rr_json_or_null(date)
        + ",\n\"tool\": "
        + to_json(tool)
        + ",\n\"pages\": [\n"
        + join_with(
            map(
                pages,
                |p| "{\"file\": " + to_json(p.file) + ", \"title\": " + to_json(p.title)
                    + ", \"status\": "
                    + to_json(p.status)
                    + "}",
            ),
            ",\n",
        )
        + "\n],\n\"packages\": [\n"
        + join_with(
            map(
                range(len(pairs)),
                |i| "{\"package\": " + to_json(pairs[i].name) + ", \"file\": "
                    + to_json(pairs[i].file)
                    + ", \"diff\": "
                    + rr_trimmed(diffs[i])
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

/// The files of a release record of the tutorial: the world file of the release, the package files
/// of `spec/` and the pages of `content/` of the release and of the one before, the package each
/// file declares or adds a part to, the pairs to compare, the joined packages and the stubs a pair
/// needs, and the record. A side is read from a tree a revision was written into, the release's
/// from the working tree when it is being made.
#[domain(tutorial-upkeep)]
system ReleaseFiles {
    effects fs, clock;

    params {
        /// The release, a tag `vX.Y.Z`.
        version: String = "";
        /// The release before it; empty for the first.
        previous: String = "";
        /// The tree of the release; empty: the working tree.
        tree: String = "";
        /// The tree of the release before; empty when there is none.
        before: String = "";
        /// The directory of the records.
        out: String = "records/releases";
        /// The directory of the trees, the stubs and the runs of the differences.
        work: String = "build/release-record";
    }

    state {
        /// The roots of the release's world file.
        roots: List<String> = [];
        /// The package files found, to read.
        files: List<SpecFile> = [];
        at: Int = 0;
        /// Each file with the package it declares or adds a part to; the text of the side before.
        index: List<IndexEntry> = [];
        /// The pages found on each side, with the digest of their text.
        pages: List<PageFile> = [];
        /// The pages whose title is read.
        reads: List<PageFile> = [];
        read: Int = 0;
        titles: Map<String> = {};
        pairs: List<PackagePair> = [];
        joins: List<JoinedFile> = [];
        joined: Int = 0;
        stubs: List<String> = [];
        stubbed: Int = 0;
        /// When the record of the working tree is made, in seconds since 1970.
        now: Int = 0;
        record: String = "";
        written: String = "";
        failures: List<String> = [];
    }

    /// Read the roots of the release's world from its world file.
    operation read-world() answers { content: String, found: Bool }
        via boundary::fs_read {
            path: rr_in(params.tree, "entaxis.world.yaml"),
        }
    {
        let text = default(answer.content, "");
        let doc = if trim(text) == "" { {} } else { parse_document(text) };
        update {
            failures: state.failures
                + (if default(answer.found, true) {
                    []
                } else {
                    ["no world file in " + rr_in(params.tree, ".")]
                }),
            roots: default(doc["roots"], []),
        }
    }

    /// The package files of `spec/` of one side, all levels down.
    operation list(side: String) answers { entries: Map<String>, found: Bool }
        via boundary::fs_list {
            path: rr_in(rr_dir(side, params.tree, params.before), "spec"),
            recursive: true,
        }
    {
        update {
            files: state.files + map(
                sorted(filter(keys(default(answer.entries, {})), |k| endswith(k, ".spec"))),
                |k| {
                    side: side,
                    file: "spec/" + k,
                    path: rr_in(rr_dir(side, params.tree, params.before), "spec/" + k),
                },
            ),
        }
    }

    /// The pages of `content/` of one side, each with the digest of its text.
    operation list-pages(side: String) answers { entries: Map<String>, found: Bool }
        via boundary::fs_list {
            path: rr_in(rr_dir(side, params.tree, params.before), "content"),
            recursive: false,
        }
    {
        let entries = default(answer.entries, {});
        update {
            pages: state.pages + map(
                sorted(filter(keys(entries), |k| endswith(k, ".md"))),
                |k| {
                    side: side,
                    file: k,
                    path: rr_in(rr_dir(side, params.tree, params.before), "content/" + k),
                    digest: entries[k],
                },
            ),
        }
    }

    /// Read the package the next file declares, or adds a part to.
    operation read-head() answers { content: String, found: Bool }
        via boundary::fs_read {
            path: state.files[state.at].path,
        }
    {
        let text = default(answer.content, "");
        require state.at < len(state.files) else all-read;
        update {
            at: state.at + 1,
            index: state.index + [
                {
                    side: state.files[state.at].side,
                    file: state.files[state.at].file,
                    path: state.files[state.at].path,
                    package: rr_package(text),
                    part: rr_part(text),
                    text: if state.files[state.at].side == "a" { text } else { "" },
                },
            ],
        }
    }

    /// Pair the files by package; name the packages to join and to stub, and the pages to read.
    operation plan() {
        let pairs = rr_pairs(state.index, params.work + "/none");
        update {
            joins: rr_joins(state.index),
            pairs: pairs,
            reads: rr_reads(state.pages),
            stubs: pluck(filter(pairs, |p| p.stub), "name"),
        }
    }

    /// Read the title of the next page.
    operation read-page() answers { content: String, found: Bool }
        via boundary::fs_read {
            path: state.reads[state.read].path,
        }
    {
        require state.read < len(state.reads) else all-read;
        update {
            read: state.read + 1,
            titles: put(
                state.titles,
                state.reads[state.read].file,
                rr_title(default(answer.content, "")),
            ),
        }
    }

    /// Write the next package of the release before as one file, in place of its root file.
    operation join() answers { ok: Bool }
        via boundary::fs_write {
            path: state.joins[state.joined].path,
            content: state.joins[state.joined].content,
        }
    {
        require state.joined < len(state.joins) else all-written;
        update {
            failures: state.failures
                + (if default(answer.ok, true) {
                    []
                } else {
                    ["cannot write " + state.joins[state.joined].path]
                }),
            joined: state.joined + 1,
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

    /// Note the time, the day of a release made from the working tree.
    operation clock() answers { ms: Int }
        via boundary::clock {
        }
    {
        update {
            now: floor(default(answer.ms, 0) / 1000),
        }
    }

    /// Put the record together from the tool's words, the time of the release and the differences,
    /// in the order of the pairs.
    operation compose(tool: String, time: Int, diffs: List<String>) {
        require len(diffs) == len(state.pairs) else differences-missing;
        update {
            record: rr_record(
                params.version,
                params.previous,
                rr_date(time),
                tool,
                rr_pages(state.pages, state.titles),
                state.pairs,
                map(diffs, |d| rr_operands(d, params.work)),
            ),
        }
    }

    /// Write the record, `<version>.json`.
    operation write() answers { ok: Bool }
        via boundary::fs_write {
            path: params.out + "/" + params.version + ".json",
            content: state.record,
        }
    {
        update {
            failures: state.failures
                + (if default(answer.ok, true) {
                    []
                } else {
                    ["cannot write " + params.out + "/" + params.version + ".json"]
                }),
            written: params.out + "/" + params.version + ".json",
        }
    }

    confine {
        roots: ["build", "records/releases"];
        read_only: ["spec", "content", "entaxis.world.yaml"];
    }
}

/// What changed in a release of the tutorial: for every package of its `spec/`, paired by package
/// name, the semantic difference (`diff --json`) with the package of the release before, computed
/// by the entaxis release the tutorial is built on; for every page of its `content/`, its title and
/// whether it was added, removed, changed or is the same, by its text. A release is a tag `vX.Y.Z`
/// of the repository; the first is compared with nothing, so every package and page is added. The
/// revisions are read by the language's own git code (`repo archive`, `repo log`). Writes
/// `<out>/<version>.json`. `task release` runs scenario record: the release being made is the
/// working tree (`-p version=vX.Y.Z -p prev=vA.B.C`), an existing one its tag (`-p rev=vX.Y.Z`).
#[domain(tutorial-upkeep)]
system ReleaseRecord {
    params {
        /// The release, a tag `vX.Y.Z`.
        version: String = "";
        /// The tag of the release before it; empty for the first.
        prev: String = "";
        /// The revision of the release; empty: the working tree, a release being made.
        rev: String = "";
        /// The repository of the tutorial.
        repo: String = ".";
        /// The entaxis release the tutorial is built on: its binaries run every command, its
        /// pillars and std join the world.
        dist: String = "";
        /// The directory of the records.
        out: String = "records/releases";
        /// The directory of the trees, the stubs and the runs of the differences.
        work: String = "build/release-record";
        /// How many differences run at once; 0: as many as there are processors.
        at_once: Int = 1;
    }

    part files: ReleaseFiles {
        version: params.version,
        previous: params.prev,
        tree: if params.rev == "" { "" } else { params.work + "/b" },
        before: if params.prev == "" { "" } else { params.work + "/a" },
        out: params.out,
        work: params.work,
    };

    part cli: entaxis-cli::EntaxisSystems { bin: params.dist + "/bin" };

    /// The record of the release `version`.
    scenario record {
        step cli.archive(
            repo: params.repo,
            rev: params.prev,
            out: params.work + "/a",
        ) when params.prev != "";
        step cli.archive(
            repo: params.repo,
            rev: params.rev,
            out: params.work + "/b",
        ) when params.rev != "";
        step files.read-world();
        step files.list(side: "a") when params.prev != "";
        step files.list(side: "b");
        step files.list-pages(side: "a") when params.prev != "";
        step files.list-pages(side: "b");
        step files.read-head() until parts.files.at >= len(parts.files.files);
        step files.plan();
        step files.read-page() until parts.files.read >= len(parts.files.reads);
        step files.join() until parts.files.joined >= len(parts.files.joins);
        step files.stub() until parts.files.stubbed >= len(parts.files.stubs);
        step cli.diff-all(
            pairs: parts.files.pairs,
            world: rr_world(parts.files.roots, parts.files.params.tree, params.dist),
            home: params.work + "/run",
            at_once: params.at_once,
        ) when len(parts.files.pairs) > 0;
        step cli.version();
        step cli.commit-time(repo: params.repo, commit: params.rev) when params.rev != "";
        step files.clock() when params.rev == "";
        step files.compose(
            tool: parts.cli.version,
            time: if params.rev == "" { parts.files.now } else { parts.cli.commit_time },
            diffs: parts.cli.diffs,
        );
        step files.write() when parts.cli.failures == [] && parts.files.failures == [];
        expect {
            parts.cli.failures == [];
            parts.files.failures == [];
        }
    }

    /// A release made from the working tree against the tag before it, replayed from recorded
    /// answers: a package kept (its part joined to its root file before), one removed and one
    /// added, each against a stub; a page changed, one removed and one added.
    scenario a-release-is-recorded {
        given { params: {version: "v0.2.0", prev: "v0.1.0", dist: "d"} }
        step cli.archive(
            exit: 0,
            stdout: "9 file(s) written under build/release-record/a\n",
            stderr: "",
            repo: params.repo,
            rev: params.prev,
            out: params.work + "/a",
        );
        step files.read-world(
            content: "format: entaxis:systems-world/1\nroots: [spec, content, ../l/x.spec]\n",
            found: true,
        );
        step files.list(
            side: "a",
            entries: {"t.spec": "sha256:1", "t/p.spec": "sha256:2", "gone.spec": "sha256:3"},
            found: true,
        );
        step files.list(
            side: "b",
            entries: {"t.spec": "sha256:4", "t/p.spec": "sha256:5", "new.spec": "sha256:6"},
            found: true,
        );
        step files.list-pages(
            side: "a",
            entries: {"index.md": "sha256:a", "old.md": "sha256:b"},
            found: true,
        );
        step files.list-pages(
            side: "b",
            entries: {"index.md": "sha256:c", "new.md": "sha256:d", img: "dir"},
            found: true,
        );
        step files.read-head(content: "package gone;\n", found: true);
        step files.read-head(content: "/// T.\npackage t;\n", found: true);
        step files.read-head(
            content: "part t;\n\nfn f() -> Int {\n    1\n}\n",
            found: true,
        );
        step files.read-head(content: "package new;\n", found: true);
        step files.read-head(content: "/// T.\npackage t;\n", found: true);
        step files.read-head(
            content: "part t;\n\nfn f() -> Int {\n    2\n}\n",
            found: true,
        );
        step files.plan();
        step files.read-page(content: "# Old\n", found: true);
        step files.read-page(content: "# Start\n\nText.\n", found: true);
        step files.read-page(content: "# New\n", found: true);
        step files.join(ok: true);
        step files.stub(ok: true);
        step files.stub(ok: true);
        step cli.diff-all(
            results: [
                {
                    exit: 0,
                    stdout: "{\"a\": {\"operand\": \"build/release-record/a/spec/gone.spec\"}, \
                        \"b\": {\"operand\": \"build/release-record/none/gone.spec\"}}\n",
                    stderr: "",
                },
                {
                    exit: 0,
                    stdout: "{\"a\": {\"operand\": \"build/release-record/none/new.spec\"}, \
                        \"b\": {\"operand\": \"new\"}}\n",
                    stderr: "",
                },
                {
                    exit: 0,
                    stdout: "{\"a\": {\"operand\": \"build/release-record/a/spec/t.spec\"}, \
                        \"b\": {\"operand\": \"t\"}}\n",
                    stderr: "",
                },
            ],
            pairs: parts.files.pairs,
            world: rr_world(parts.files.roots, parts.files.params.tree, params.dist),
            home: params.work + "/run",
            at_once: params.at_once,
        );
        step cli.version(
            exit: 0,
            stdout: "entaxis-systems 9.1.0 (commit c91 clean, kernel sha256:k)\n",
            stderr: "",
        );
        step files.clock(ms: 1796664094123);
        step files.compose(
            tool: parts.cli.version,
            time: parts.files.now,
            diffs: parts.cli.diffs,
        );
        step files.write(ok: true);
        expect {
            pluck(parts.files.pairs, "b") == ["build/release-record/none/gone.spec", "new", "t"];
            parts.files.joins == [
                {
                    path: "build/release-record/a/spec/t.spec",
                    content: "/// T.\npackage t;\n\n\nfn f() -> Int {\n    1\n}\n",
                },
            ];
            parts.files.stubs == ["gone", "new"];
            parts.files.written == "records/releases/v0.2.0.json";
            parts.files.record
                == "{\n\"version\": \"v0.2.0\",\n\"previous\": \"v0.1.0\",\n\"date\": \
                    \"2026-12-07\",\n\"tool\": \"entaxis-systems 9.1.0 (commit c91 clean, kernel \
                    sha256:k)\",\n\"pages\": [\n{\"file\": \"index.md\", \"title\": \"Start\", \
                    \"status\": \"changed\"},\n{\"file\": \"new.md\", \"title\": \"New\", \
                    \"status\": \"added\"},\n{\"file\": \"old.md\", \"title\": \"Old\", \
                    \"status\": \"removed\"}\n],\n\"packages\": [\n{\"package\": \"gone\", \
                    \"file\": \"spec/gone.spec\", \"diff\": {\"a\": {\"operand\": \
                    \"a/spec/gone.spec\"}, \"b\": {\"operand\": \
                    \"none/gone.spec\"}}\n},\n{\"package\": \"new\", \"file\": \
                    \"spec/new.spec\", \"diff\": {\"a\": {\"operand\": \"none/new.spec\"}, \
                    \"b\": {\"operand\": \"new\"}}\n},\n{\"package\": \"t\", \"file\": \
                    \"spec/t.spec\", \"diff\": {\"a\": {\"operand\": \"a/spec/t.spec\"}, \"b\": \
                    {\"operand\": \"t\"}}\n}\n]\n}\n";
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
