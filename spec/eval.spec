/// The walkthrough: a reader who knows nothing of entaxis reads the tutorial from its first page to
/// its last, and after each page says what they learned, what they did not understand, what they
/// would ask, which words were new, and whether they would go on. The reader is a model, Claude,
/// run through Claude Code's command line in one session, so it reads each page after the ones
/// before. The pages are the book the production publishes, read the way the production reads them;
/// each is given to the reader as text. The answers are held to a schema and summed up into a
/// report: the feedback the next version of the tutorial starts from.
package tutorial-eval;
layer world;
use design-science, boundary, tutorial, tutorial-outline, tutorial-markdown, tutorial-charts,
    tutorial-releases, claude-code;

/// Having a page read by a reader it was written for, and hearing what they made of it.
domain tutorial-evaluation within design-science::design-process;

/// Who reads a walkthrough (ev_readers): what they know, what they do not know, what they want from
/// the tutorial, and how they read.
struct Persona {
    knows: List<String>,
    does_not_know: List<String>,
    wants: String,
    reads: List<String>,
}

/// A page of the reading script as the reader gets it (ev_pages): its place in the flow, its file,
/// title and part, its text, its prose, and its prose without code spans and links (the words it
/// uses itself).
struct ScriptPage {
    n: Int,
    file: String,
    title: String,
    part: String,
    text: String,
    prose: String,
    terms: String,
}

/// What the reader answers after a page, as ev_schema asks it: their thoughts, what each section
/// taught them, what they learned, what stopped them and why, their questions, the words they did
/// not know, what they could do now, how well they understood the page, and whether they would go
/// on.
struct Answer {
    thoughts: String,
    sections: List<SectionAnswer>,
    learned: List<String>,
    unclear: List<Unclear>,
    questions: List<String>,
    unknown_terms: List<String>,
    could_do_now: List<String>,
    confidence: Int,
    continue: Bool,
}

/// What the reader made of a section of a page.
struct SectionAnswer {
    section: String,
    learned: List<String>,
    unclear: List<String>,
    confidence: Int,
}

/// What stopped the reader, and why.
struct Unclear {
    what: String,
    why: String,
}

/// An answer kept with the page it is about: its place in the flow and its title.
#[extends(Answer)]
struct Observation {
    n: Int,
    title: String,
}

/// A word and the page it is about: used there before the page that explains it (ev_early_terms),
/// or never explained to the reader (ev_unresolved).
struct TermUse {
    term: String,
    page: String,
}

/// The measures of the text of a flow (ev_text_kpis).
struct TextKpis {
    words: Int,
    words_per_sentence: Number,
    long_sentence_share: Number,
    early_terms: Int,
}

/// The label of a walkthrough's measures (Reader, save-history): its round, flow and reader, and
/// the measures of the text it read.
#[extends(TextKpis)]
struct WalkLabel {
    round: String,
    flow: String,
    reader: String,
}

/// A walkthrough summed up (ev_report, records/eval/walkthrough.json): the pages read, the cost,
/// the mean confidence, the hard pages, the pages after which the reader would stop (every page,
/// then before the last; a report written before round r3 has the first only), the words never
/// explained, what the reader could do at the end, and every page's answer.
struct WalkReport {
    pages: Int,
    cost_usd: Number,
    confidence: Number,
    hard: List<String>,
    would_stop: List<String>,
    stops_before_end: List<String>?,
    unresolved: List<TermUse>,
    could_do_at_end: List<String>,
    per_page: List<PageAnswer>,
}

/// A page's answer as a report keeps it.
struct PageAnswer {
    n: Int,
    title: String,
    confidence: Int,
    unclear: List<Unclear>,
    questions: List<String>,
    unknown_terms: List<String>,
    learned: List<String>,
    thoughts: String,
}

/// The measures of a walkthrough (ev_kpis): pages, confidence, hard pages, stops before the end,
/// and per page the words never explained, the unclear points and the questions; what the reader
/// could do at the end, and the cost.
struct Kpis {
    pages: Int,
    confidence: Number,
    hard_pages: Int,
    stops_before_end: Int,
    unexplained_per_page: Number,
    unclear_per_page: Number,
    questions_per_page: Number,
    could_do_at_end: Int,
    cost_usd: Number,
}

/// A row of records/eval/kpis.json: the label and the measures of one walkthrough (WalkLabel and
/// Kpis). A row of the first rounds lacks the measures of the text, and counts `would_stop` (every
/// page after which the reader would stop) where a later one counts `stops_before_end`.
struct KpiRow {
    round: String,
    flow: String,
    reader: String,
    pages: Int,
    confidence: Number,
    hard_pages: Int,
    would_stop: Int?,
    stops_before_end: Int?,
    unexplained_per_page: Number,
    unclear_per_page: Number,
    questions_per_page: Number,
    could_do_at_end: Int,
    cost_usd: Number,
    words: Int?,
    words_per_sentence: Number?,
    long_sentence_share: Number?,
    early_terms: Int?,
}

/// What a measure should reach (ev_targets): its name, and a floor or a ceiling.
struct Target {
    kpi: String,
    at_least: Number?,
    at_most: Number?,
}

/// A file a reader wrote, and whether the write succeeded.
struct Saved {
    path: String,
    ok: Bool,
}

