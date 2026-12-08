/// What changed in each release of the tutorial, as its pages list it: a release summed up from its
/// record (`task release`), the semantic difference of each of its packages with the release before
/// it (`entaxis-systems diff --json`) and each of its pages compared by its text. A ````
/// ```releases ```` block of a text becomes the list here (releases_block); it is drawn by the
/// component Releases (pages.spec) and styled by releases.css. Every number a page shows here is
/// computed from the records; no page counts anything by hand.
package tutorial-releases;

/// The record of a release of the tutorial (records/releases/<version>.json, `task release`): its
/// version, the one before (null for the first), its day, the entaxis that compared, every page and
/// every package.
struct ReleaseRecord {
    version: String,
    previous: String?,
    date: String?,
    tool: String,
    pages: List<PageRecord>,
    packages: List<PackageRecord>,
}

/// A page of a release: its file, its title and what became of it (added, removed, changed, same).
struct PageRecord {
    file: String,
    title: String,
    status: String,
}

/// A package of a release: its name, the file of its root, and its difference with the release
/// before as `diff --json` printed it; `status` once summed up (release_summary).
struct PackageRecord {
    package: String,
    file: String,
    diff: Diff,
    status: String?,
}

/// The semantic difference of a package (`entaxis-systems diff --json`): its two sides, the bump it
/// asks for, the counts of differences on each axis and the declarations that differ. The members a
/// release reads; the others are the command's, so it is open.
#[open(true)]
struct Diff {
    a: DiffSide,
    b: DiffSide,
    bump: String?,
    counts: DiffCounts,
    declarations: List<DiffDeclaration>,
}

/// A side of a difference: its operand (`none/...` for a side without the package) and how many
/// declarations it holds.
#[open(true)]
struct DiffSide {
    operand: String,
    declarations: Int?,
}

/// The differences of a package on each axis.
#[open(true)]
struct DiffCounts {
    interface: Int,
    structure: Int,
    behaviour: Int,
}

/// A declaration that differs: its name on each side (none on the side without it), its section,
/// how it differs, the bump it asks for, and its differences on each axis.
#[open(true)]
struct DiffDeclaration {
    a: String?,
    b: String?,
    section: String,
    status: String,
    bump: String?,
    interface: List<DiffItem>,
    structure: List<DiffItem>,
    behaviour: List<DiffItem>,
}

/// One difference of a declaration: its kind, what changed, what it means for a user, the bump it
/// asks for, and the value before and after. A value is of whatever type the changed thing has, so
/// any.
#[open(true)]
struct DiffItem {
    kind: String?,
    what: String?,
    meaning: String?,
    bump: String?,
    before: Any,
    after: Any,
}

/// The words of the list of releases (tutorial_labels, its `releases`). A declaration's status
/// (added, removed, changed) is read by its name.
struct ReleaseLabels {
    released: String,
    after: String,
    first: String,
    computed: String,
    added: String,
    removed: String,
    changed: String,
    interface: String,
    structure: String,
    behaviour: String,
    new_pages: String,
    changed_pages: String,
    removed_pages: String,
    new_packages: String,
    changed_packages: String,
    removed_packages: String,
    values: String,
}

/// The list of releases as a page draws it (component Releases): its words and every release summed
/// up, newest first.
struct ReleaseList {
    kind: String,
    labels: ReleaseLabels,
    releases: List<ReleaseSummary>,
}

/// A release summed up (release_summary).
struct ReleaseSummary {
    version: String,
    previous: String,
    first: Bool,
    date: String,
    tool: String,
    anchor: String,
    bump: String,
    pages_added: List<PageLine>,
    pages_changed: List<PageLine>,
    pages_removed: List<PageLine>,
    changed_packages: List<ChangedPackage>,
    added_packages: List<PackageChip>,
    removed_packages: List<PackageChip>,
}

/// A page of a release as listed: its title and its file.
struct PageLine {
    title: String,
    file: String,
}

/// A changed package as listed: its name, file and bump, its counts of differences and its
/// declarations.
struct ChangedPackage {
    name: String,
    file: String,
    bump: String,
    interface: Int,
    structure: Int,
    behaviour: Int,
    declarations: List<DeclarationSummary>,
}

/// A package added or removed: its name, file, and how many declarations it holds.
struct PackageChip {
    name: String,
    file: String,
    declarations: Int?,
}

/// A declaration that differs, as listed: its name, section, status and bump, its notes, and how
/// many values of its scenarios differ.
struct DeclarationSummary {
    name: String,
    section: String,
    status: String,
    bump: String,
    notes: List<DifferenceNote>,
    values: Int,
}

