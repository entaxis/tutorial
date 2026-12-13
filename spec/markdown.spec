/// Markdown as this tutorial writes it, read into a document tree. Blocks: ATX headings,
/// paragraphs, fenced code with an info string, lists of one level, block quotes (a first line
/// `[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]` or `[!CAUTION]` makes it an alert), pipe
/// tables and thematic breaks. Inline: code spans, strong, emphasis, links and images, none inside
/// another. A block is a mapping with its `kind`; inline text is a list of runs `{kind, text}`
/// (`href` for a link or an image). Anything else is text: the pages escape every run, so a source
/// holds no markup.
package tutorial-markdown;

source commonmark = "CommonMark Spec 0.31.2, 2024-01-28, https://spec.commonmark.org/0.31.2/: § \
    4.1 thematic breaks, § 4.2 ATX headings, § 4.5 fenced code blocks, § 5.1 block quotes, § \
    5.2 list items, § 6.1 code spans, § 6.2 emphasis, § 6.3 links, § 6.4 images. The pipe \
    table is the widely implemented extension, not part of it.";

/// A run of inline text: its kind (`text`, `code`, `strong`, `em`, `link`, `img`) and its text, and
/// for a link or an image where it points (`href`). A token of a highlighted code block is a run
/// too, its kind the token's class (highlight).
struct Run {
    kind: String,
    text: String,
    href: String?,
}

/// A word of a code span and the gap before it (code_words).
struct CodeWord {
    gap: String,
    word: String,
}

/// A block of a text as read, by its kind: `heading` (level, text, id, runs), `para` (runs), `code`
/// (lang, attrs: the `key=value` words of its info string, text), `list` (ordered, items: the runs
/// of each item), `quote` (tone: the alert's, else empty; paras: the runs of each paragraph),
/// `table` (head: the runs of each cell of the header row; rows: of each cell of each row) and
/// `break` (no more). A member another kind has is left out.
struct Block {
    kind: String,
    level: Int?,
    text: String?,
    id: String?,
    runs: List<Run>?,
    lang: String?,
    attrs: Map<String, String>?,
    ordered: Bool?,
    items: List<List<Run>>?,
    tone: String?,
    paras: List<List<Run>>?,
    head: List<List<Run>>?,
    rows: List<List<List<Run>>>?,
}

/// A block as a page draws it: a block of a text as read (Block), or what a code block of a
/// language of its own became: a runner (`runner`, tutorial-runner::RunnerBlock), a state graph
/// (`graph`, tutorial-charts::Drawing) or the list of releases (`releases`,
/// tutorial-releases::ReleaseList). Its kind says which record it is; the members past `kind` are
/// that record's, so it is open.
#[open(true)]
struct Drawn {
    kind: String,
}

/// A block still open while a text is read: its kind as its first line started it (line_kind), its
/// lines so far, and the info string of a code fence.
struct OpenBlock {
    kind: String,
    lines: List<String>,
    info: String,
}

/// A text read up to a line: the blocks closed so far and the one still open, if any.
struct SoFar {
    blocks: List<Block>,
    open: OpenBlock?,
}

/// A text read whole: its blocks, and whether a code fence was left open at its end.
struct Markdown {
    blocks: List<Block>,
    open_fence: Bool,
}

/// The anchor of a heading: its text in lower case, every run of characters other than ASCII
/// letters and digits one dash, no dash at either end.
fn slug(t: String) -> String {
    regex_replace(regex_replace(lower(t), "[^a-z0-9]+", "-"), "^-+|-+$", "")
}

examples slug {
    case("What entaxis is") => "what-entaxis-is";
    case("`check` and `test`!") => "check-and-test";
}

/// The text of runs, their marks taken off.
fn plain_text(rs: List<Run>) -> String {
    join_with(map(rs, |r| r.text), "")
}

/// Runs with every two neighbours of the kind `kind` joined into one.
fn merge_runs(rs: List<Run>, kind: String) -> List<Run> {
    fold(
        rs,
        [],
        |acc, r| if r.kind == kind && len(acc) > 0 && last(acc).kind == kind {
            put(acc, len(acc) - 1, {kind: kind, text: last(acc).text + r.text})
        } else {
            acc + [r]
        },
    )
}