// excerpt reader
/// How every reader reads, whoever they are.
fn ev_reading() -> List<String> {
    [
        "the pages they are given, in that order, each one once",
        "the prose closely, code blocks in passing unless the prose sends them there",
        "without running anything: they have no entaxis installed while reading",
        "pictures and interactive parts only as the text that describes them",
    ]
}

/// The readers a walkthrough can be read by, by name: what each brings, what they do not know, and
/// what they want from the tutorial.
fn ev_readers() -> Map<String, Persona> {
    {
        "app-developer": {
            knows: [
                "programs in Python and JavaScript for a living",
                "uses Git, a shell and Docker every day",
                "has written unit tests, has never proved anything about a program",
                "reads JSON and YAML",
            ],
            does_not_know: [
                "entaxis: has never heard the name",
                "Lean or any other proof assistant",
                "formal methods: model checking, temporal logic, state spaces",
                "the words of systems engineering",
            ],
            wants: "to decide whether entaxis is worth an afternoon, and to know how to write \
                and check a small system of their own",
            reads: ev_reading(),
        },
        "ops-engineer": {
            knows: [
                "runs services in containers and on Kubernetes for a living",
                "writes YAML, shell scripts and some Go",
                "has written integration tests and alerts, never a model of a service",
                "reads HTTP traces and logs",
            ],
            does_not_know: [
                "entaxis: has never heard the name",
                "proof assistants and formal methods",
                "modelling languages of any kind",
            ],
            wants: "to decide whether entaxis can describe the services they run and deploy one, \
                and to get one running in a container",
            reads: ev_reading(),
        },
        "formal-methods": {
            knows: [
                "has written specifications for a model checker and proofs in a proof assistant",
                "knows CTL and LTL, state spaces, fairness and bounded search",
                "programs in a functional language",
                "uses Git and a shell",
            ],
            does_not_know: [
                "entaxis: has never heard the name",
                "containers, HTTP services and how they are deployed",
                "the words of systems engineering",
            ],
            wants: "to judge what entaxis checks and what it does not, compared with the methods \
                they know, and whether its checks can be trusted",
            reads: ev_reading(),
        },
    }
}

// end reader
// excerpt flows
/// The flows a walkthrough can follow, by name: the pages read, in order, by their files. An empty
/// flow is every page in the order of the book.
fn ev_flows() -> Map<String, List<String>> {
    {
        book: [],
        "build-first": [
            "index.md",
            "what-is-entaxis.md",
            "a-first-system.md",
            "contracts-and-parts.md",
            "functions-and-unknowns.md",
            "scenarios-and-tests.md",
            "the-state-space.md",
            "entaxis-and-lean.md",
            "what-you-can-do.md",
            "developer-tools.md",
            "run-it-in-your-browser.md",
            "deploy-a-web-service.md",
            "a-page-and-two-containers.md",
            "how-this-site-is-made.md",
            "what-changed.md",
        ],
        "quick-start": [
            "index.md",
            "a-first-system.md",
            "scenarios-and-tests.md",
            "the-state-space.md",
            "deploy-a-web-service.md",
        ],
        ops: [
            "index.md",
            "what-is-entaxis.md",
            "a-first-system.md",
            "deploy-a-web-service.md",
            "a-page-and-two-containers.md",
            "developer-tools.md",
        ],
    }
}

/// The pages of a flow out of the pages of the script, numbered in the flow's order.
fn ev_flow(pages: List<ScriptPage>, files: List<String>) -> List<ScriptPage> {
    if len(files) == 0 {
        pages
    } else {
        map(range(len(files)), |i| merge(find(pages, |p| p.file == files[i]), {n: i + 1}))
    }
}

examples ev_flow {
    case(
        [{n: 1, file: "a.md"}, {n: 2, file: "b.md"}],
        [],
    ) => [{n: 1, file: "a.md"}, {n: 2, file: "b.md"}];
    case([{n: 1, file: "a.md"}, {n: 2, file: "b.md"}], ["b.md"]) => [{n: 1, file: "b.md"}];
}

// end flows
/// The instructions the model reads before the first page: who it is, how it reads, and how it
/// answers.
fn ev_system(r: Persona) -> String {
    "You are a person reading a tutorial, page by page, in order. You are not an assistant and \
        you do not help anyone: you read and you say honestly what you made of each page.\n\nWho \
        you are:\n- "
        + join_with(r.knows, "\n- ")
        + "\n\nWhat you do not know:\n- "
        + join_with(r.does_not_know, "\n- ")
        + "\n\nWhat you want: "
        + r.wants
        + "\n\nHow you read:\n- "
        + join_with(r.reads, "\n- ")
        + "\n\nRules:\n- Know only what the pages so far have told you and what you knew before. \
            Do not use anything else you may know about entaxis or its tools.\n- When a word, a \
            construct or a step is not explained by the time you meet it, say so: name it, and \
            say why it stops you.\n- Say what you could do now, with what you have read, without \
            help.\n- Speak as yourself, in the first person, plainly.\n- Answer each page with \
            the JSON object the schema asks for, nothing else."
}

