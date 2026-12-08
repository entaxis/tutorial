part tutorial;

/// A section of a page as the search index is made (search_page): its anchor ("" for the top of the
/// page), its heading, its text, and the code terms its paragraphs open with.
struct SectionText {
    id: String,
    title: String,
    text: String,
    subjects: String,
}

/// A section of the index as the bar's script reads it (search_sections): its link, whether it is
/// the top of its page, its heading with the words the outline gives it, its subjects, its text
/// with its subjects, its page's title, and the terms it defines.
struct SearchSection {
    href: String,
    top: Bool,
    name: String,
    subjects: String,
    text: String,
    within: String,
    defines: List<String>,
}

/// The words the search index leaves out, and a query asked as a question drops (UXF-043): the
/// common words of English, found in nearly every section.
fn search_stopwords() -> List<String> {
    split(
        "an as at be by do if in is it me my no of on or so to up we about after again also and \
            any are because been before being both but can could did does each else even every \
            few for from had has have her here his how into its it's just like many may more \
            most much must not now off once one only other our out over own same she should \
            since some such than that the their them then there these they this those through \
            too under until very was way well were what when where which while who why will with \
            would yet you your",
        " ",
    )
}

/// The words a section is found by: every word of its text in lower case, once and sorted, but
/// words of fewer than three letters, the common words, and a word the next one starts with (the
/// script finds a word asked inside another: `check` in `checks`). A word keeps its inner dashes,
/// dots, slashes and underscores, so `check-model`, `library/Shelf` and `entaxis.world.yaml` stay
/// whole.
fn search_word_list(t: String) -> List<String> {
    let common = search_stopwords();
    let ws = filter(
        set(map(regex_find_all(t, "[A-Za-z0-9_]+(?:['’./-][A-Za-z0-9_]+)*"), |m| lower(m[0]))),
        |w| len(w) > 2 && !contains(common, w),
    );
    map(filter(range(len(ws)), |i| i + 1 == len(ws) || !startswith(ws[i + 1], ws[i])), |i| ws[i])
}

/// The words a section is found by, as one text.
fn search_words(t: String) -> String {
    join_with(search_word_list(t), " ")
}

examples search_words {
    case(
        "The `check-model` command checks library/Shelf and the shelf, in 2 ms; a check.",
    ) => "check-model checks command library/shelf shelf";
}

/// What a block names as its subject: a paragraph, or an item of a list, that opens with a code
/// span of one word explains what the span names (`derive-suite` reads the declaration ...). A
/// longer span (a command line, a line of a spec) names more than its subject, and gives none. The
/// text of each such span.
fn search_subjects(b: tutorial-markdown::Drawn) -> String {
    let opens = if b.kind == "para" { [b.runs] } else if b.kind == "list" { b.items } else { [] };
    join_with(
        map(
            filter(
                opens,
                |rs| len(rs) > 0 && rs[0].kind == "code" && !contains(trim(rs[0].text), " "),
            ),
            |rs| rs[0].text,
        ),
        " ",
    )
}

examples search_subjects {
    case(
        {
            kind: "para",
            runs: [
                {kind: "code", text: "derive-suite"},
                {kind: "text", text: " reads the declaration, not "},
                {kind: "code", text: "mutants"},
            ],
        },
    ) => "derive-suite";
    case(
        {
            kind: "list",
            items: [
                [{kind: "code", text: "expect"}, {kind: "text", text: " at the end"}],
                [{kind: "text", text: "A step "}, {kind: "code", text: "lend"}],
                [
                    {kind: "code", text: "operation lend() via http"},
                    {kind: "text", text: " binds"},
                ],
            ],
        },
    ) => "expect";
    case(
        {kind: "para", runs: [{kind: "text", text: "A guard reads "}, {kind: "code", text: "x"}]},
    ) => "";
}

/// Whether a text uses a term: the term as a whole word, in any case, maybe with an s.
fn search_uses(t: String, term: String) -> Bool {
    len(
        regex_find_all(
            lower(t),
            "(^|[^a-z0-9-])" + regex_replace(lower(term), "[^a-z0-9 ]", "") + "s?([^a-z0-9-]|$)",
        ),
    )
        > 0
}