/// One token of inline text as its run: strong (`**t**`), emphasis (`*t*`), an image
/// (`![alt](src)`), a link (`[text](href)`), else text.
fn token_run(m: String) -> Run {
    let img = regex_captures(m, "!\\[([^\\]]*)\\]\\(([^)\\s]+)\\)");
    let link = regex_captures(m, "\\[([^\\]]+)\\]\\(([^)\\s]+)\\)");
    if len(m) > 4 && startswith(m, "**") && endswith(m, "**") {
        {kind: "strong", text: slice(m, 2, len(m) - 2)}
    } else if len(m) > 2 && startswith(m, "*") && endswith(m, "*") {
        {kind: "em", text: slice(m, 1, len(m) - 1)}
    } else if img != null {
        {kind: "img", text: img[1], href: img[2]}
    } else if link != null {
        {kind: "link", text: link[1], href: link[2]}
    } else {
        {kind: "text", text: m}
    }
}

/// The runs of text that holds no code span.
fn text_runs(s: String) -> List<Run> {
    map(
        regex_find_all(
            s,
            "\\*\\*[^*]+\\*\\*|\\*[^*\\s][^*]*\\*|!\\[[^\\]]*\\]\\([^)\\s]+\\)|\\[[^\\]]+\\]\\(\
                [^)\\s]+\\)|[^*!\\[]+|.",
        ),
        |m| token_run(m[0]),
    )
}

/// The runs of the piece `i` of a text cut at its backticks: an odd piece with a backtick after it
/// is a code span; the last piece after an unmatched backtick is text, the backtick kept.
fn piece_runs(parts: List<String>, i: Int) -> List<Run> {
    if mod(i, 2) == 1 && i < len(parts) - 1 {
        [{kind: "code", text: parts[i]}]
    } else if mod(i, 2) == 1 {
        text_runs("`" + parts[i])
    } else {
        text_runs(parts[i])
    }
}

/// Inline text as runs (commonmark § 6.1 to § 6.4, without nesting).
fn inline_runs(s: String) -> List<Run> {
    let parts = split(s, "`");
    merge_runs(flatten(map(range(len(parts)), |i| piece_runs(parts, i))), "text")
}

examples inline_runs {
    case(
        "a `x<y` **b** *c* [d](e.html)",
    ) => [
             {kind: "text", text: "a "},
             {kind: "code", text: "x<y"},
             {kind: "text", text: " "},
             {kind: "strong", text: "b"},
             {kind: "text", text: " "},
             {kind: "em", text: "c"},
             {kind: "text", text: " "},
             {kind: "link", text: "d", href: "e.html"},
         ];
    case(
        "2 * 3, one ` left, ![a mark](mark.svg)!",
    ) => [
             {kind: "text", text: "2 * 3, one ` left, "},
             {kind: "img", text: "a mark", href: "mark.svg"},
             {kind: "text", text: "!"},
         ];
}

/// The words of a code span, each with the gap before it: none before the first, a space before
/// every other. A page draws each word whole, so a code span breaks at its spaces only.
fn code_words(text: String) -> List<CodeWord> {
    let w = split(text, " ");
    map(range(len(w)), |i| {gap: if i == 0 { "" } else { " " }, word: w[i]})
}

examples code_words {
    case("none-left") => [{gap: "", word: "none-left"}];
    case(
        "entaxis-systems check",
    ) => [{gap: "", word: "entaxis-systems"}, {gap: " ", word: "check"}];
}

/// What a line starts: blank, a fence, a heading, a thematic break, an item of a list without
/// (`ul`) or with numbers (`ol`), a quote, a table row, else paragraph text.
fn line_kind(l: String) -> String {
    if trim(l) == "" {
        "blank"
    } else if matches_regex(l, " {0,3}```.*") {
        "fence"
    } else if matches_regex(l, " {0,3}#{1,6}(?:[ \\t].*)?") {
        "heading"
    } else if matches_regex(l, " {0,3}(?:(?:-[ \\t]*){3,}|(?:\\*[ \\t]*){3,}|(?:_[ \\t]*){3,})") {
        "break"
    } else if matches_regex(l, " {0,3}[-*+][ \\t].*") {
        "ul"
    } else if matches_regex(l, " {0,3}[0-9]{1,9}[.)][ \\t].*") {
        "ol"
    } else if matches_regex(l, " {0,3}>.*") {
        "quote"
    } else if matches_regex(l, " {0,3}\\|.*") {
        "table"
    } else {
        "para"
    }
}

examples line_kind {
    case("```spec") => "fence";
    case("## Two") => "heading";
    case("#hashtag") => "para";
    case("---") => "break";
    case("- item") => "ul";
    case("12. item") => "ol";
    case("> said") => "quote";
    case("| a | b |") => "table";
}

