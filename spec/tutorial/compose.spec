part tutorial;

/// The numeral of a part.
fn roman(i: Int) -> String {
    ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"][i]
}

/// A chapter's number in two digits.
fn two_digits(n: Int) -> String {
    if n < 10 { "0" + str(n) } else { str(n) }
}

/// The minutes a text of `words` takes at `wpm` words a minute, one at least.
fn reading_minutes(words: Int, wpm: Int) -> Int {
    max(1, ceil(words / wpm))
}

examples reading_minutes {
    case(10, 200) => 1;
    case(1001, 200) => 6;
}

/// The most characters a chapter card's summary holds: about four lines of a card at its narrowest
/// (UXF-011).
fn card_chars() -> Int {
    220
}

/// The sentences of a text, each to its `.`, `?` or `!` before a space or the end; a point inside a
/// word (`0.3.0`) ends none.
fn text_sentences(t: String) -> List<String> {
    map(regex_find_all(t, "\\S(?:[^.!?]|[.!?]+[^\\s.!?])*[.!?]*"), |m| trim(m[0]))
}

examples text_sentences {
    case("One. Two two. Release 0.3.0 is out.") => ["One.", "Two two.", "Release 0.3.0 is out."];
    case("Really?! Yes. No end") => ["Really?!", "Yes.", "No end"];
    case("") => [];
}

/// A chapter's lead as its card shows it: its first sentences, as many whole ones as `most`
/// characters hold, and the first one whatever its length (rule card-summary refuses one longer
/// than a card holds). Never a sentence cut.
fn card_summary(lead: String, most: Int) -> String {
    let picked = fold(
        text_sentences(regex_replace(lead, "\\s+", " ")),
        {text: "", open: true},
        |acc, s| if !acc.open {
            acc
        } else if acc.text == "" {
            {text: s, open: true}
        } else if len(acc.text) + 1 + len(s) <= most {
            {text: acc.text + " " + s, open: true}
        } else {
            {text: acc.text, open: false}
        },
    );
    picked.text
}

examples card_summary {
    case("One. Two two.\nThree three three.", 14) => "One. Two two.";
    case("A first sentence, long. Short.", 10) => "A first sentence, long.";
    case("One. A longer second. Three.", 12) => "One.";
    case("", 10) => "";
}

/// The list of chapters every page shows: the parts with their chapters as cards, the first
/// chapter, and the chapter the footer names, each a link (the start page when there is none).
fn navigation(book: tutorial-outline::Book, chapters: List<ReadPage>,
    wpm: Int) -> tutorial-pages::Nav {
    let home = {id: "index", link: {href: "index.html", title: book.site.name}};
    let links = map(chapters, |c| {id: c.id, link: {href: c.id + ".html", title: c.title}});
    let cards = map(
        chapters,
        |c| {
            id: c.id,
            part: c.part,
            number: two_digits(c.number),
            title: c.title,
            href: c.id + ".html",
            lead: card_summary(plain_text(c.lead), card_chars()),
            minutes: str(reading_minutes(c.words, wpm)) + " " + book.site.labels.minutes,
        },
    );
    {
        site: book.site,
        labels: book.site.labels,
        parts: map(
            range(len(book.parts)),
            |i| {
                number: roman(i),
                title: book.parts[i].title,
                href: default(find(cards, |c| c.part == i), {href: "index.html"}).href,
                chapters: filter(cards, |c| c.part == i),
            },
        ),
        first: default(find(links, |l| true), home).link,
        making: default(find(links, |l| l.id == book.site.making), home).link,
    }
}

// excerpt expand
/// A block as the page draws it, by its kind: a code block of the language `runner`, `graph` or
/// `releases` becomes a runner, a state graph or the list of releases, each made where its kind
/// lives (runner.spec, charts.spec, releases.spec); any other block is drawn as read.
fn expand_block(b: tutorial-markdown::Block,
    book: tutorial-outline::Book) -> tutorial-markdown::Drawn {
    let labels = book.site.labels;
    if b.kind != "code" {
        b
    } else if b.lang == "runner" {
        runner_block(b, book.runtime, labels.runner)
    } else if b.lang == "graph" {
        graph_block(b, book.graphs, labels.graph)
    } else if b.lang == "releases" {
        releases_block(book.releases, labels.releases)
    } else {
        b
    }
}

// end expand
/// The start page: the title, the first paragraph as the line under it, the first code block beside
/// them with the paragraph right after it as its note, the rest of the text below (after the
/// chapters, UXF-012). How many code blocks it shows, each with its Copy button (UXF-007).
fn home_page(book: tutorial-outline::Book, home: ReadPage) -> tutorial-pages::Page {
    let bs = home.blocks;
    let p = find(range(len(bs)), |i| bs[i].kind == "para");
    let q = find(range(len(bs)), |i| bs[i].kind == "code");
    let n = if q == null {
        null
    } else if q + 1 < len(bs) && bs[q + 1].kind == "para" && q + 1 != p {
        q + 1
    } else {
        null
    };
    let blocks = map(
        map(filter(range(len(bs)), |i| i != p && i != q && i != n), |i| bs[i]),
        |b| expand_block(b, book),
    );
    {
        id: "index",
        kind: "home",
        path: "index.html",
        part: "",
        head_title: home.title + " · " + book.site.name,
        description: plain_text(home.lead),
        title: home.title,
        lead: home.lead,
        showcase: if q == null { null } else { bs[q] },
        note: if n == null { [] } else { bs[n].runs },
        blocks: blocks,
        runners: count(blocks, |b| b.kind == "runner"),
        codes: count(blocks, |b| b.kind == "code") + (if q == null { 0 } else { 1 }),
        toc: [],
        source: "content/" + home.file,
        digest: home.digest,
    }
}

/// The page of chapter `i`: its part, its title, how long it is, its blocks and headings, the pages
/// before and after it (the start page before the first).
fn chapter_page(book: tutorial-outline::Book, home: ReadPage, chapters: List<ReadPage>, i: Int,
    wpm: Int) -> tutorial-pages::Page {
    let c = chapters[i];
    let labels = book.site.labels;
    let blocks = map(c.blocks, |b| expand_block(b, book));
    {
        id: c.id,
        kind: "chapter",
        path: c.id + ".html",
        part: roman(c.part),
        head_title: c.title + " · " + book.site.name,
        description: plain_text(c.lead),
        kicker: labels.part + " " + roman(c.part) + " · " + book.parts[c.part].title,
        title: c.title,
        minutes: str(reading_minutes(c.words, wpm)) + " " + labels.minutes,
        words: str(c.words) + " " + labels.words,
        blocks: blocks,
        runners: count(blocks, |b| b.kind == "runner"),
        codes: count(blocks, |b| b.kind == "code"),
        toc: c.toc,
        prev: if i > 0 {
            {href: chapters[i - 1].id + ".html", title: chapters[i - 1].title}
        } else {
            {href: "index.html", title: home.title}
        },
        next: if i < len(chapters) - 1 {
            {href: chapters[i + 1].id + ".html", title: chapters[i + 1].title}
        } else {
            null
        },
        source: "content/" + c.file,
        digest: c.digest,
    }
}