examples search_uses {
    case("Two params and a world.", "param") => true;
    case("A parameter.", "param") => false;
    case("It also has a model checker, `check-model`.", "model checker") => true;
}

/// A section as the search index holds it: `[anchor, heading, words, subjects, defines, also]`. The
/// words of its text but its subjects; its subjects, the words of the code spans its paragraphs
/// open with; the terms of the glossary it is the section to read for; the words a reader searches
/// it by that its text does not hold. The last three are left out from the end while empty. A list,
/// as the bar's script reads it, so each element is of the type its place gives it.
fn search_section(s: SectionText, defines: List<String>, also: String) -> List<Any> {
    let subjects = search_word_list(s.subjects);
    let entry = [
        s.id,
        s.title,
        join_with(filter(search_word_list(s.text), |w| !contains(subjects, w)), " "),
        join_with(subjects, " "),
        defines,
        also,
    ];
    let n = if also != "" {
        6
    } else if len(defines) > 0 {
        5
    } else if len(subjects) > 0 {
        4
    } else {
        3
    };
    slice(entry, 0, n)
}

/// A page as the search index holds it: its file, its title and its sections: the top of the page
/// (no anchor; its title, its lead and the text before the first heading), then every heading with
/// the text under it up to the next heading. A code block, a runner, a graph and the list of
/// releases add no words. A term of the glossary this page explains is defined by its first section
/// that uses it, but on the start page: it names params, contracts, scenarios and the world in one
/// line, and the chapter that explains a term is the section to read for it, so the start page
/// defines none and the search ranks those terms by heading and text alone. `also` gives sections
/// of the book words their text does not hold. A list `[file, title, sections]`, as the bar's
/// script reads it, so each element is of the type its place gives it.
fn search_page(p: tutorial-pages::Page, also: List<tutorial-outline::SearchWords>,
    glossary: List<tutorial-outline::Term>) -> List<Any> {
    let sections = fold(
        p.blocks,
        [{id: "", title: p.title, text: p.title + " " + p.description, subjects: ""}],
        |acc, b| if b.kind == "heading" {
            acc + [{id: b.id, title: plain_text(b.runs), text: b.text, subjects: ""}]
        } else {
            put(
                acc,
                len(acc) - 1,
                {
                    id: last(acc).id,
                    title: last(acc).title,
                    text: last(acc).text + " " + block_text(b),
                    subjects: last(acc).subjects + " " + search_subjects(b),
                },
            )
        },
    );
    let defined = map(
        filter(glossary, |g| default(p.kind, "") != "home" && p.source == "content/" + g.at),
        |g| {
            term: lower(g.term),
            at: find(range(len(sections)), |i| search_uses(sections[i].text, g.term)),
        },
    );
    let words = filter(also, |a| p.source == "content/" + a.file);
    [
        p.path,
        p.title,
        map(
            range(len(sections)),
            |i| search_section(
                sections[i],
                pluck(filter(defined, |d| d.at == i), "term"),
                join_with(pluck(filter(words, |a| a.anchor == sections[i].id), "words"), " "),
            ),
        ),
    ]
}

examples search_page {
    case(
        {
            path: "a.html",
            source: "content/a.md",
            title: "A",
            description: "The lead.",
            blocks: [
                {kind: "para", runs: [{kind: "text", text: "Before any heading."}]},
                {
                    kind: "heading",
                    level: 2,
                    text: "The `lend` step",
                    id: "the-lend-step",
                    runs: [
                        {kind: "text", text: "The "},
                        {kind: "code", text: "lend"},
                        {kind: "text", text: " step"},
                    ],
                },
                {kind: "code", lang: "sh", text: "ls -la"},
                {
                    kind: "para",
                    runs: [
                        {kind: "code", text: "lend"},
                        {kind: "text", text: " counts one more copy out."},
                    ],
                },
            ],
        },
        [{file: "a.md", anchor: "the-lend-step", words: "borrow"}],
        [{term: "Copy", at: "a.md"}, {term: "lead", at: "b.md"}],
    ) => [
             "a.html",
             "A",
             [
                 ["", "A", "heading lead"],
                 [
                     "the-lend-step",
                     "The lend step",
                     "copy counts step",
                     "lend",
                     ["copy"],
                     "borrow",
                 ],
             ],
         ];
}