/// A heading line as its block: level, text, anchor and runs (commonmark § 4.2).
fn heading_block(l: String) -> Block {
    let c = regex_captures(l, " {0,3}(#{1,6})(?:[ \\t]+(.*))?");
    let t = trim(regex_replace(default(c[2], ""), "(?:^|[ \\t]+)#+[ \\t]*$", ""));
    {kind: "heading", level: len(c[1]), text: t, id: slug(t), runs: inline_runs(t)}
}

examples heading_block {
    case(
        "## Ports and parts ##",
    ) => {
             kind: "heading",
             level: 2,
             text: "Ports and parts",
             id: "ports-and-parts",
             runs: [{kind: "text", text: "Ports and parts"}],
         };
}

/// Lines as paragraphs: blank lines between them, each paragraph its lines trimmed and joined by a
/// space.
fn paragraphs(ls: List<String>) -> List<String> {
    filter(
        fold(
            ls,
            [""],
            |acc, l| if trim(l) == "" {
                acc + [""]
            } else {
                put(acc, len(acc) - 1, trim(last(acc) + " " + trim(l)))
            },
        ),
        |p| p != "",
    )
}

/// A paragraph's lines as its block.
fn para_block(lines: List<String>) -> Block {
    {kind: "para", runs: inline_runs(join_with(paragraphs(lines), " "))}
}

/// A fenced code block: its language (the info string's first word), the `key=value` words of the
/// info string as attributes, and its text (commonmark § 4.5).
fn code_block(info: String, lines: List<String>) -> Block {
    let words = filter(split(trim(info), " "), |w| w != "");
    {
        kind: "code",
        lang: if len(words) > 0 { words[0] } else { "" },
        attrs: from_entries(
            map(
                filter(words, |w| index_of(w, "=") > 0),
                |w| {
                    key: slice(w, 0, index_of(w, "=")),
                    value: slice(w, index_of(w, "=") + 1, len(w)),
                },
            ),
        ),
        text: join_with(lines, "\n"),
    }
}

/// The lines of a list as its block: a line with a marker starts an item, any other line goes on
/// with the item before it (commonmark § 5.2, one level).
fn list_block(kind: String, lines: List<String>) -> Block {
    let items = fold(
        lines,
        [],
        |acc, l| if line_kind(l) == kind || len(acc) == 0 {
            acc + [regex_replace(l, "^ {0,3}(?:[-*+]|[0-9]{1,9}[.)])[ \\t]+", "")]
        } else {
            put(acc, len(acc) - 1, last(acc) + " " + trim(l))
        },
    );
    {kind: "list", ordered: kind == "ol", items: map(items, |t| inline_runs(trim(t)))}
}

/// The lines of a quote as its block: the `>` taken off, an alert's label read from the first line,
/// the rest as paragraphs (commonmark § 5.1).
fn quote_block(lines: List<String>) -> Block {
    let ls = map(lines, |l| regex_replace(l, "^ {0,3}> ?", ""));
    let alert = regex_captures(trim(ls[0]), "\\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\\]");
    {
        kind: "quote",
        tone: if alert != null { lower(alert[1]) } else { "" },
        paras: map(
            paragraphs(if alert != null { slice(ls, 1, len(ls)) } else { ls }),
            |p| inline_runs(p),
        ),
    }
}

examples quote_block {
    case(
        ["> [!TIP]", "> Run `check` first.", ">", "> Then `test`."],
    ) => {
             kind: "quote",
             tone: "tip",
             paras: [
                 [
                     {kind: "text", text: "Run "},
                     {kind: "code", text: "check"},
                     {kind: "text", text: " first."},
                 ],
                 [
                     {kind: "text", text: "Then "},
                     {kind: "code", text: "test"},
                     {kind: "text", text: "."},
                 ],
             ],
         };
}

/// The cells of a table row, the outer pipes taken off; a pipe written `\|` stays inside its cell.
fn table_cells(l: String) -> List<String> {
    map(
        split(
            regex_replace(regex_replace(replace(trim(l), "\\|", "\0"), "^\\|", ""), "\\|$", ""),
            "|",
        ),
        |c| replace(trim(c), "\0", "|"),
    )
}

examples table_cells {
    case("| `a \\|\\| b` | c |") => ["`a || b`", "c"];
}

/// The lines of a pipe table as its block: the header row, a delimiter row, the body rows. Without
/// the delimiter row the lines are a paragraph.
fn table_block(lines: List<String>) -> Block {
    let rows = map(lines, |l| table_cells(l));
    if len(rows) >= 2 && all(rows[1], |c| matches_regex(c, ":?-{3,}:?")) {
        {
            kind: "table",
            head: map(rows[0], |c| inline_runs(c)),
            rows: map(slice(rows, 2, len(rows)), |r| map(r, |c| inline_runs(c))),
        }
    } else {
        para_block(lines)
    }
}

