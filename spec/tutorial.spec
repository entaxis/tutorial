/// The production of the tutorial: from its book (the outline with the text of every file it names)
/// to the files of the site, in six stages run in order: gather, parse, compose, render, inspect,
/// publish. Each stage records what breaks a rule as a finding; publish is refused while one is
/// open, by the rule's name, so a missing page, a broken link, an unchecked example or an
/// unreadable colour is never written. The scenario `publish` is the tutorial itself; the other
/// scenarios hold each rule to a small book that breaks it.
///
/// This file holds the stages, the contract, the system and its rules (the refusals of publish).
/// The functions each stage calls are in the parts beside it, in tutorial/: gather.spec, parse.spec
/// and excerpts.spec, compose.spec, render.spec, inspect.spec; findings.spec holds what every stage
/// shares, fixtures.spec the small books of the scenarios.
package tutorial;
use design-science, html, tutorial-markdown, tutorial-design, tutorial-pages, tutorial-outline,
    tutorial-runner, tutorial-charts, tutorial-releases, entaxis-ui, entaxis-ui-web;

source wcag21 = "Web Content Accessibility Guidelines 2.1, W3C Recommendation 2018-06-05, \
    https://www.w3.org/TR/WCAG21/: success criterion 1.4.3 Contrast (Minimum), level AA, 4.5:1 \
    for text; success criterion 1.4.11 Non-text Contrast, level AA, 3:1 for a graphic and for \
    what shows the state of a control.";

source ui_heuristics = "The heuristics the UI rounds of this tutorial review the site against \
    (ux/rounds/R-01/review-heuristics.md): 15, readable in every theme, key data at 14 px or \
    more.";

/// Producing a static site from markdown, as a process of stages.
domain tutorial-production within design-science::design-process;

/// The stages of a production, in the order they run.
enum Stage { planned, gathered, parsed, composed, rendered, inspected, published }

/// What a reader can count on from a published site: its files were written by a production with no
/// finding open.
#[domain(tutorial-production), operations(["publish"])]
contract publishable {
    guarantee len(keys(state.files)) == 0 || len(state.findings) == 0;
}