/// The search index of the book's pages: each page with its sections, by the words the outline
/// gives sections (`tutorial_search_words`) and the glossary (`tutorial_glossary`); each page a
/// list whose elements are of the type their place gives them (search_page).
fn search_index(pages: List<tutorial-pages::Page>, also: List<tutorial-outline::SearchWords>,
    glossary: List<tutorial-outline::Term>) -> List<List<Any>> {
    map(pages, |p| search_page(p, also, glossary))
}

/// The search index of the site: every page with its sections, as a script that sets one value; a
/// page from the file system can load a script, not fetch. The bar's script (nav.js) loads it the
/// first time a reader turns to the search.
fn search_index_js(pages: List<tutorial-pages::Page>) -> String {
    "self.TUTORIAL_SEARCH = " + to_json(
        search_index(pages, tutorial_search_words(), tutorial_glossary()),
    )
        + ";\nself.TUTORIAL_SEARCH_COMMON = "
        + to_json(search_stopwords())
        + ";\n"
}

/// A field of a section of the index, or `none` where the index leaves it out. A section is a list
/// whose elements are of the type their place gives them (search_section), so a field is any.
fn search_field(s: List<Any>, i: Int, none: Any) -> Any {
    if len(s) > i { s[i] } else { none }
}

/// The sections of an index as the bar's script reads them: the anchor, whether it is the top of
/// its page, the heading with the words the outline gives it, the subjects, the text (its words and
/// its subjects), the page's title, the terms it defines. Each page of the index is a list whose
/// elements are of the type their place gives them (search_page).
fn search_sections(index: List<List<Any>>) -> List<SearchSection> {
    flatten(
        map(
            index,
            |p| map(
                p[2],
                |s| {
                    href: if s[0] == "" { p[0] } else { p[0] + "#" + s[0] },
                    top: s[0] == "",
                    name: lower(s[1] + " " + search_field(s, 5, "")),
                    subjects: " " + search_field(s, 3, "") + " ",
                    text: " " + s[2] + " " + search_field(s, 3, "") + " ",
                    within: lower(p[1]),
                    defines: search_field(s, 4, []),
                },
            ),
        ),
    )
}

/// A section's score for the words asked: each word in its heading or the words the outline gives
/// it (8), as a code term one of its paragraphs opens with (6), as a word of its text (4), inside a
/// word of its text (2), in its page's title (1); 0 when one word is in none. The section that
/// defines the term asked, by the glossary, goes ahead of every other (32).
fn search_score(s: SearchSection, asked: List<String>) -> Int {
    let ns = map(asked, |w| search_word_score(s, w));
    let phrase = join_with(asked, " ");
    if len(asked) == 0 || any(ns, |n| n == 0) {
        0
    } else {
        sum(ns) + (if s.top { 1 } else { 0 })
            + (if any(s.defines, |t| phrase == t || phrase == t + "s") { 32 } else { 0 })
    }
}

/// A word's part of a section's score (search_score): in its heading or the words the outline gives
/// it 8, an opening code term 6, a word of its text 4, inside a word of its text 2, in its page's
/// title 1, else 0.
fn search_word_score(s: SearchSection, w: String) -> Int {
    if contains(s.name, w) {
        8
    } else if contains(s.subjects, " " + w + " ") {
        6
    } else if contains(s.text, " " + w + " ") {
        4
    } else if contains(s.text, w) {
        2
    } else if contains(s.within, w) {
        1
    } else {
        0
    }
}

/// A section's score when no section holds every word asked (UXF-059): 100 for each word it holds,
/// then the words' parts of the score; 0 when it holds none. A question with one word the tutorial
/// never uses ("how does the model checker work") still finds the sections that hold the others.
fn search_part_score(s: SearchSection, asked: List<String>) -> Int {
    let ns = map(asked, |w| search_word_score(s, w));
    100 * len(filter(ns, |n| n > 0)) + sum(ns)
}

