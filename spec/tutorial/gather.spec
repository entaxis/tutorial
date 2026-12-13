part tutorial;

/// A chapter of a book in reading order (book_chapters): its file and text, the index of its part,
/// its page name and its number from 1.
#[extends(tutorial-outline::Source)]
struct Chapter {
    part: Int,
    id: String,
    number: Int,
}

/// A package text a recorded text was recorded with: the package and the digest of its text.
struct Recorded {
    package: String,
    digest: String,
}

/// The chapters of a book in reading order, each with its page name (its file without `.md`), the
/// index of its part and its number from 1.
fn book_chapters(book: tutorial-outline::Book) -> List<Chapter> {
    let flat = flatten(
        map(
            range(len(book.parts)),
            |i| map(book.parts[i].chapters, |c| {file: c.file, text: c.text, part: i}),
        ),
    );
    map(
        range(len(flat)),
        |n| merge(flat[n], {id: replace(flat[n].file, ".md", ""), number: n + 1}),
    )
}

/// The start page of a book read as a chapter: the page `index`, in no part (-1), number 0.
fn home_chapter(book: tutorial-outline::Book) -> Chapter {
    merge(book.home, {part: -1, id: "index", number: 0})
}

// excerpt gather
/// What gathering a book finds: a file the outline names that is missing or empty, a markdown file
/// no page reads, two pages of one name, a browser unit of another build than the interpreter, a
/// record of a release the list of releases leaves out, and what the releases and the recorded
/// texts break.
fn gather_findings(book: tutorial-outline::Book) -> List<tutorial-design::Finding> {
    let chapters = book_chapters(book);
    let ids = pluck(chapters, "id");
    let read = [book.home.file] + pluck(chapters, "file");
    map(
        filter([book.home] + chapters, |c| trim(default(c.text, "")) == ""),
        |c| finding("missing-source", c.file, "named by the outline, missing or empty"),
    )
        + map(
            filter(book.files, |f| !contains(read, f)),
            |f| finding("orphan-source", f, "no page reads it"),
        )
        + map(
            filter(
                default(book.release_files, []),
                |f| !contains(map(book.releases, |r| r.version + ".json"), f),
            ),
            |f| finding(
                "unlisted-release",
                f,
                "a record of a release the list of releases leaves out",
            ),
        )
        + map(
            filter(range(len(ids)), |i| index_of(ids, ids[i]) != i),
            |i| finding("duplicate-page", chapters[i].file, "a second page named " + ids[i]),
        )
        + map(
            filter(
                entries(book.runtime.units),
                |e| e.value.expected.by.commit != book.runtime.commit,
            ),
            |e| finding(
                "runner-version",
                e.key,
                "computed by " + e.value.expected.by.commit + ", the module is of "
                    + book.runtime.commit,
            ),
        )
        + release_findings(book.releases, book.runtime)
        + record_findings(book.texts, book.specs)
}

// end gather
/// The packages and digests a recorded text names on its first line (`<package> sha256:<hex>`, one
/// pair or more): the package texts it was recorded with. Empty for a text that names none.
fn provenance(t: String) -> List<Recorded> {
    let first = split(t, "\n")[0];
    if matches_regex(first, "[a-z0-9-]+ sha256:[0-9a-f]{64}(?: [a-z0-9-]+ sha256:[0-9a-f]{64})*") {
        map(
            regex_find_all(first, "([a-z0-9-]+) (sha256:[0-9a-f]{64})"),
            |m| {package: m[1], digest: m[2]},
        )
    } else {
        []
    }
}

examples provenance {
    case(
        "library sha256:2dce3c81dc7ec577325e681e98dad70ed82bdb5a9fac51c09e526f0ace59d3b2\n$ ls\n",
    ) => [
             {
                 package: "library",
                 digest: "sha256:2dce3c81dc7ec577325e681e98dad70ed82bdb5a9fac51c09e526f0ace59d3b2",
             },
         ];
    case("FROM scratch\n") => [];
}

// excerpt record
/// What the recorded texts break: a session recorded with a package text other than the one the
/// world holds now. Its answers might no longer be the package's.
fn record_findings(texts: Map<String, String>,
    specs: Map<String, String>) -> List<tutorial-design::Finding> {
    flatten(
        map(
            entries(texts),
            |e| map(
                filter(
                    provenance(e.value),
                    |p| has(specs, p.package) && sha256(specs[p.package]) != p.digest,
                ),
                |p| finding(
                    "stale-record",
                    e.key,
                    "recorded with " + p.package + " " + slice(p.digest, 7, 19)
                        + ", the world holds "
                        + slice(sha256(specs[p.package]), 7, 19),
                ),
            ),
        ),
    )
}

// end record
/// What the list of the tutorial's releases breaks: a release that does not follow the one listed
/// before it (or names another as its previous), and differences computed by another build than the
/// entaxis release the tutorial is built on: the commit its interpreter module is of, a clean tree.
fn release_findings(rs: List<tutorial-releases::ReleaseRecord>,
    runtime: tutorial-runner::Runtime) -> List<tutorial-design::Finding> {
    map(
        filter(
            range(len(rs)),
            |i| if i == 0 {
                rs[i].previous != null
            } else {
                rs[i].previous != rs[i - 1].version
                    || version_cmp(rs[i].version, rs[i - 1].version) <= 0
            },
        ),
        |i| finding(
            "release-order",
            rs[i].version,
            "names " + default(rs[i].previous, "no release") + " before it, the list "
                + (if i == 0 { "none" } else { rs[i - 1].version }),
        ),
    )
        + map(
            filter(
                rs,
                |r| !startswith(r.tool, "entaxis-systems ")
                    || !contains(r.tool, "(commit " + runtime.commit + " clean,"),
            ),
            |r| finding(
                "release-tool",
                r.version,
                "computed by " + r.tool + ", the tutorial is built on " + runtime.commit,
            ),
        )
}