/// One production of the site. Its stages run in order, each refused out of order; each records the
/// findings of its rules; publish is refused while a finding is open, by the rule's name, and only
/// then are there files.
#[domain(tutorial-production)]
system Production {
    params {
        /// Words a reader reads in a minute, for the minutes a chapter takes.
        #[source(tuned)]
        wpm: Int = 200;
        /// The least contrast of text and its ground.
        #[source(wcag21)]
        least_contrast: Number = 4.5;
        /// The least contrast of a mark that is no text (a focus ring, the start of a state graph)
        /// and its ground.
        #[source(wcag21)]
        least_contrast_mark: Number = 3;
        /// The least size of text, in CSS pixels at the browser's own root size of 16.
        #[source(ui_heuristics)]
        least_text_size: Number = 14;
    }

    state {
        stage: Stage = "planned";
        original_cards: Bool = false;
        book: tutorial-outline::Book? = null;
        home: ReadPage? = null;
        chapters: List<ReadPage> = [];
        nav: tutorial-pages::Nav? = null;
        pages: List<tutorial-pages::Page> = [];
        edition: ReaderEdition? = null;
        drafts: Map<String, String> = {};
        findings: List<tutorial-design::Finding> = [];
        files: Map<String, String> = {};
    }

    invariant len(keys(state.files)) == 0 || state.stage == "published";
    invariant all(state.findings, |f| contains(pluck(rules(), "rule"), f.rule));
    invariant all(state.findings, |f| found_in_time(f, state.stage));

    #[aggregate(last)]
    measure pages = len(state.pages);

    #[aggregate(last)]
    measure words = sum(map(state.chapters, |c| c.words));

    #[aggregate(last)]
    measure findings = len(state.findings);

    #[aggregate(last)]
    measure files = len(keys(state.files));

    port site: offers publishable;

    // excerpt stages
    /// Take the book: the outline with the text of every file it names.
    operation gather(book: tutorial-outline::Book) {
        require state.stage == "planned" else out-of-order;
        update {
            book: book,
            findings: gather_findings(book),
            stage: "gathered",
        }
    }

    /// Read every text into blocks.
    operation parse() {
        let home = parse_page(home_chapter(state.book), state.book);
        let chapters = map(book_chapters(state.book), |c| parse_page(c, state.book));
        require state.stage == "gathered" else out-of-order;
        update {
            chapters: chapters,
            findings: state.findings + home.findings + flatten(pluck(chapters, "findings")),
            home: home,
            stage: "parsed",
        }
    }

    /// Put the pages in order: the start page, then the chapters, each with its part, its
    /// neighbours and the list of chapters.
    operation compose() {
        require state.stage == "parsed" else out-of-order;
        update {
            nav: navigation(state.book, state.chapters, params.wpm),
            pages: [home_page(state.book, state.home)]
                + map(
                    range(len(state.chapters)),
                    |i| chapter_page(state.book, state.home, state.chapters, i, params.wpm),
                ),
            stage: "composed",
        }
    }

    /// Draw every page and the style sheet, as drafts.
    operation render() {
        let edition = reader_edition(state.pages, state.nav);
        require state.stage == "composed" else out-of-order;
        require all(
                    flatten(pluck(state.nav.parts, "chapters")),
                    |c| trim(c.title) != "",
                ) else unnamed-card;
        require card_route_problems(state.pages, state.nav) == [] else invalid-card-route;
        require state.original_cards || all(
                    flatten(pluck(state.nav.parts, "chapters")),
                    |c| valid_card(c),
                ) else invalid-card;
        // The source stages already name duplicate pages and anchors. Their scenarios inspect
        // drafts to preserve the original diagnostic, and publish refuses the invalid book.
        require !no_finding(state.findings, "duplicate-page")
                    || !no_finding(state.findings, "duplicate-anchor")
                    || supported_edition(edition) else unsupported-page;
        update {
            drafts: site_files(
                edition,
                put(state.nav, "original_cards", state.original_cards),
                state.book.theme,
                state.book.runtime,
            ),
            edition: if len(state.findings) == 0 { edition } else { null },
            stage: "rendered",
        }
    }

    /// Hold the drafts to the rules of a page, and the theme to its contrast.
    operation inspect() {
        require state.stage == "rendered" else out-of-order;
        update {
            findings: state.findings + inspect_findings(
                state.drafts,
                state.book.theme,
                params.least_contrast,
                params.least_contrast_mark,
                params.least_text_size,
            ),
            stage: "inspected",
        }
    }

    // excerpt refusals
    /// Make the drafts the site; refused while a finding is open, by its rule.
    operation publish() {
        require state.stage == "inspected" else out-of-order;
        /// gather: every file the outline names holds text
        require no_finding(state.findings, "missing-source") else missing-source;
        /// gather: every markdown file is read by a page
        require no_finding(state.findings, "orphan-source") else orphan-source;
        /// gather: no two pages share a name
        require no_finding(state.findings, "duplicate-page") else duplicate-page;
        /// parse: a text starts with its title, a level-one heading
        require no_finding(state.findings, "untitled") else untitled;
        /// parse: a text has one title
        require no_finding(state.findings, "second-title") else second-title;
        /// parse: a heading is one level below the one before, at most
        require no_finding(state.findings, "skipped-level") else skipped-level;
        /// parse: no two headings of a page share an anchor
        require no_finding(state.findings, "duplicate-anchor") else duplicate-anchor;
        /// parse: every code fence is closed
        require no_finding(state.findings, "open-fence") else open-fence;
        /// parse: every spec example is cut from a package of the world
        require no_finding(state.findings, "unchecked-spec") else unchecked-spec;
        /// parse: every excerpt names a package and a region it has
        require no_finding(state.findings, "unknown-excerpt") else unknown-excerpt;
        /// parse: every runner names a browser unit the runtime holds
        require no_finding(state.findings, "unknown-runner") else unknown-runner;
        /// gather: every browser unit was computed by the build its interpreter module is of
        require no_finding(state.findings, "runner-version") else runner-version;
        /// parse: every file a block shows is a text of the book
        require no_finding(state.findings, "unknown-file") else unknown-file;
        /// gather: every recorded session is of the package text the world holds now
        require no_finding(state.findings, "stale-record") else stale-record;
        /// parse: every graph names a state graph of the records, and params it was built with
        require no_finding(state.findings, "unknown-graph") else unknown-graph;
        // excerpt release-rules
        /// gather: every release follows the one before it in the list, and names it
        require no_finding(state.findings, "release-order") else release-order;
        /// gather: every release was compared by the entaxis release the tutorial is built on
        require no_finding(state.findings, "release-tool") else release-tool;
        /// gather: every record of a release of this tutorial is in the list of releases
        require no_finding(state.findings, "unlisted-release") else unlisted-release;
        // end release-rules
        /// inspect: every link reaches a page and an anchor that exist
        require no_finding(state.findings, "broken-link") else broken-link;
        /// inspect: no page links to another host
        require no_finding(state.findings, "external-link") else external-link;
        /// inspect: no page or style sheet loads from another host
        require no_finding(state.findings, "external-request") else external-request;
        /// inspect: a page holds no script text; every script it loads is a file of the site
        require no_finding(state.findings, "script") else script;
        /// inspect: every page has one h1
        require no_finding(state.findings, "one-title") else one-title;
        /// inspect: no link a keyboard can reach is hidden from screen readers
        require no_finding(state.findings, "hidden-focus") else hidden-focus;
        /// inspect: every code block takes the keyboard's focus, so a block that scrolls can be
        /// read
        require no_finding(state.findings, "code-focus") else code-focus;
        /// inspect: the style sheet holds every declaration a fix of the UI rounds rests on
        require no_finding(state.findings, "layout") else layout;
        /// inspect: text stands out from its ground by 4.5:1, other marks by 3:1, in both schemes
        require no_finding(state.findings, "low-contrast") else low-contrast;
        /// inspect: every code block has a Copy button a keyboard reaches, named for what it
        /// copies, with a live region that says it copied, and its page loads copy.js
        require no_finding(state.findings, "copy-control") else copy-control;
        /// inspect: the start page offers one next step, the first chapter, and puts every other
        /// text after the list of chapters
        require no_finding(state.findings, "one-action") else one-action;
        /// inspect: every chapter card shows its summary whole: sentences that fit, never cut off
        require no_finding(state.findings, "card-summary") else card-summary;
        /// inspect: the style sheet sets no text under 14 px
        require no_finding(state.findings, "small-type") else small-type;
        /// inspect: every page's bar on top holds a labelled search field and a named menu button
        require no_finding(state.findings, "search-and-menu") else search-and-menu;
        /// inspect: a chapter with sections offers them in a disclosure at its top, shown where the
        /// column of its headings is gone
        require no_finding(state.findings, "section-list") else section-list;
        /// inspect: a chapter's bar on top names the chapter, its number and its title, shown where
        /// the list of chapters is in the menu
        require no_finding(state.findings, "current-chapter") else current-chapter;
        /// inspect: every side landmark of a page has a name
        require no_finding(state.findings, "named-aside") else named-aside;
        /// inspect: no animation runs without end unless the reader started it: a control turned
        /// on, a run going
        require no_finding(state.findings, "endless-motion") else endless-motion;
        /// inspect: every state graph's labels render at 14 px or more on a phone, and a graph
        /// wider than a phone's canvas scrolls by keyboard
        require no_finding(state.findings, "graph-label") else graph-label;
        /// inspect: no link or button a keyboard reaches is drawn at opacity 0 while it has the
        /// focus
        require no_finding(state.findings, "focus-visible") else focus-visible;
        /// inspect: every cell of a table names its column, so a row can stand as its cells on a
        /// phone
        require no_finding(state.findings, "table-labels") else table-labels;
        update {
            files: state.drafts,
            stage: "published",
        }
    }

    // end refusals
    // end stages
    // excerpt publish
    /// The tutorial itself: its book gathered from content/, no stage with a finding, every page
    /// written.
    scenario publish {
        // excerpt production-run
        step gather(book: tutorial_book());
        step parse();
        step compose();
        step render();
        step inspect();
        step publish();
        // end production-run
        expect {
            state.findings == [];
            state.edition.schema == "entaxis:pages/1";
            pluck(pluck(state.edition.pages, "page"), "path") == pluck(state.pages, "path");
            pluck(state.edition.pages[0].root.children[2].children, "id")
                == ["introduction", "chapters", "closing"];
            all(
                slice(state.edition.pages, 1, len(state.edition.pages)),
                |v| matching_next(v)
                    && pluck(v.root.children[2].children, "id") == ["rail", "content", "outline"]
                    && pluck(v.root.children[2].children[1].children, "id")
                        == ["article", "neighbours"],
            );
            contains(state.files["index.html"], "data-eui=\"chapter\"");
            contains(state.files["style.css"], ".eui-card");
            keys(state.files)
                == ["index.html"] + map(state.chapters, |c| c.id + ".html")
                    + ["style.css", "mark.svg"]
                    + ["nav.js", "search-index.js"]
                    + ["runner/runner.js", "runner/units.js", "runner/module.js"]
                    + ["copy.js"];
        }
    }

    // end publish
    /// The original card build keeps its original markup and omits the portable style.
    scenario original-cards {
        given { original_cards: true }
        step gather(book: tutorial_book());
        step parse();
        step compose();
        step render();
        step inspect();
        step publish();
        expect {
            state.findings == [];
            contains(
                state.files["index.html"],
                "<li data-eui-id=\"item-" + state.nav.parts[0].chapters[0].id
                    + "\"><a class=\"card\"",
            );
            !contains(state.files["index.html"], "data-eui=");
            !contains(state.files["style.css"], ".eui-card");
        }
    }

    /// UI201. A chapter without a usable accessible name cannot be published.
    #[given_with({nav: fixture_nav("   ")})]
    scenario unnamed-card {
        given { stage: "composed" }
        step render() refused(unnamed-card);
        expect {
            state.drafts == {} && state.files == {};
        }
    }

    /// C03. No page exists for either card.
    #[given_with({nav: fixture_nav("A")})]
    scenario missing-card-route {
        given { stage: "composed" }
        step render() refused(invalid-card-route);
        expect {
            card_route_problems(state.pages, state.nav)
                == ["unmapped-chapter", "unmapped-chapter"];
            state.drafts == {} && state.files == {};
        }
    }

    /// A valid but different page is not the destination either.
    #[given_with({nav: fixture_nav("A"), pages: wrong_card_pages()})]
    scenario conflicting-card-route {
        given { stage: "composed" }
        step render() refused(invalid-card-route);
        expect {
            card_route_problems(state.pages, state.nav) == ["chapter-path-mismatch"];
            state.edition == null && state.drafts == {} && state.files == {};
        }
    }

    /// C02. A title remains data both as text and inside the link label.
    #[steps_of(a-good-book-is-published)]
    #[given_with({book: card_book("\"><img src=x onerror=alert(1)> & 'chapter'")})]
    scenario hostile-label {
        expect {
            contains(state.files["index.html"], "&lt;img src=x onerror=alert(1)&gt;");
            !contains(state.files["index.html"], "<img src=x");
        }
    }

    /// A01. Mixed-direction content retains the native order of its words.
    #[steps_of(a-good-book-is-published)]
    #[given_with({
        book: card_book(
            "فهم مساحة الحالات في Entaxis وكيفية استكشاف كل \
                انتقال ممكن والتحقق من نتائج العمليات \
                المختلفة",
        )
    })]
    scenario translated-label {
        expect {
            contains(state.files["index.html"], "فهم مساحة الحالات في Entaxis");
        }
    }

    /// L05. A title with no word boundaries must still fit at double text scale.
    #[steps_of(a-good-book-is-published)]
    #[given_with({
        book: card_book("AnUnbrokenChapterNameWithNoSpacesOrHyphensToAllowAnyOrdinaryLineBreaksAtAll")
    })]
    scenario unbroken-label {
        expect {
            contains(state.files["index.html"], "AnUnbrokenChapterName");
        }
    }

    /// The small book breaks no rule and is published.
    #[given_with({book: small_book({}, {})})]
    scenario a-good-book-is-published {
        step gather(book: state.book);
        step parse();
        step compose();
        step render();
        step inspect() expect { state.findings == []; };
        step publish();
        expect {
            keys(state.files)
                == ["index.html", "a.html", "b.html", "style.css", "mark.svg"]
                    + ["nav.js", "search-index.js"];
            contains(state.files["a.html"], "<h2 id=\"one\">");
            state.nav.first.href == "a.html";
            contains(state.files["search-index.js"], "[\"one\",\"One\",\"text\"]");
        }
    }

    // excerpt rule-cases
    /// A small book that breaks a rule is refused at publish by the rule's name, and the stage that
    /// finds the break records where. A case names its book when a rule has two (`book`).
    #[cases([
        {rule: "missing-source", found: ["missing-source a.md", "untitled a.md"]},
        {rule: "orphan-source", found: ["orphan-source c.md"]},
        {rule: "duplicate-page", found: ["duplicate-page a.md"]},
        {rule: "untitled", found: ["untitled b.md"]},
        {rule: "second-title", found: ["second-title b.md"]},
        {rule: "skipped-level", found: ["skipped-level b.md"]},
        {rule: "duplicate-anchor", found: ["duplicate-anchor b.md"]},
        {rule: "open-fence", found: ["open-fence b.md"]},
        {rule: "unchecked-spec", found: ["unchecked-spec b.md"]},
        {rule: "unknown-excerpt", found: ["unknown-excerpt b.md"]},
        {rule: "unknown-runner", found: ["unknown-runner b.md"]},
        {rule: "runner-version", found: ["runner-version library/LibraryInBrowser"]},
        {rule: "unknown-file", found: ["unknown-file b.md"]},
        {rule: "stale-record", found: ["stale-record records/s.txt"]},
        {rule: "unknown-graph", found: ["unknown-graph b.md"]},
        {rule: "release-order", found: ["release-order v0.1.0"]},
        {rule: "release-tool", found: ["release-tool v0.1.0"]},
        {rule: "unlisted-release", found: ["unlisted-release v9.9.9.json"]},
        {rule: "broken-link", found: ["broken-link a.html"]},
        {rule: "external-link", found: ["external-link a.html"]},
        {rule: "external-request", found: ["external-request a.html"]},
        {
            rule: "low-contrast",
            found: [
                "low-contrast theme light",
                "low-contrast theme light",
                "low-contrast theme light",
            ],
        },
        {
            rule: "low-contrast",
            book: "pale-accent",
            found: [
                "low-contrast theme light",
                "low-contrast theme light",
                "low-contrast theme light",
            ],
        },
        {rule: "one-action", found: ["one-action index.html"]},
        {rule: "card-summary", found: ["card-summary index.html"]},
        {
            rule: "search-and-menu",
            found: [
                "search-and-menu index.html",
                "search-and-menu a.html",
                "search-and-menu b.html",
            ],
        },
        {
            rule: "search-and-menu",
            book: "nameless-menu",
            found: [
                "search-and-menu index.html",
                "search-and-menu a.html",
                "search-and-menu b.html",
            ],
        },
        {
            rule: "section-list",
            found: [
                "section-list a.html",
                "named-aside a.html",
                "section-list b.html",
                "named-aside b.html",
            ],
        },
        {rule: "current-chapter", found: ["current-chapter a.html", "current-chapter b.html"]},
        {rule: "named-aside", found: ["named-aside a.html", "named-aside b.html"]},
    ])]
    scenario a-broken-rule-is-refused {
        // excerpt rule-test
        step gather(book: breaking_book(default(case.book, case.rule)));
        step parse();
        step compose();
        step render();
        step inspect() expect { map(state.findings, |f| f.rule + " " + f.at) == case.found; };
        step publish() refused expect { result.refused == case.rule; };
        expect {
            state.files == {};
        }
        // end rule-test
    }

    // end rule-cases
    /// Every stage is refused before the one ahead of it has run.
    scenario stages-run-in-order {
        step parse() refused(out-of-order);
        step publish() refused(out-of-order);
        step gather(book: small_book({}, {}));
        step gather(book: small_book({}, {})) refused(out-of-order);
        step compose() refused(out-of-order);
        step render() refused(out-of-order);
        step inspect() refused(out-of-order);
        expect {
            state.stage == "gathered" && state.book.files == ["index.md", "a.md", "b.md"];
        }
    }

    /// A heading slug may end in the word used for a section link.
    #[steps_of(a-good-book-is-published)]
    #[given_with({
        book: small_book({"b.md": "# B\n\n## Two\n\nOne.\n\n## Two jump\n\nTwo.\n"}, {})
    })]
    scenario distinct-heading-links {
        expect {
            contains(state.files["b.html"], "href=\"#two\"");
            contains(state.files["b.html"], "href=\"#two-jump\"");
        }
    }

    /// A page with a runner of a unit the runtime holds is published with the runner's files, and
    /// only that page loads its script.
    #[steps_of(a-good-book-is-published)]
    #[given_with({
        book: small_book(
            {"b.md": "# B\n\n## Two\n\n```runner system=library/LibraryInBrowser\n```\n"},
            {},
        )
    })]
    scenario a-runner-is-published {
        expect {
            contains(state.files["b.html"], "<details><summary class=\"runner-name\">");
            has(state.files, "runner/runner.js") && has(state.files, "runner/units.js")
                && has(state.files, "runner/module.js");
            contains(state.files["b.html"], "<script src=\"runner/runner.js\"");
            !contains(state.files["a.html"], "runner/runner.js");
        }
    }

    /// A graph block is drawn from its record: every state, the one that breaks the invariant
    /// marked, the steps of the counterexample marked.
    #[steps_of(a-good-book-is-published)]
    #[given_with({
        book: small_book({"b.md": "# B\n\n## Two\n\n```graph name=branch keep=0\n```\n"}, {})
    })]
    scenario a-state-graph-is-drawn {
        expect {
            contains(state.files["b.html"], "<svg");
            len(regex_find_all(state.files["b.html"], "<circle class=\"sg-node")) == 12;
            contains(state.files["b.html"], "sg-node sg-bad sg-on");
        }
    }

    /// A releases block lists every release of the tutorial, newest first, each with the titles of
    /// its pages.
    #[steps_of(a-good-book-is-published)]
    #[given_with({
        book: small_book(
            {"b.md": "# B\n\n## Two\n\n```releases\n```\n"},
            {releases: releases_and_one_more()},
        )
    })]
    scenario the-releases-are-listed {
        expect {
            index_of(state.files["b.html"], "id=\"release-v9-0-0\"")
                < index_of(state.files["b.html"], "id=\"release-v0-1-0\"");
            contains(state.files["b.html"], "How this tutorial is made");
        }
    }

    /// A block naming a file of the book shows that file, without the line that names what it was
    /// recorded with.
    #[steps_of(a-good-book-is-published)]
    #[given_with({
        book: small_book(
            {"b.md": "# B\n\n## Two\n\n```text file=records/deploy/shelf-session.txt\n```\n"},
            {},
        )
    })]
    scenario a-file-is-shown {
        expect {
            contains(state.files["b.html"], "docker restart shelf");
            !contains(state.files["b.html"], "library sha256:");
        }
    }

    /// A code span is drawn as a chip: one word as it is, several as their words with the spaces
    /// between them, so the style sheet breaks a chip at its spaces only.
    #[steps_of(a-good-book-is-published)]
    #[given_with({
        book: small_book(
            {"b.md": "# B\n\n## Two\n\nRefused `none-left` by `entaxis-systems check-model`.\n"},
            {},
        )
    })]
    scenario a-code-span-keeps-its-words {
        expect {
            contains(state.files["b.html"], "<code class=\"chip\">none-left</code>");
            contains(
                state.files["b.html"],
                "<code class=\"chip-words\"><span>entaxis-systems</span> \
                    <span>check-model</span></code>",
            );
        }
    }
}