// excerpt schema
/// What the reader answers after each page, as a JSON schema: their thoughts, what each section
/// taught them, what stopped them and why, their questions, the words they did not know, what they
/// could do now, how well they understood the page, and whether they would go on (Answer). A JSON
/// schema is a document of the JSON Schema standard, its members by keyword, each of the type its
/// keyword gives it, so any.
fn ev_schema() -> Any {
    let strings = {type: "array", items: {type: "string"}};
    let score = {type: "integer", minimum: 1, maximum: 5};
    {
        type: "object",
        additionalProperties: false,
        required: [
            "thoughts",
            "sections",
            "learned",
            "unclear",
            "questions",
            "unknown_terms",
            "could_do_now",
            "confidence",
            "continue",
        ],
        properties: {
            thoughts: {
                type: "string",
                description: "what went through your head, 2 to 5 sentences",
            },
            sections: {
                type: "array",
                items: {
                    type: "object",
                    additionalProperties: false,
                    required: ["section", "learned", "unclear", "confidence"],
                    properties: {
                        section: {type: "string"},
                        learned: strings,
                        unclear: strings,
                        confidence: score,
                    },
                },
            },
            learned: strings,
            unclear: {
                type: "array",
                items: {
                    type: "object",
                    additionalProperties: false,
                    required: ["what", "why"],
                    properties: {what: {type: "string"}, why: {type: "string"}},
                },
            },
            questions: strings,
            unknown_terms: {
                type: "array",
                items: {type: "string"},
                description: "words or constructs this page used that you did not know and that \
                    neither this page nor an earlier one explained",
            },
            could_do_now: strings,
            confidence: score,
            continue: {type: "boolean"},
        },
    }
}

// end schema
/// Inline text as the reader gets it: code in backticks, everything else as its text.
fn ev_runs(rs: List<tutorial-markdown::Run>) -> String {
    join_with(
        map(rs, |r| if r.kind == "code" { "`" + r.text + "`" } else { default(r.text, "") }),
        "",
    )
}

examples ev_runs {
    case(
        [{kind: "text", text: "Run "}, {kind: "code", text: "test"}, {kind: "text", text: "."}],
    ) => "Run `test`.";
}

/// A declaration of a release's changed package as the page lists it: what it is, its name, how it
/// changed and the bump it asks for, then each note: what changed, what it means for a user, and a
/// verdict's before and after.
fn ev_declaration_text(d: tutorial-releases::DeclarationSummary) -> String {
    d.section + " " + d.name + " " + d.status + " (" + d.bump + ")"
        + (if len(d.notes) == 0 {
            ""
        } else {
            ": " + join_with(
                map(
                    d.notes,
                    |n| n.what + (if n.meaning == "" { "" } else { ", " + n.meaning })
                        + (if n.change == "" { "" } else { " " + n.change }),
                ),
                ", ",
            )
        })
}

examples ev_declaration_text {
    case(
        {
            section: "system",
            name: "Shelf",
            status: "changed",
            bump: "major",
            notes: [{what: "operation lend removed", meaning: "narrows", change: ""}],
        },
    ) => "system Shelf changed (major): operation lend removed, narrows";
}

/// The items of a release of one kind in words: what they are, then each; nothing when there are
/// none.
fn ev_items(label: String, items: List<String>) -> String {
    if len(items) == 0 { "" } else { " " + label + ": " + join_with(items, ", ") + "." }
}

examples ev_items {
    case("Pages added", ["A (a.md)", "B (b.md)"]) => " Pages added: A (a.md), B (b.md).";
    case("Pages removed", []) => "";
}

/// Pages of a release in words: each title with its file.
fn ev_page_texts(pages: List<tutorial-releases::PageLine>) -> List<String> {
    map(pages, |p| p.title + " (" + p.file + ")")
}

/// A release of the tutorial as the page lists it, in words: its version, day and the release
/// before, its bump, the pages added, changed and removed with their titles, the packages added and
/// removed, and each changed package with its bump and its declarations.
fn ev_release_text(r: tutorial-releases::ReleaseSummary) -> String {
    "[Release " + r.version + (if r.date == "" { "" } else { " of " + r.date })
        + (if r.first { ", the first" } else { ", after " + r.previous })
        + "; bump "
        + r.bump
        + "."
        + ev_items("Pages added", ev_page_texts(r.pages_added))
        + ev_items("Pages changed", ev_page_texts(r.pages_changed))
        + ev_items("Pages removed", ev_page_texts(r.pages_removed))
        + ev_items("Packages added", pluck(r.added_packages, "name"))
        + ev_items("Packages removed", pluck(r.removed_packages, "name"))
        + (if len(r.changed_packages) == 0 {
            ""
        } else {
            " Packages changed:" + join_with(
                map(
                    r.changed_packages,
                    |p| "\n- " + p.name + " (" + p.bump + "): "
                        + join_with(map(p.declarations, |d| ev_declaration_text(d)), "; "),
                ),
                "",
            )
        })
        + "]"
}

/// A row of a table as the reader gets it: each cell's text between bars.
fn ev_row(cells: List<List<tutorial-markdown::Run>>) -> String {
    "| " + join_with(map(cells, |c| ev_runs(c)), " | ") + " |"
}

/// The line under a table's head, for a table of n columns.
fn ev_rule(n: Int) -> String {
    "|" + join_with(map(range(n), |i| "---"), "|") + "|"
}

