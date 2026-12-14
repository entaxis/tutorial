part tutorial;

/// Members of a book to lay over a small book (small_book): any of a book's but its start page,
/// each left out where the small book keeps its own.
struct BookOver {
    site: tutorial-outline::Site?,
    parts: List<tutorial-outline::BookPart>?,
    files: List<String>?,
    theme: tutorial-design::Theme?,
    specs: Map<String, String>?,
    runtime: tutorial-runner::Runtime?,
    graphs: Map<String, tutorial-charts::GraphDoc>?,
    releases: List<tutorial-releases::ReleaseRecord>?,
    release_files: List<String>?,
    texts: Map<String, String>?,
}

/// The two cards produced by the small book.
fn fixture_nav(title: String) -> tutorial-pages::Nav {
    let book = small_book({}, {});
    navigation(book, map(book_chapters(book), |c| put(parse_page(c, book), "title", title)), 200)
}

/// A miniature edition with the supplied chapter title.
fn card_book(title: String) -> tutorial-outline::Book {
    small_book({"a.md": "# " + title + "\n\nRead the chapter.\n\n## One\n\nText.\n"}, {})
}

/// Two distinct chapters, one of which now resolves to another file.
fn wrong_card_pages() -> List<tutorial-pages::Page> {
    let book = small_book({}, {});
    let chapters = map(book_chapters(book), |c| parse_page(c, book));
    let home = parse_page(home_chapter(book), book);
    [
        put(chapter_page(book, home, chapters, 0, 200), "path", "renamed.html"),
        chapter_page(book, home, chapters, 1, 200),
    ]
}

/// A small book for the scenarios: a start page and two chapters in one part, the good texts with
/// those of `texts` laid over them, then the fields of `over` laid over the book. It reads no
/// package text (`specs` is empty), so `mutants` runs the scenarios that use it.
fn small_book(texts: Map<String, String>, over: BookOver) -> tutorial-outline::Book {
    let t = merge(
        {
            "index.md": "# Home\n\nThe line under the title.\n",
            "a.md": "# A\n\nOn to [the second part of B](b.html#two).\n\n## One\n\nText.\n",
            "b.md": "# B\n\n## Two\n\nBack to [A](a.html).\n",
        },
        texts,
    );
    merge(
        {
            site: tutorial_site(),
            home: {file: "index.md", text: t["index.md"]},
            parts: [
                {
                    title: "One",
                    chapters: [{file: "a.md", text: t["a.md"]}, {file: "b.md", text: t["b.md"]}],
                },
            ],
            files: ["index.md", "a.md", "b.md"],
            theme: theme(),
            specs: {},
            runtime: merge(tutorial_runtime(), {module: "AGFzbQEAAAA="}),
            graphs: tutorial_graphs(),
            releases: tutorial_releases(),
            texts: tutorial_texts(),
        },
        over,
    )
}

/// The texts a small book breaks a rule with, laid over its good texts, by the rule's name; none
/// for a rule a book breaks by another field.
fn breaking_texts(rule: String) -> Map<String, String> {
    default(
        {
            "missing-source": {"a.md": ""},
            untitled: {"b.md": "Text first.\n\n## Two\n"},
            "second-title": {"b.md": "# B\n\n## Two\n\n# Again\n"},
            "skipped-level": {"b.md": "# B\n\n## Two\n\n#### Deep\n"},
            "duplicate-anchor": {"b.md": "# B\n\n## Two\n\n## Two\n"},
            "open-fence": {"b.md": "# B\n\n## Two\n\n```sh\nls\n"},
            "unchecked-spec": {"b.md": "# B\n\n## Two\n\n```spec\nsystem S {}\n```\n"},
            "unknown-excerpt": {"b.md": "# B\n\n## Two\n\n```spec excerpt=library#nowhere\n```\n"},
            "unknown-runner": {"b.md": "# B\n\n## Two\n\n```runner system=library/Nowhere\n```\n"},
            "unknown-file": {"b.md": "# B\n\n## Two\n\n```text file=deploy/nowhere.txt\n```\n"},
            "unknown-graph": {"b.md": "# B\n\n## Two\n\n```graph name=branch keep=7\n```\n"},
            "broken-link": {"a.md": "# A\n\nTo [nowhere](b.html#three).\n"},
            "external-link": {"a.md": "# A\n\nSee [the source](https://example.org/a.html).\n"},
            "external-request": {
                "a.md": "# A\n\nIts mark.\n\n![A mark](https://example.org/a.png)\n",
            },
            "one-action": {"index.md": "# Home\n\nThe line under the title, then [B](b.html).\n"},
            "card-summary": {
                "a.md": "# A\n\n" + join_with(map(range(50), |i| "word"), " ") + " and so on.\n",
            },
        }[rule],
        {},
    )
}

