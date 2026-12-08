part tutorial;

/// A page's text read (parse_page): its file, page name, the index of its part (-1 for the start
/// page) and its number (0 for the start page), its title, its lead, its blocks with every excerpt
/// cut in, the headings to jump to, its words, the digest of its file, and what breaks a rule.
struct ReadPage {
    file: String,
    id: String,
    part: Int,
    number: Int,
    title: String,
    lead: List<tutorial-markdown::Run>,
    blocks: List<tutorial-markdown::Block>,
    toc: List<tutorial-pages::TocEntry>,
    words: Int,
    digest: String,
    findings: List<tutorial-design::Finding>,
}

/// A text as a page shows it: without the line that names what it was recorded with.
fn shown_text(t: String) -> String {
    if len(provenance(t)) == 0 {
        t
    } else {
        join_with(slice(split(t, "\n"), 1, len(split(t, "\n"))), "\n")
    }
}

/// A block with its text cut in: a code block whose info string says `excerpt=<ref>` gets the text
/// it names, one that says `file=<path>` the text of that file of the book.
fn fill_block(b: tutorial-markdown::Block,
    book: tutorial-outline::Book) -> tutorial-markdown::Block {
    if b.kind == "code" && has(b.attrs, "excerpt") {
        put(b, "text", default(excerpt(b.attrs.excerpt, book.specs), b.text))
    } else if b.kind == "code" && has(b.attrs, "file") && has(book.texts, b.attrs.file) {
        put(b, "text", trim(shown_text(book.texts[b.attrs.file])))
    } else {
        b
    }
}

/// What the headings of a text break: no title or a second one, a heading two levels below the one
/// before, two headings of one anchor (or one the pages use: content, chapters, and the search and
/// the menu of the bar on top).
fn heading_findings(file: String, titled: Bool,
    heads: List<tutorial-markdown::Block>) -> List<tutorial-design::Finding> {
    let ids = pluck(heads, "id");
    let levels = [1] + pluck(heads, "level");
    let taken = ["content", "chapters"] + ["site-search", "site-search-results", "site-menu"];
    (if titled { [] } else { [finding("untitled", file, "no level-one heading first")] })
        + map(filter(heads, |h| h.level == 1), |h| finding("second-title", file, h.text))
        + map(
            filter(range(len(heads)), |i| levels[i + 1] > levels[i] + 1),
            |i| finding("skipped-level", file, heads[i].text),
        )
        + map(
            filter(range(len(ids)), |i| index_of(ids, ids[i]) != i || contains(taken, ids[i])),
            |i| finding("duplicate-anchor", file, ids[i]),
        )
}

/// What the code blocks of a text break: a spec example that is not an excerpt, an excerpt that
/// names nothing, a runner of a unit the runtime lacks, a file the book lacks, a graph the records
/// lack.
fn code_findings(file: String, codes: List<tutorial-markdown::Block>,
    book: tutorial-outline::Book) -> List<tutorial-design::Finding> {
    map(
        filter(codes, |b| b.lang == "spec" && !has(b.attrs, "excerpt")),
        |b| finding("unchecked-spec", file, slice(b.text, 0, 40)),
    )
        + map(
            filter(
                codes,
                |b| has(b.attrs, "excerpt") && excerpt(b.attrs.excerpt, book.specs) == null,
            ),
            |b| finding("unknown-excerpt", file, b.attrs.excerpt),
        )
        + map(
            filter(
                codes,
                |b| b.lang == "runner" && !has(book.runtime.units, default(b.attrs.system, "")),
            ),
            |b| finding("unknown-runner", file, default(b.attrs.system, "no system named")),
        )
        + map(
            filter(codes, |b| has(b.attrs, "file") && !has(book.texts, b.attrs.file)),
            |b| finding("unknown-file", file, b.attrs.file),
        )
        + map(
            filter(codes, |b| b.lang == "graph" && graph_named(b.attrs, book.graphs) == null),
            |b| finding("unknown-graph", file, graph_words(b.attrs)),
        )
}

/// What reading a text finds: what its headings break, a fence left open, and what its code blocks
/// break.
fn parse_findings(file: String, read: tutorial-markdown::Markdown, titled: Bool,
    body: List<tutorial-markdown::Block>,
    book: tutorial-outline::Book) -> List<tutorial-design::Finding> {
    heading_findings(file, titled, filter(body, |b| b.kind == "heading"))
        + (if read.open_fence {
            [finding("open-fence", file, "a fence runs to the end")]
        } else {
            []
        })
        + code_findings(file, filter(body, |b| b.kind == "code"), book)
}

// excerpt parse
/// A page's text read, the start page's or a Chapter's: its title (the first block, a level-one
/// heading), its lead (the first paragraph after it), its blocks with every excerpt cut in, the
/// headings to jump to, its words, the digest of its file, and what breaks a rule.
fn parse_page(c: tutorial-outline::Source, book: tutorial-outline::Book) -> ReadPage {
    let r = read_markdown(default(c.text, ""));
    let titled = len(r.blocks) > 0 && r.blocks[0].kind == "heading" && r.blocks[0].level == 1;
    let body = map(
        if titled { slice(r.blocks, 1, len(r.blocks)) } else { r.blocks },
        |b| fill_block(b, book),
    );
    {
        file: c.file,
        id: default(c.id, "index"),
        part: default(c.part, -1),
        number: default(c.number, 0),
        title: if titled { r.blocks[0].text } else { c.file },
        lead: default(find(body, |b| b.kind == "para"), {runs: []}).runs,
        blocks: body,
        toc: map(
            filter(body, |b| b.kind == "heading" && b.level <= 3),
            |h| {id: h.id, text: h.text, level: h.level},
        ),
        words: sum(map(r.blocks, |b| word_count(block_text(b)))),
        digest: slice(sha256(default(c.text, "")), 7, 19),
        findings: parse_findings(c.file, r, titled, body, book),
    }
}
// end parse