/// A drawing of a state graph in words: the system and its params, the counts, the axes, the
/// actions, and each property's verdict with its path.
fn ev_graph_text(b: tutorial-charts::Drawing) -> String {
    "[A drawing: the reachable states of " + b.system
        + (if b.params == "" { "" } else { " with " + b.params })
        + ": "
        + b.counts
        + ". "
        + b.axes
        + ". Each state is a circle labelled with its values; each move an arrow coloured by its \
            action: "
        + join_with(pluck(b.legend, "name"), ", ")
        + ". "
        + join_with(
            map(
                b.verdicts,
                |v| "Property " + v.property + " (" + v.formula + "): " + v.verdict + " " + v.note
                    + (if v.steps == "" { "" } else { "; its path: " + v.steps }),
            ),
            ". ",
        )
        + ".]"
}

/// A block of a page as the reader gets it: text as text, code as a fenced block, and a drawing or
/// an interactive part as the words that describe it.
fn ev_block_text(b: tutorial-markdown::Drawn) -> String {
    if b.kind == "heading" {
        join_with(map(range(b.level), |i| "#"), "") + " " + b.text
    } else if b.kind == "para" {
        ev_runs(b.runs)
    } else if b.kind == "code" {
        "```" + b.lang + "\n" + b.text + "\n```"
    } else if b.kind == "list" {
        join_with(
            map(
                range(len(b.items)),
                |i| (if b.ordered { str(i + 1) + ". " } else { "- " }) + ev_runs(b.items[i]),
            ),
            "\n",
        )
    } else if b.kind == "quote" {
        join_with(
            map(
                b.paras,
                |p| "> " + (if b.tone == "" { "" } else { upper(b.tone) + ": " }) + ev_runs(p),
            ),
            "\n",
        )
    } else if b.kind == "table" {
        join_with([ev_row(b.head), ev_rule(len(b.head))] + map(b.rows, |row| ev_row(row)), "\n")
    } else if b.kind == "runner" {
        "[An interactive panel in the page: it runs the scenarios of " + b.system + " ("
            + join_with(pluck(b.scenarios, "name"), ", ")
            + ") on the interpreter compiled to WebAssembly and marks each the same as the \
                command line or not; buttons take the steps "
            + join_with(pluck(b.controls, "name"), " and ")
            + " and show the state of the parts after each.]"
    } else if b.kind == "graph" {
        ev_graph_text(b)
    } else if b.kind == "releases" {
        join_with(map(b.releases, |r| ev_release_text(r)), "\n")
    } else {
        "---"
    }
}

examples ev_block_text {
    case(
        {
            kind: "table",
            head: [[{kind: "text", text: "Layer"}], [{kind: "text", text: "Holds"}]],
            rows: [[[{kind: "text", text: "kernel"}], [{kind: "code", text: "check"}]]],
        },
    ) => "| Layer | Holds |\n|---|---|\n| kernel | `check` |";
}

// excerpt pages
/// The pages in reading order, each as the reader gets it: the start page, then every chapter with
/// its part, read and composed as the production reads and composes them.
fn ev_pages(book: tutorial-outline::Book) -> List<ScriptPage> {
    let read = [parse_page(home_chapter(book), book)]
        + map(book_chapters(book), |c| parse_page(c, book));
    map(
        range(len(read)),
        |i| {
            n: i + 1,
            file: read[i].file,
            title: read[i].title,
            part: if i == 0 { "Start" } else { book.parts[read[i].part].title },
            text: "# " + read[i].title + "\n\n" + join_with(
                map(read[i].blocks, |b| ev_block_text(expand_block(b, book))),
                "\n\n",
            ),
            prose: ev_prose(read[i].blocks, false),
            terms: ev_prose(read[i].blocks, true),
        },
    )
}

// end pages
/// Inline text as prose: with words_only, without code spans and the text of links, so only the
/// words a page uses itself are left.
fn ev_prose_runs(rs: List<tutorial-markdown::Run>, words_only: Bool) -> String {
    if words_only {
        join_with(
            map(filter(rs, |r| r.kind != "code" && r.kind != "link"), |r| default(r.text, "")),
            "",
        )
    } else {
        ev_runs(rs)
    }
}

/// The prose of a page: its paragraphs, list items and notes, one per line, without headings, code
/// blocks, tables or drawings.
fn ev_prose(blocks: List<tutorial-markdown::Block>, words_only: Bool) -> String {
    join_with(
        flatten(
            map(
                blocks,
                |b| if b.kind == "para" {
                    [ev_prose_runs(b.runs, words_only)]
                } else if b.kind == "list" {
                    map(b.items, |it| ev_prose_runs(it, words_only))
                } else if b.kind == "quote" {
                    map(b.paras, |p| ev_prose_runs(p, words_only))
                } else {
                    []
                },
            ),
        ),
        "\n",
    )
}

/// The sentences of a text: code spans and version numbers count as one word each, so their dots
/// end no sentence.
fn ev_sentences(prose: String) -> List<String> {
    let plain = regex_replace(regex_replace(prose, "`[^`]*`", "code"), "[0-9]+(\\.[0-9]+)+", "N");
    filter(
        map(regex_find_all(plain, "[^.!?\\n]+[.!?]*"), |m| trim(m[0])),
        |s| len(ev_words(s)) > 0,
    )
}