/// One line of a difference as listed: its axis, kind, what changed, what it means, the bump, and
/// before and after for a scenario's verdict.
struct DifferenceNote {
    axis: String,
    kind: String,
    what: String,
    meaning: String,
    bump: String,
    change: String,
}

/// The rank of a semantic version bump: none, patch, minor, major.
fn bump_rank(bump: String?) -> Int {
    index_of([null, "none", "patch", "minor", "major"], bump)
}

examples bump_rank {
    case(null) => 0;
    case("minor") => 3;
}

/// The larger of two bumps.
fn larger_bump(a: String?, b: String?) -> String? {
    if bump_rank(b) > bump_rank(a) { b } else { a }
}

/// What became of a package in a release: added (nothing before it), removed (nothing after it),
/// changed (a declaration differs) or the same.
fn package_status(p: PackageRecord) -> String {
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
    case({diff: {a: {operand: "none/x.spec"}, b: {operand: "x"}, declarations: []}}) => "added";
    case({diff: {a: {operand: "a/spec/x.spec"}, b: {operand: "x"}, declarations: []}}) => "same";
}

/// The first word of a value a difference reports, at most 60 characters of it. The value is of
/// whatever type the changed thing has (DiffItem), so any.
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
fn difference_note(axis: String, i: DiffItem) -> DifferenceNote {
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
fn declaration_summary(d: DiffDeclaration) -> DeclarationSummary {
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

/// The changed packages of a release, largest bump first, else in the record's order; each with its
/// file, its counts of differences and its declarations.
fn changed_packages(ps: List<PackageRecord>) -> List<ChangedPackage> {
    map(
        sort_by(
            filter(ps, |p| p.status == "changed"),
            |p| (4 - bump_rank(p.diff.bump)) * 1000 + index_of(pluck(ps, "package"), p.package),
        ),
        |p| {
            name: p.package,
            file: p.file,
            bump: default(p.diff.bump, "none"),
            interface: p.diff.counts.interface,
            structure: p.diff.counts.structure,
            behaviour: p.diff.counts.behaviour,
            declarations: map(p.diff.declarations, |d| declaration_summary(d)),
        },
    )
}

/// The pages of a release that were added, changed or removed (`status`), each with its title and
/// file.
fn pages_of(pages: List<PageRecord>, status: String) -> List<PageLine> {
    map(filter(pages, |p| p.status == status), |p| {title: p.title, file: p.file})
}

examples pages_of {
    case(
        [
            {file: "a.md", title: "A", status: "changed"},
            {file: "b.md", title: "B", status: "same"},
        ],
        "changed",
    ) => [{title: "A", file: "a.md"}];
}

// excerpt release
/// A release of the tutorial summed up from its record: its version, the one before, its day, its
/// bump (the largest bump of its packages), the pages added, changed and removed with their titles,
/// the packages added and removed, and every changed package with its declarations and bumps,
/// largest bump first.
fn release_summary(r: ReleaseRecord) -> ReleaseSummary {
    let ps = map(r.packages, |p| put(p, "status", package_status(p)));
    {
        version: r.version,
        previous: default(r.previous, ""),
        first: r.previous == null,
        date: default(r.date, ""),
        tool: r.tool,
        anchor: "release-" + replace(r.version, ".", "-"),
        bump: default(fold(ps, null, |acc, p| larger_bump(acc, p.diff.bump)), "none"),
        pages_added: pages_of(r.pages, "added"),
        pages_changed: pages_of(r.pages, "changed"),
        pages_removed: pages_of(r.pages, "removed"),
        changed_packages: changed_packages(ps),
        added_packages: map(
            filter(ps, |p| p.status == "added"),
            |p| {name: p.package, file: p.file, declarations: p.diff.b.declarations},
        ),
        removed_packages: map(
            filter(ps, |p| p.status == "removed"),
            |p| {name: p.package, file: p.file, declarations: p.diff.a.declarations},
        ),
    }
}

// end release
/// A releases block (a code block of the language `releases`) as every release of the tutorial,
/// newest first, each summed up from its record.
fn releases_block(releases: List<ReleaseRecord>, labels: ReleaseLabels) -> ReleaseList {
    {kind: "releases", labels: labels, releases: map(reverse(releases), |r| release_summary(r))}
}

/// The rules of the style sheet for the list of releases (releases.css).
data-input releases_css {
    file: "releases.css";
}