examples table_block {
    case(
        ["| a | b |", "|---|:---:|", "| 1 | `2` |"],
    ) => {
             kind: "table",
             head: [[{kind: "text", text: "a"}], [{kind: "text", text: "b"}]],
             rows: [[[{kind: "text", text: "1"}], [{kind: "code", text: "2"}]]],
         };
}

/// An open block, once it ends, as its block.
fn close_block(o: OpenBlock) -> Block {
    if o.kind == "code" {
        code_block(o.info, o.lines)
    } else if o.kind == "ul" || o.kind == "ol" {
        list_block(o.kind, o.lines)
    } else if o.kind == "quote" {
        quote_block(o.lines)
    } else if o.kind == "table" {
        table_block(o.lines)
    } else {
        para_block(o.lines)
    }
}

/// The blocks read so far, the open one closed.
fn blocks_so_far(a: SoFar) -> List<Block> {
    if a.open == null { a.blocks } else { a.blocks + [close_block(a.open)] }
}

/// A line outside a code fence: it opens, extends or ends a block. Paragraph text goes on with an
/// open paragraph, quote or list (a lazy continuation).
fn line_outside_fence(a: SoFar, l: String) -> SoFar {
    let k = line_kind(l);
    if k == "fence" {
        {
            blocks: blocks_so_far(a),
            open: {kind: "code", lines: [], info: regex_replace(l, "^ *`+", "")},
        }
    } else if k == "blank" {
        {blocks: blocks_so_far(a), open: null}
    } else if k == "heading" {
        {blocks: blocks_so_far(a) + [heading_block(l)], open: null}
    } else if k == "break" {
        {blocks: blocks_so_far(a) + [{kind: "break"}], open: null}
    } else if a.open != null
        && (a.open.kind == k
            || k == "para" && contains(["para", "quote", "ul", "ol"], a.open.kind)) {
        {blocks: a.blocks, open: put(a.open, "lines", a.open.lines + [l])}
    } else {
        {blocks: blocks_so_far(a), open: {kind: k, lines: [l], info: ""}}
    }
}

/// One line read into the blocks so far: inside a code fence every line is taken as it stands until
/// a line of backticks alone closes it.
fn read_line(a: SoFar, l: String) -> SoFar {
    if a.open != null && a.open.kind == "code" {
        if matches_regex(l, " {0,3}```+[ \\t]*") {
            {blocks: a.blocks + [close_block(a.open)], open: null}
        } else {
            {blocks: a.blocks, open: put(a.open, "lines", a.open.lines + [l])}
        }
    } else {
        line_outside_fence(a, l)
    }
}

/// A markdown text read line by line: its blocks, and whether a code fence was left open at its end
/// (that block runs to the end, commonmark § 4.5).
fn read_markdown(text: String) -> Markdown {
    let a = fold(
        split(replace(replace(text, "\r\n", "\n"), "\t", "    "), "\n"),
        {blocks: [], open: null},
        |acc, l| read_line(acc, l),
    );
    {blocks: blocks_so_far(a), open_fence: a.open != null && a.open.kind == "code"}
}

examples read_markdown {
    case(
        "# T\n\nOne\ntwo.\n\n- a\n- b\n  c\n\n```sh x=1\nls\n```\n",
    ) => {
             blocks: [
                 {
                     kind: "heading",
                     level: 1,
                     text: "T",
                     id: "t",
                     runs: [{kind: "text", text: "T"}],
                 },
                 {kind: "para", runs: [{kind: "text", text: "One two."}]},
                 {
                     kind: "list",
                     ordered: false,
                     items: [[{kind: "text", text: "a"}], [{kind: "text", text: "b c"}]],
                 },
                 {kind: "code", lang: "sh", attrs: {x: "1"}, text: "ls"},
             ],
             open_fence: false,
         };
    case(
        "```\nnever closed",
    ) => {blocks: [{kind: "code", lang: "", attrs: {}, text: "never closed"}], open_fence: true};
}

/// The plain text of a block of any kind, for counting its words; a code block, a runner, a graph
/// and the list of releases count none.
fn block_text(b: Drawn) -> String {
    if b.kind == "heading" || b.kind == "para" {
        plain_text(b.runs)
    } else if b.kind == "list" {
        join_with(map(b.items, |i| plain_text(i)), " ")
    } else if b.kind == "quote" {
        join_with(map(b.paras, |p| plain_text(p)), " ")
    } else if b.kind == "table" {
        join_with(map(b.head + flatten(b.rows), |c| plain_text(c)), " ")
    } else {
        ""
    }
}