examples ev_sentences {
    case(
        "Run `entaxis-systems check`. Release 0.3.0 has it!\nA list item",
    ) => ["Run code.", "Release N has it!", "A list item"];
}

/// The words of a sentence.
fn ev_words(s: String) -> List<List<String>> {
    regex_find_all(s, "[A-Za-z0-9][A-Za-z0-9'-]*")
}

/// The words the tutorial explains, each with the page that explains it (`tutorial_glossary`, which
/// the search reads too): a page before that one that uses the word uses it before the reader could
/// know it.
fn ev_glossary() -> List<tutorial-outline::Term> {
    tutorial_glossary()
}

/// Whether a text uses a term: the term as a whole word, in any case.
fn ev_uses(prose: String, term: String) -> Bool {
    len(
        regex_find_all(
            lower(prose),
            "(^|[^a-z0-9-])" + regex_replace(lower(term), "[^a-z0-9 ]", "") + "s?([^a-z0-9-]|$)",
        ),
    )
        > 0
}

examples ev_uses {
    case("Two params and a world.", "param") => true;
    case("A parameter.", "param") => false;
    case("The model checker runs.", "model checker") => true;
}

/// The terms of the glossary a flow uses before the page that explains them: each with the page.
fn ev_early_terms(pages: List<ScriptPage>) -> List<TermUse> {
    flatten(
        map(
            filter(ev_glossary(), |g| any(pages, |p| p.file == g.at)),
            |g| map(
                filter(
                    slice(pages, 0, index_of(pluck(pages, "file"), g.at)),
                    |p| ev_uses(default(p.terms, p.prose), g.term),
                ),
                |p| {term: g.term, page: p.file},
            ),
        ),
    )
}

/// The measures of the text of a flow: its words and sentences, the share of sentences over 30
/// words, and how often a word is used before the page that explains it.
fn ev_text_kpis(pages: List<ScriptPage>) -> TextKpis {
    let sentences = flatten(map(pages, |p| ev_sentences(p.prose)));
    let lengths = map(sentences, |s| len(ev_words(s)));
    let n = if len(lengths) == 0 { 1 } else { len(lengths) };
    {
        words: sum(lengths),
        words_per_sentence: ev_2(sum(lengths) / n),
        long_sentence_share: ev_2(len(filter(lengths, |l| l > 30)) / n),
        early_terms: len(ev_early_terms(pages)),
    }
}

/// What the reader is given for one page: where they are, the page, and what to answer.
fn ev_prompt(p: ScriptPage, total: Int) -> String {
    "Page " + str(p.n) + " of " + str(total) + ", part " + p.part + ": " + p.title + "\n\n"
        + p.text
        + "\n\n---\nYou have read page "
        + str(p.n)
        + ". Say what you made of it, as the schema asks."
}

/// The words a reader did not know on one page and that neither that page's lessons nor a later
/// page's mention: the words the tutorial never explained to them.
fn ev_unresolved(obs: List<Observation>) -> List<TermUse> {
    flatten(
        map(
            range(len(obs)),
            |i| map(
                filter(
                    obs[i].unknown_terms,
                    |t| !any(
                        slice(obs, i, len(obs)),
                        |o| any(o.learned, |l| contains(lower(l), lower(t))),
                    ),
                ),
                |t| {term: t, page: obs[i].title},
            ),
        ),
    )
}

examples ev_unresolved {
    case(
        [
            {title: "A", unknown_terms: ["CTL", "port"], learned: []},
            {title: "B", unknown_terms: [], learned: ["a port joins two systems"]},
        ],
    ) => [{term: "CTL", page: "A"}];
    case([{title: "A", unknown_terms: ["CTL"], learned: ["CTL: A is every path"]}]) => [];
}

// excerpt report
/// The walkthrough summed up: per page how well it was understood, what stopped the reader and what
/// they asked; the pages read with confidence 2 or less; the pages after which the reader would
/// stop; the words never explained; and what the reader could do at the end.
fn ev_report(obs: List<Observation>, cost: Number) -> WalkReport {
    {
        pages: len(obs),
        cost_usd: cost,
        confidence: if len(obs) == 0 { 0 } else { sum(pluck(obs, "confidence")) / len(obs) },
        hard: map(filter(obs, |o| o.confidence <= 2), |o| o.title),
        would_stop: map(filter(obs, |o| !o["continue"]), |o| o.title),
        stops_before_end: map(
            filter(slice(obs, 0, max(len(obs) - 1, 0)), |o| !o["continue"]),
            |o| o.title,
        ),
        unresolved: ev_unresolved(obs),
        could_do_at_end: if len(obs) == 0 { [] } else { last(obs).could_do_now },
        per_page: map(
            obs,
            |o| {
                n: o.n,
                title: o.title,
                confidence: o.confidence,
                unclear: o.unclear,
                questions: o.questions,
                unknown_terms: o.unknown_terms,
                learned: o.learned,
                thoughts: o.thoughts,
            },
        ),
    }
}

// end report
// excerpt kpis
/// A number to two decimals.
fn ev_2(x: Number) -> Number {
    round(x * 100) / 100
}