/// The hits of a search: the sections found, best first, equal scores in the order of the index.
/// The words asked are the runs of letters, digits and `_./'’-` of the query in lower case, of
/// two characters or more, the common words left out unless the query holds nothing else (a
/// question: "what is a scenario" asks "scenario", UXF-043). When no section holds every word, the
/// sections that hold the most of them, by search_part_score (UXF-059). The bar's script (nav.js)
/// answers the same way, with the common words the index script carries. The index as search_index
/// gives it, each page a list whose elements are of the type their place gives them.
fn search_find(index: List<List<Any>>, q: String) -> List<String> {
    let all = filter(map(regex_find_all(lower(q), "[a-z0-9_./'’-]+"), |m| m[0]), |w| len(w) > 1);
    let meant = filter(all, |w| !contains(search_stopwords(), w));
    let asked = if len(meant) > 0 { meant } else { all };
    let ss = search_sections(index);
    let found = filter(
        map(range(len(ss)), |i| {i: i, href: ss[i].href, n: search_score(ss[i], asked)}),
        |f| f.n > 0,
    );
    let some = if len(found) > 0 || len(asked) < 2 {
        []
    } else {
        filter(
            map(range(len(ss)), |i| {i: i, href: ss[i].href, n: search_part_score(ss[i], asked)}),
            |f| f.n > 0,
        )
    };
    pluck(sort_by(found + some, |f| f.i - f.n * 100000), "href")
}

/// The first hit of each search of the pages, "" where nothing is found, with the words of the
/// outline and the glossary of the site: what Enter in the bar's search opens.
fn search_firsts(pages: List<tutorial-pages::Page>, qs: List<String>) -> List<String> {
    let index = search_index(pages, tutorial_search_words(), tutorial_glossary());
    map(qs, |q| default(first(search_find(index, q)), ""))
}