/// The fields other than texts a small book breaks a rule with, laid over the book: its files, its
/// runtime, its records, its releases, its theme or its labels. By the rule's name, or by the
/// book's own name when a rule has two (`pale-accent`: an accent no one sees on the page, a rule
/// low-contrast; `nameless-menu`: a menu button with no name, a rule search-and-menu, beside a
/// search field with no label). A label taken away breaks section-list (the disclosure of a
/// chapter's sections, and the side column of its headings, lose their name), current-chapter (the
/// line naming the chapter loses the word that says so) and named-aside (the side column of
/// chapters loses its name).
fn breaking_fields(name: String) -> BookOver {
    if name == "orphan-source" {
        {files: ["index.md", "a.md", "b.md", "c.md"]}
    } else if name == "duplicate-page" {
        {
            parts: [
                {
                    title: "One",
                    chapters: [{file: "a.md", text: "# A\n"}, {file: "a.md", text: "# A\n"}],
                },
            ],
            files: ["index.md", "a.md"],
        }
    } else if name == "runner-version" {
        {
            runtime: merge(tutorial_runtime(), {module: "AGFzbQEAAAA=", commit: "0000000"}),
            releases: [],
        }
    } else if name == "stale-record" {
        {
            specs: {library: "package library;\n"},
            texts: {
                "records/s.txt": "library \
                    sha256:0000000000000000000000000000000000000000000000000000000000000000\n$ \
                    ls\n",
            },
        }
    } else if name == "release-order" {
        {releases: [tutorial_releases()[0], tutorial_releases()[0]]}
    } else if name == "release-tool" {
        {
            releases: [
                put(
                    tutorial_releases()[0],
                    "tool",
                    "entaxis-systems 0.2.0 (commit a2732e34ff58b8a3cbc0b7a4a4542d93330a2e8f \
                        clean)",
                ),
            ],
        }
    } else if name == "unlisted-release" {
        {release_files: map(tutorial_releases(), |r| r.version + ".json") + ["v9.9.9.json"]}
    } else if name == "low-contrast" {
        {theme: put(theme(), "light", put(theme().light, "muted", [170, 178, 184]))}
    } else if name == "pale-accent" {
        {theme: put(theme(), "light", put(theme().light, "accent", [205, 232, 226]))}
    } else if name == "search-and-menu" {
        {site: put(tutorial_site(), "labels", put(tutorial_labels(), "search", ""))}
    } else if name == "nameless-menu" {
        {site: put(tutorial_site(), "labels", put(tutorial_labels(), "menu", ""))}
    } else if name == "section-list" {
        {site: put(tutorial_site(), "labels", put(tutorial_labels(), "on_this_page", ""))}
    } else if name == "current-chapter" {
        {site: put(tutorial_site(), "labels", put(tutorial_labels(), "here", ""))}
    } else if name == "named-aside" {
        {site: put(tutorial_site(), "labels", put(tutorial_labels(), "contents", ""))}
    } else {
        {}
    }
}

/// The releases of the tutorial and one more after the newest, made up from it: v9.0.0.
fn releases_and_one_more() -> List<tutorial-releases::ReleaseRecord> {
    tutorial_releases() + [
        put(
            put(last(tutorial_releases()), "previous", last(tutorial_releases()).version),
            "version",
            "v9.0.0",
        ),
    ]
}

/// A small book that breaks a rule, by the rule's name (or the book's own, breaking_fields).
fn breaking_book(name: String) -> tutorial-outline::Book {
    small_book(breaking_texts(name), breaking_fields(name))
}