/// The measures of one walkthrough that say how good the tutorial was for its reader. Counts of
/// what stopped the reader are per page read, so flows of different lengths compare.
fn ev_kpis(r: WalkReport) -> Kpis {
    let n = if r.pages == 0 { 1 } else { r.pages };
    {
        pages: r.pages,
        confidence: ev_2(r.confidence),
        hard_pages: len(r.hard),
        stops_before_end: len(r.stops_before_end),
        unexplained_per_page: ev_2(len(r.unresolved) / n),
        unclear_per_page: ev_2(sum(map(r.per_page, |p| len(p.unclear))) / n),
        questions_per_page: ev_2(sum(map(r.per_page, |p| len(p.questions))) / n),
        could_do_at_end: len(r.could_do_at_end),
        cost_usd: ev_2(r.cost_usd),
    }
}

/// What each measure should reach: a floor or a ceiling.
fn ev_targets() -> List<Target> {
    [
        {kpi: "confidence", at_least: 4},
        {kpi: "hard_pages", at_most: 0},
        {kpi: "stops_before_end", at_most: 0},
        {kpi: "unexplained_per_page", at_most: 1.3},
        {kpi: "unclear_per_page", at_most: 1.7},
        {kpi: "questions_per_page", at_most: 1.3},
        {kpi: "could_do_at_end", at_least: 5},
        {kpi: "words_per_sentence", at_most: 20},
        {kpi: "long_sentence_share", at_most: 0.1},
        {kpi: "early_terms", at_most: 5},
    ]
}

/// Whether one measure of a walkthrough reaches its target.
fn ev_met(k: KpiRow, t: Target) -> Bool {
    if !has(k, t.kpi) {
        false
    } else if has(t, "at_least") {
        k[t.kpi] >= t.at_least
    } else {
        k[t.kpi] <= t.at_most
    }
}

examples ev_met {
    case({confidence: 4.2}, {kpi: "confidence", at_least: 4}) => true;
    case({stops_before_end: 1}, {kpi: "stops_before_end", at_most: 0}) => false;
}

/// The measures of every walkthrough recorded, as a markdown table: a row per walkthrough, each
/// value marked when it reaches its target.
fn ev_kpi_table(history: List<KpiRow>) -> String {
    "| round | flow | reader | pages | " + join_with(pluck(ev_targets(), "kpi"), " | ")
        + " | met | USD |\n|"
        + join_with(map(range(len(ev_targets()) + 6), |i| "---"), "|")
        + "|\n"
        + join_with(
            map(
                history,
                |h| "| " + h.round + " | " + h.flow + " | " + h.reader + " | " + str(h.pages)
                    + " | "
                    + join_with(
                        map(
                            ev_targets(),
                            |t| (if has(h, t.kpi) { str(h[t.kpi]) } else { "–" })
                                + (if ev_met(h, t) { " ✓" } else { "" }),
                        ),
                        " | ",
                    )
                    + " | "
                    + str(len(filter(ev_targets(), |t| ev_met(h, t))))
                    + "/"
                    + str(len(ev_targets()))
                    + " | "
                    + str(h.cost_usd)
                    + " |",
            ),
            "\n",
        )
        + "\n"
}

/// Where a walkthrough writes its report: the book read by the app developer is the walkthrough;
/// every other flow and reader has a file of its own.
fn ev_walk_path(flow: String, reader: String) -> String {
    if flow == "book" && reader == "app-developer" {
        "records/eval/walkthrough.json"
    } else {
        "records/eval/walks/" + flow + "--" + reader + ".json"
    }
}

// end kpis
/// US dollars to the cent, as a reader writes them.
fn ev_dollars(x: Number) -> String {
    str(round(x * 100) / 100)
}

examples ev_dollars {
    case(0.45277059999999997) => "0.45";
    case(3) => "3";
}

/// The report as markdown, the text a writer of the tutorial reads.
fn ev_markdown(r: WalkReport) -> String {
    "## The last walkthrough of the book\n\n" + str(r.pages) + " pages read, mean confidence "
        + str(r.confidence)
        + " of 5, cost "
        + ev_dollars(r.cost_usd)
        + " USD.\n\n### Hard pages (confidence 2 or less)\n\n"
        + (if len(r.hard) == 0 {
            "None.\n"
        } else {
            join_with(map(r.hard, |t| "- " + t), "\n") + "\n"
        })
        + "\n### Where the reader would stop before the end\n\n"
        + (if len(default(r.stops_before_end, [])) == 0 {
            "Nowhere.\n"
        } else {
            join_with(map(default(r.stops_before_end, []), |t| "- " + t), "\n") + "\n"
        })
        + "\n### Words never explained\n\n"
        + (if len(r.unresolved) == 0 {
            "None.\n"
        } else {
            join_with(map(r.unresolved, |u| "- " + u.term + " (" + u.page + ")"), "\n") + "\n"
        })
        + "\n### What the reader could do at the end\n\n"
        + join_with(map(r.could_do_at_end, |t| "- " + t), "\n")
        + "\n\n### Page by page\n"
        + join_with(
            map(
                r.per_page,
                |p| "\n#### " + str(p.n) + ". " + p.title + " (confidence " + str(p.confidence)
                    + ")\n\n"
                    + p.thoughts
                    + "\n\n"
                    + join_with(map(p.unclear, |u| "- Unclear: " + u.what + ": " + u.why), "\n")
                    + (if len(p.questions) == 0 {
                        ""
                    } else {
                        "\n" + join_with(map(p.questions, |q| "- Asks: " + q), "\n")
                    })
                    + (if len(p.unknown_terms) == 0 {
                        ""
                    } else {
                        "\n- New words: " + join_with(p.unknown_terms, ", ")
                    })
                    + "\n",
            ),
            "",
        )
}

