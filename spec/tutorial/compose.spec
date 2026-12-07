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

/// The list of chapters every page shows: the parts with their chapters as cards, the first
/// chapter, and the chapter the footer names.
fn navigation(book: Any, chapters: List<Any>, wpm: Int) -> Any {
    let cards = map(
        chapters,
        |c| {
            id: c.id,
            part: c.part,
            number: two_digits(c.number),
            title: c.title,
            href: c.id + ".html",
            lead: plain_text(c.lead),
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
        first: default(find(cards, |c| true), {href: "index.html", title: book.site.name}),
        making: default(
            find(cards, |c| c.id == book.site.making),
            {href: "index.html", title: book.site.name},
        ),
    }
}

// excerpt expand
/// A block as the page draws it, by its kind: a code block of the language `runner`, `graph` or
/// `releases` becomes a runner, a state graph or the list of releases, each made where its kind
/// lives (runner.spec, charts.spec, releases.spec); any other block is drawn as read.
fn expand_block(b: Any, book: Any) -> Any {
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
/// them, the rest of the text below.
fn home_page(book: Any, home: Any) -> Any {
    let bs = home.blocks;
    let p = find(range(len(bs)), |i| bs[i].kind == "para");
    let q = find(range(len(bs)), |i| bs[i].kind == "code");
    let blocks = map(
        map(filter(range(len(bs)), |i| i != p && i != q), |i| bs[i]),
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
        blocks: blocks,
        runners: count(blocks, |b| b.kind == "runner"),
        toc: [],
        source: "content/" + home.file,
        digest: home.digest,
    }
}

/// The page of chapter `i`: its part, its title, how long it is, its blocks and headings, the pages
/// before and after it (the start page before the first).
fn chapter_page(book: Any, home: Any, chapters: List<Any>, i: Int, wpm: Int) -> Any {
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
