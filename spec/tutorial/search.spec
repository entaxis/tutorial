part tutorial;

/// The words the search index leaves out: the common words of English, found in nearly every
/// section.
fn search_stopwords() -> List<String> {
    split(
        "about after again also and any are because been before being both but can could did \
            does each else even every few for from had has have her here his how into its it's \
            just like many may more most much must not now off once one only other our out over \
            own same she should since some such than that the their them then there these they \
            this those through too under until very was way well were what when where which \
            while who why will with would yet you your",
        " ",
    )
}

/// The words a section is found by: every word of its text in lower case, once and sorted, but
/// words of fewer than three letters, the common words, and a word the next one starts with (the
/// script finds a word asked inside another: `check` in `checks`). A word keeps its inner dashes,
/// dots, slashes and underscores, so `check-model`, `library/Shelf` and `entaxis.world.yaml` stay
/// whole.
fn search_words(t: String) -> String {
    let common = search_stopwords();
    let ws = filter(
        set(map(regex_find_all(t, "[A-Za-z0-9_]+(?:['’./-][A-Za-z0-9_]+)*"), |m| lower(m[0]))),
        |w| len(w) > 2 && !contains(common, w),
    );
    join_with(
        map(
            filter(range(len(ws)), |i| i + 1 == len(ws) || !startswith(ws[i + 1], ws[i])),
            |i| ws[i],
        ),
        " ",
    )
}

examples search_words {
    case(
        "The `check-model` command checks library/Shelf and the shelf, in 2 ms; a check.",
    ) => "check-model checks command library/shelf shelf";
}

/// A page as the search index holds it: its file, its title and its sections, each `[anchor,
/// heading, words]`: the top of the page (no anchor; its title, its lead and the text before the
/// first heading), then every heading with the text under it up to the next heading. A code block,
/// a runner, a graph and the list of releases add no words.
fn search_page(p: Any) -> List<Any> {
    let sections = fold(
        p.blocks,
        [{id: "", title: p.title, text: p.title + " " + p.description}],
        |acc, b| if b.kind == "heading" {
            acc + [{id: b.id, title: plain_text(b.runs), text: b.text}]
        } else {
            put(acc, len(acc) - 1, put(last(acc), "text", last(acc).text + " " + block_text(b)))
        },
    );
    [p.path, p.title, map(sections, |s| [s.id, s.title, search_words(s.text)])]
}

examples search_page {
    case(
        {
            path: "a.html",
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
                {kind: "para", runs: [{kind: "text", text: "A shelf lends a copy."}]},
            ],
        },
    ) => [
             "a.html",
             "A",
             [
                 ["", "A", "heading lead"],
                 ["the-lend-step", "The lend step", "copy lends shelf step"],
             ],
         ];
}

/// The search index of the site: every page with its sections, as a script that sets one value; a
/// page from the file system can load a script, not fetch. The bar's script (nav.js) loads it the
/// first time a reader turns to the search.
fn search_index_js(pages: List<Any>) -> String {
    "self.TUTORIAL_SEARCH = " + to_json(map(pages, |p| search_page(p))) + ";\n"
}

/// The script of the bar on top of every page (nav.js): the search and the menu.
data-input nav_js {
    file: "nav.js";
}