/// The words of a text: runs of letters and digits, inner apostrophes and dashes kept.
fn word_count(t: String) -> Int {
    len(regex_find_all(t, "[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*"))
}

examples word_count {
    case("It's a three-part test, 2 times.") => 6;
}

/// The words of the language a `spec` code block shows as keywords.
fn spec_keywords() -> List<String> {
    split(
        "package use source domain within enum struct fn examples case contract guarantee system \
            params state let flow invariant event measure port offers requires part link deliver \
            operation query require else update emit if match returns return scenario given step \
            expect refused component data-input true false null for in objective vary variant \
            explore property",
        " ",
    )
}

/// The class of a token of a `spec` code block.
fn spec_token_class(m: String) -> String {
    if startswith(m, "///") {
        "doc"
    } else if startswith(m, "//") {
        "comment"
    } else if startswith(m, "\"") {
        "string"
    } else if startswith(m, "#[") {
        "attr"
    } else if contains(spec_keywords(), m) {
        "keyword"
    } else if matches_regex(m, "[A-Z][A-Za-z0-9_]*") {
        "type"
    } else if matches_regex(m, "[0-9][0-9_.]*") {
        "number"
    } else {
        "plain"
    }
}

/// A `spec` code block as runs of classed tokens: doc lines, comments, strings, attributes,
/// keywords, type names, numbers, the rest plain.
fn highlight_spec(text: String) -> List<Run> {
    merge_runs(
        map(
            regex_find_all(
                text,
                "///[^\\n]*|//[^\\n]*|\"(?:[^\"\\\\\\n]|\\\\.)*\"|#\\[[^\\]\\n]*\\]|[A-Za-z_][A\
                    -Za-z0-9_]*(?:-[A-Za-z][A-Za-z0-9_]*)*|[0-9][0-9_.]*|[ \\t\\n]+|.",
            ),
            |m| {kind: spec_token_class(m[0]), text: m[0]},
        ),
        "plain",
    )
}

examples highlight_spec {
    case(
        "/// A shelf.\nsystem Shelf { n: Int = 3; } // x",
    ) => [
             {kind: "doc", text: "/// A shelf."},
             {kind: "plain", text: "\n"},
             {kind: "keyword", text: "system"},
             {kind: "plain", text: " "},
             {kind: "type", text: "Shelf"},
             {kind: "plain", text: " { n: "},
             {kind: "type", text: "Int"},
             {kind: "plain", text: " = "},
             {kind: "number", text: "3"},
             {kind: "plain", text: "; } "},
             {kind: "comment", text: "// x"},
         ];
}

/// A shell code block as runs: comments, quoted strings, flags, the first word of a line as its
/// command, the rest plain.
fn highlight_sh(text: String) -> List<Run> {
    merge_runs(
        fold(
            regex_find_all(text, "#[^\\n]*|\"[^\"\\n]*\"|'[^'\\n]*'|\\s+|[^\\s\"'#]+|."),
            {runs: [], start: true},
            |a, m| if matches_regex(m[0], "\\s+") {
                {
                    runs: a.runs + [{kind: "plain", text: m[0]}],
                    start: a.start || contains(m[0], "\n"),
                }
            } else if startswith(m[0], "#") {
                {runs: a.runs + [{kind: "comment", text: m[0]}], start: false}
            } else if startswith(m[0], "\"") || startswith(m[0], "'") {
                {runs: a.runs + [{kind: "string", text: m[0]}], start: false}
            } else if a.start {
                {runs: a.runs + [{kind: "command", text: m[0]}], start: false}
            } else if startswith(m[0], "-") {
                {runs: a.runs + [{kind: "flag", text: m[0]}], start: false}
            } else {
                {runs: a.runs + [{kind: "plain", text: m[0]}], start: false}
            },
        ).runs,
        "plain",
    )
}

examples highlight_sh {
    case(
        "entaxis-systems test --system a/B # all\nls",
    ) => [
             {kind: "command", text: "entaxis-systems"},
             {kind: "plain", text: " test "},
             {kind: "flag", text: "--system"},
             {kind: "plain", text: " a/B "},
             {kind: "comment", text: "# all"},
             {kind: "plain", text: "\n"},
             {kind: "command", text: "ls"},
         ];
}

/// A code block's text as runs for its language: `spec` and `sh` are highlighted, any other is one
/// plain run.
fn highlight(lang: String, text: String) -> List<Run> {
    if lang == "spec" {
        highlight_spec(text)
    } else if lang == "sh" {
        highlight_sh(text)
    } else {
        [{kind: "plain", text: text}]
    }
}