examples search_firsts {
    case(
        [
            {
                path: "index.html",
                source: "content/index.md",
                title: "Systems you can check, run and build",
                description: "Entaxis is a language for describing systems.",
                blocks: [
                    {
                        kind: "heading",
                        level: 2,
                        text: "Before you start",
                        id: "before-you-start",
                        runs: [{kind: "text", text: "Before you start"}],
                    },
                    {
                        kind: "para",
                        runs: [
                            {
                                kind: "text",
                                text: "You need a release of entaxis unpacked on your machine. \
                                    Releases are published at ",
                            },
                            {kind: "code", text: "https://github.com/entaxis/entaxis/releases"},
                            {kind: "text", text: ", one archive for Linux and one for macOS."},
                        ],
                    },
                ],
            },
            {
                path: "entaxis-and-lean.html",
                source: "content/entaxis-and-lean.md",
                title: "Entaxis and Lean",
                description: "Where entaxis differs from a proof assistant.",
                blocks: [
                    {
                        kind: "heading",
                        level: 2,
                        text: "Side by side",
                        id: "side-by-side",
                        runs: [{kind: "text", text: "Side by side"}],
                    },
                    {
                        kind: "para",
                        runs: [{kind: "text", text: "What you install: a prover, or a language."}],
                    },
                ],
            },
            {
                path: "developer-tools.html",
                source: "content/developer-tools.md",
                title: "Developer tools",
                description: "The tools around the language.",
                blocks: [
                    {
                        kind: "heading",
                        level: 2,
                        text: "Editors",
                        id: "editors",
                        runs: [{kind: "text", text: "Editors"}],
                    },
                    {
                        kind: "para",
                        runs: [
                            {
                                kind: "text",
                                text: "Install the extension; getting started takes a minute \
                                    once it is started.",
                            },
                        ],
                    },
                ],
            },
        ],
        ["install", "installation", "download", "getting started"],
    ) => [
             "index.html#before-you-start",
             "index.html#before-you-start",
             "index.html#before-you-start",
             "index.html#before-you-start",
         ];
    case(
        [
            {
                path: "functions-and-unknowns.html",
                source: "content/functions-and-unknowns.md",
                title: "Functions and unknowns",
                description: "A function computes a value.",
                blocks: [
                    {
                        kind: "heading",
                        level: 2,
                        text: "Unknown is not true",
                        id: "unknown-is-not-true",
                        runs: [{kind: "text", text: "Unknown is not true"}],
                    },
                    {
                        kind: "para",
                        runs: [
                            {
                                kind: "text",
                                text: "A guard that reads an unknown is refused. The two audits, ",
                            },
                            {kind: "code", text: "derive-suite"},
                            {kind: "text", text: " and "},
                            {kind: "code", text: "mutants"},
                            {kind: "text", text: ", explore what the scenarios leave out."},
                        ],
                    },
                ],
            },
            {
                path: "scenarios-and-tests.html",
                source: "content/scenarios-and-tests.md",
                title: "Scenarios and tests",
                description: "A scenario is a run of a system written down.",
                blocks: [
                    {
                        kind: "heading",
                        level: 2,
                        text: "The scenarios a declaration obliges",
                        id: "the-scenarios-a-declaration-obliges",
                        runs: [{kind: "text", text: "The scenarios a declaration obliges"}],
                    },
                    {
                        kind: "para",
                        runs: [
                            {kind: "code", text: "derive-suite"},
                            {kind: "text", text: " reads the declaration, not the scenarios."},
                        ],
                    },
                    {
                        kind: "heading",
                        level: 2,
                        text: "Which rules no scenario pins",
                        id: "which-rules-no-scenario-pins",
                        runs: [{kind: "text", text: "Which rules no scenario pins"}],
                    },
                    {
                        kind: "para",
                        runs: [
                            {kind: "code", text: "mutants"},
                            {kind: "text", text: " changes one thing in an operation at a time."},
                        ],
                    },
                ],
            },
            {
                path: "the-state-space.html",
                source: "content/the-state-space.md",
                title: "The state space",
                description: "Every state a system can reach.",
                blocks: [
                    {
                        kind: "heading",
                        level: 2,
                        text: "Explore: runs to a depth",
                        id: "explore-runs-to-a-depth",
                        runs: [{kind: "text", text: "Explore: runs to a depth"}],
                    },
                    {kind: "para", runs: [{kind: "text", text: "A search to depth 6."}]},
                ],
            },
        ],
        ["derive-suite", "mutants", "mutant", "explore"],
    ) => [
             "scenarios-and-tests.html#the-scenarios-a-declaration-obliges",
             "scenarios-and-tests.html#which-rules-no-scenario-pins",
             "scenarios-and-tests.html#which-rules-no-scenario-pins",
             "the-state-space.html#explore-runs-to-a-depth",
         ];
    case(
        [
            {
                path: "index.html",
                kind: "home",
                source: "content/index.md",
                title: "Systems you can check, run and build",
                description: "Entaxis is a language for describing systems.",
                blocks: [
                    {
                        kind: "heading",
                        level: 2,
                        text: "What you will learn",
                        id: "what-you-will-learn",
                        runs: [{kind: "text", text: "What you will learn"}],
                    },
                    {
                        kind: "list",
                        items: [
                            [
                                {
                                    kind: "text",
                                    text: "What a system is: its params, its contracts, and the \
                                        runs that test it (scenarios).",
                                },
                            ],
                            [
                                {
                                    kind: "text",
                                    text: "What the commands do with a world, the packages \
                                        loaded together.",
                                },
                            ],
                        ],
                    },
                ],
            },
            {
                path: "what-is-entaxis.html",
                kind: "chapter",
                source: "content/what-is-entaxis.md",
                title: "What entaxis is",
                description: "A language for describing systems.",
                blocks: [
                    {
                        kind: "heading",
                        level: 2,
                        text: "A world, checked before it runs",
                        id: "a-world-checked-before-it-runs",
                        runs: [{kind: "text", text: "A world, checked before it runs"}],
                    },
                    {
                        kind: "para",
                        runs: [{kind: "text", text: "A world is the packages loaded together."}],
                    },
                ],
            },
            {
                path: "scenarios-and-tests.html",
                kind: "chapter",
                source: "content/scenarios-and-tests.md",
                title: "Scenarios and tests",
                description: "A scenario is a run of a system written down.",
                blocks: [],
            },
        ],
        [
            "scenario",
            "world",
            "what is a scenario",
            "how is a world checked",
            "how fast is a world checked",
        ],
    ) => [
             "scenarios-and-tests.html",
             "what-is-entaxis.html#a-world-checked-before-it-runs",
             "scenarios-and-tests.html",
             "what-is-entaxis.html#a-world-checked-before-it-runs",
             "what-is-entaxis.html#a-world-checked-before-it-runs",
         ];
}

/// The script of the bar on top of every page (nav.js): the search and the menu.
data-input nav_js {
    file: "nav.js";
}