// excerpt script
/// The reading script: the pages of the tutorial in reading order, each as the reader gets it.
/// `task walk-script` writes it into records/eval/script.json, where the walkthrough reads it: the
/// pages are read with the texts of the packages their examples are cut from, which only a scenario
/// has at hand, not a run of the walkthrough.
#[domain(tutorial-evaluation)]
system Script {
    state {
        pages: List<ScriptPage> = [];
    }

    /// Read a book into its pages.
    operation write(book: tutorial-outline::Book) {
        update {
            pages: ev_pages(book),
        }
    }

    /// The script of the tutorial: its start page and every chapter.
    scenario write {
        step write(book: tutorial_book());
        expect {
            len(state.pages) == len(book_chapters(tutorial_book())) + 1;
        }
    }
}

/// The markdown report, for the writer of the tutorial: written from records/eval/walkthrough.json
/// by `task walk-report`, so it can be written again without asking the model again.
#[domain(tutorial-evaluation)]
system Report {
    state {
        markdown: String = "";
    }

    /// Write the measures of every walkthrough recorded, then the report of one walkthrough, as
    /// markdown.
    operation write(report: WalkReport, history: List<KpiRow>) {
        update {
            markdown: "# Walkthrough\n\n## Measures of every walkthrough\n\n"
                + ev_kpi_table(history)
                + "\n"
                + ev_markdown(report),
        }
    }

    /// The measures recorded, and the report of the last walkthrough of the book.
    scenario write {
        step write(report: walk_report(), history: walk_kpis());
        expect {
            startswith(state.markdown, "# Walkthrough\n");
        }
    }
}

// end script
// excerpt reader-system
/// The reader of the walkthrough: it plans the pages from a book, asks about one page per turn, and
/// keeps each answer with the page it is about; it is done after the last page.
#[domain(tutorial-evaluation)]
system Reader {
    effects fs;

    state {
        pages: List<ScriptPage> = [];
        at: Int = 0;
        observations: List<Observation> = [];
        cost: Number = 0;
        done: Bool = false;
        saved: List<Saved> = [];
        history: List<KpiRow> = [];
    }

    event ask { prompt: String }

    port model: requires claude-code::headless-turns;

    /// Take the pages to read, in reading order: the reading script.
    operation plan(pages: List<ScriptPage>) {
        require len(state.pages) == 0 else planned;
        update {
            pages: pages,
        }
    }

    /// Give the reader the next page.
    operation turn() {
        require len(state.pages) > 0 else not-planned;
        require !state.done else finished;
        emit ask {prompt: ev_prompt(state.pages[state.at], len(state.pages))};
        update {
            at: state.at + 1,
        }
    }

    /// Keep what the reader answered about the page just given.
    #[input({answer: "any", cost: "number"})]
    operation take() {
        require state.at > len(state.observations) else unasked;
        update {
            cost: input.cost,
            done: state.at >= len(state.pages),
            observations: state.observations + [
                merge(
                    input.answer,
                    {n: state.pages[state.at - 1].n, title: state.pages[state.at - 1].title},
                ),
            ],
        }
    }

    /// Write the report as JSON: the record the markdown report is written from (system Report).
    operation save-json(path: String) answers { ok: Bool }
        via boundary::fs_write {
            path: path,
            content: to_json(ev_report(state.observations, state.cost)) + "\n",
        }
    {
        update {
            saved: state.saved + [{path: path, ok: default(answer.ok, false)}],
        }
    }

    /// Read the measures of the walkthroughs recorded before this one; none when there is no file.
    operation load-history(path: String) answers { content: String, found: Bool }
        via boundary::fs_read {
            path: path,
        }
    {
        update {
            history: if default(answer.found, false) && trim(default(answer.content, "")) != "" {
                parse_document(answer.content)
            } else {
                []
            },
        }
    }

    /// Write the measures of the walkthroughs recorded with this one's added, labelled with its
    /// round, flow and reader.
    operation save-history(path: String, label: WalkLabel) answers { ok: Bool }
        via boundary::fs_write {
            path: path,
            content: to_json(
                state.history + [merge(label, ev_kpis(ev_report(state.observations, state.cost)))],
            )
                + "\n",
        }
    {
        update {
            saved: state.saved + [{path: path, ok: default(answer.ok, false)}],
        }
    }

    confine {
        roots: ["records/eval"];
    }
}

