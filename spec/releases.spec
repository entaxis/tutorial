/// What changed in each release of the language, as the tutorial's pages list it: a release summed
/// up from the semantic difference of each of its packages with the release before it
/// (`entaxis-systems diff --json`, recorded by `task release`). A ```` ```releases ```` block of a
/// text becomes the list here (releases_block); it is drawn by the component Releases (pages.spec)
/// and styled by releases.css. Every number a page shows here is computed from the records; no page
/// counts anything by hand.
package tutorial-releases;

/// The rank of a semantic version bump: none, patch, minor, major.
fn bump_rank(bump: Any) -> Int {
    index_of([null, "none", "patch", "minor", "major"], bump)
}

examples bump_rank {
    case(null) => 0;
    case("minor") => 3;
}

/// The larger of two bumps.
fn larger_bump(a: Any, b: Any) -> Any {
    if bump_rank(b) > bump_rank(a) { b } else { a }
}

/// What became of a package in a release: added (nothing before it), removed (nothing after it),
/// changed (a declaration differs) or the same.
fn package_status(p: Any) -> String {
    if startswith(p.diff.a.operand, "none/") {
        "added"
    } else if startswith(p.diff.b.operand, "none/") {
        "removed"
    } else if len(p.diff.declarations) > 0 {
        "changed"
    } else {
        "same"
    }
}

examples package_status {
    case(
        {diff: {a: {operand: "none/x.spec"}, b: {operand: "b/std/x.spec"}, declarations: []}},
    ) => "added";
    case(
        {diff: {a: {operand: "a/std/x.spec"}, b: {operand: "b/std/x.spec"}, declarations: []}},
    ) => "same";
}

/// The first word of a value a difference reports, at most 60 characters of it.
fn short_value(v: Any) -> String {
    let t = if type_of(v) == "string" { v } else { to_json(v) };
    let w = split(t, " (")[0];
    if len(w) > 60 { slice(w, 0, 59) + "…" } else { w }
}

examples short_value {
    case("fails (\"x\": unknown function f())") => "fails";
    case(3) => "3";
}

/// One line of a difference: what changed, with what it means for a user and the bump it asks for
/// when it says; before and after for a scenario's verdict.
fn difference_note(axis: String, i: Any) -> Any {
    let meaning = default(i.meaning, "");
    let shown = if meaning == "" || meaning == "unknown" { "" } else { meaning };
    {
        axis: axis,
        kind: default(i.kind, ""),
        what: default(i.what, ""),
        meaning: shown,
        bump: default(i.bump, ""),
        change: if endswith(default(i.what, ""), ": verdict") {
            short_value(default(i.before, "")) + " → " + short_value(default(i.after, ""))
        } else {
            ""
        },
    }
}

/// A declaration that differs: its name, what it is, how and the bump it asks for, and its notes;
/// the notes of behaviour only for a scenario's verdict (the values a scenario ends with are
/// counted, not listed).
fn declaration_summary(d: Any) -> Any {
    {
        name: default(d.b, d.a),
        section: d.section,
        status: d.status,
        bump: default(d.bump, "none"),
        notes: map(d.interface, |i| difference_note("interface", i))
            + map(d.structure, |i| difference_note("structure", i))
            + map(
                filter(d.behaviour, |i| endswith(default(i.what, ""), ": verdict")),
                |i| difference_note("behaviour", i),
            ),
        values: count(d.behaviour, |i| !endswith(default(i.what, ""), ": verdict")),
    }
}

/// The changed packages of a release, largest bump first, else in the release's order; each with
/// its counts of differences and its declarations.
fn changed_packages(ps: List<Any>) -> List<Any> {
    map(
        sort_by(
            filter(ps, |p| p.status == "changed"),
            |p| (4 - bump_rank(p.diff.bump)) * 1000 + index_of(pluck(ps, "package"), p.package),
        ),
        |p| {
            name: p.package,
            root: p.root,
            bump: default(p.diff.bump, "none"),
            interface: p.diff.counts.interface,
            structure: p.diff.counts.structure,
            behaviour: p.diff.counts.behaviour,
            declarations: map(p.diff.declarations, |d| declaration_summary(d)),
        },
    )
}

// excerpt release
/// A release summed up from the semantic difference of each of its packages with the release before
/// it: the packages added, removed, changed and the same, the declarations added, removed and
/// changed, the differences of interface, structure and behaviour, the largest bump, and every
/// changed package with its declarations, largest bump first.
fn release_summary(r: Any) -> Any {
    let ps = map(r.packages, |p| put(p, "status", package_status(p)));
    let decls = flatten(map(ps, |p| p.diff.declarations));
    {
        version: r.version,
        previous: default(r.previous, ""),
        first: r.previous == null,
        date: default(r.date, ""),
        tag: r.release.tag,
        core: slice(r.release.core, 0, 8),
        systems: slice(r.release.systems, 0, 8),
        tool: r.tool,
        anchor: "release-" + replace(r.version, ".", "-"),
        bump: default(fold(ps, null, |acc, p| larger_bump(acc, p.diff.bump)), "none"),
        packages: len(ps),
        added: count(ps, |p| p.status == "added"),
        removed: count(ps, |p| p.status == "removed"),
        changed: count(ps, |p| p.status == "changed"),
        same: count(ps, |p| p.status == "same"),
        declarations: sum(map(ps, |p| p.diff.b.declarations)),
        declarations_added: count(decls, |d| d.status == "added"),
        declarations_removed: count(decls, |d| d.status == "removed"),
        declarations_changed: count(decls, |d| d.status == "changed"),
        interface: sum(map(ps, |p| p.diff.counts.interface)),
        structure: sum(map(ps, |p| p.diff.counts.structure)),
        behaviour: sum(map(ps, |p| p.diff.counts.behaviour)),
        changed_packages: changed_packages(ps),
        added_packages: map(
            filter(ps, |p| p.status == "added"),
            |p| {name: p.package, root: p.root, declarations: p.diff.b.declarations},
        ),
        removed_packages: map(
            filter(ps, |p| p.status == "removed"),
            |p| {name: p.package, root: p.root, declarations: p.diff.a.declarations},
        ),
    }
}

// end release
/// A releases block (a code block of the language `releases`) as every release of the book, newest
/// first, each summed up from its record.
fn releases_block(releases: List<Any>, labels: Any) -> Any {
    {kind: "releases", labels: labels, releases: map(reverse(releases), |r| release_summary(r))}
}

/// The rules of the style sheet for the list of releases (releases.css).
data-input releases_css {
    file: "releases.css";
}