// end reader-system
// excerpt walkthrough
/// The walkthrough: the reader and a Claude Code session joined, each page the reader is given
/// asked of the session and its answer given back to the reader. `task walkthrough` runs the
/// scenario walk with every call made: `entaxis-systems run --system tutorial-eval/Walkthrough
/// --scenario walk --execute -p round=<r> -p flow=<flow> -p reader=<reader>`.
#[domain(tutorial-evaluation)]
system Walkthrough {
    params {
        /// The round of changes to the tutorial this walkthrough measures.
        round: String = "r0";
        /// The flow read: a name of ev_flows().
        flow: String = "book";
        /// Who reads it: a name of ev_readers().
        reader: String = "app-developer";
    }

    part reader: Reader;

    part model: claude-code::ClaudeCode {
        system: ev_system(ev_readers()[params.reader]),
        schema: ev_schema(),
    };

    #[aggregate(last)]
    measure pages_read = len(parts.reader.observations);

    #[aggregate(last)]
    measure cost = parts.reader.cost;

    link reader.model -> model.turns {
        deliver reader.ask => model.ask;
        deliver model.answered => reader.take;
    };

    /// The flow read page by page until its last page or the first turn without an answer; then its
    /// report written, and its measures added to records/eval/kpis.json.
    scenario walk {
        step reader.plan(pages: ev_flow(walk_script(), ev_flows()[params.flow]));
        step reader.turn() until parts.reader.done || parts.model.failure != "";
        step reader.save-json(path: ev_walk_path(params.flow, params.reader));
        step reader.load-history(path: "records/eval/kpis.json");
        step reader.save-history(
            path: "records/eval/kpis.json",
            label: merge(
                {round: params.round, flow: params.flow, reader: params.reader},
                ev_text_kpis(ev_flow(walk_script(), ev_flows()[params.flow])),
            ),
        );
    }

    // end walkthrough
    /// A book of three pages read to its end: three answers kept, each with its page.
    #[host({
        "model.ask": [
            {
                exit: 0,
                stdout: "{\"structured_output\": {\"thoughts\": \"A start.\", \"sections\": [], \
                    \"learned\": [\"what a shelf is\"], \"unclear\": [], \"questions\": [], \
                    \"unknown_terms\": [\"CTL\"], \"could_do_now\": [], \"confidence\": 4, \
                    \"continue\": true}, \"session_id\": \"s-1\", \"total_cost_usd\": 0.01, \
                    \"is_error\": false}",
                stderr: "",
            },
            {
                exit: 0,
                stdout: "{\"structured_output\": {\"thoughts\": \"Lost.\", \"sections\": [], \
                    \"learned\": [], \"unclear\": [{\"what\": \"the link\", \"why\": \"never \
                    shown\"}], \"questions\": [\"What is a port?\"], \"unknown_terms\": \
                    [\"port\"], \"could_do_now\": [], \"confidence\": 2, \"continue\": true}, \
                    \"session_id\": \"s-1\", \"total_cost_usd\": 0.03, \"is_error\": false}",
                stderr: "",
            },
            {
                exit: 0,
                stdout: "{\"structured_output\": {\"thoughts\": \"Better.\", \"sections\": [], \
                    \"learned\": [\"a port joins two systems\"], \"unclear\": [], \"questions\": \
                    [], \"unknown_terms\": [], \"could_do_now\": [\"read a system\"], \
                    \"confidence\": 4, \"continue\": false}, \"session_id\": \"s-1\", \
                    \"total_cost_usd\": 0.04, \"is_error\": false}",
                stderr: "",
            },
        ],
    })]
    scenario a-small-book-is-read {
        step reader.plan(
            pages: ev_pages(small_book({"a.md": "# A\n\nText.\n\n## One\n\nMore.\n"}, {})),
        );
        step reader.turn() until parts.reader.done || parts.model.failure != "";
        expect {
            parts.reader.done;
            pluck(parts.reader.observations, "title") == ["Home", "A", "B"];
            parts.model.session == "s-1" && parts.model.turns == 3;
            measures.pages_read == 3;
            parts.reader.cost == 0.04;
            ev_report(parts.reader.observations, parts.reader.cost).hard == ["A"];
            ev_report(parts.reader.observations, parts.reader.cost).would_stop == ["B"];
            ev_report(parts.reader.observations, parts.reader.cost).stops_before_end == [];
            ev_report(parts.reader.observations, parts.reader.cost).unresolved
                == [{term: "CTL", page: "Home"}];
        }
    }

    /// A turn the command does not answer stops the walk: nothing is kept, and the session says
    /// why.
    #[host({"model.ask": [{exit: 1, stdout: "", stderr: "not logged in"}]})]
    scenario a-turn-without-an-answer-stops {
        step reader.plan(pages: ev_pages(small_book({"a.md": "# A\n\nText.\n"}, {})));
        step reader.turn() until parts.reader.done || parts.model.failure != "";
        expect {
            !parts.reader.done && len(parts.reader.observations) == 0;
            parts.model.failure == "exit 1: not logged in";
        }
    }
}

/// The reading script as `task walk-script` wrote it (system Script).
data-input walk_script {
    file: "../records/eval/script.json";
}

/// The report of the last walkthrough as `task walkthrough` wrote it (system Reader).
data-input walk_report {
    file: "../records/eval/walkthrough.json";
}

/// The measures of every walkthrough recorded, as the walkthroughs wrote them (system Reader).
data-input walk_kpis {
    file: "../records/eval/kpis.json";
}
