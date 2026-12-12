part tutorial;

/// Match existing media queries at the browser's default font size. Keep fixed logical track widths
/// independent of document text scaling.
fn css_length(px: Int) -> String {
    str(px / 16) + "rem"
}

examples css_length {
    case(1216) => "76rem";
    case(264) => "16.5rem";
}

/// Each interval is disjoint. A narrower frame can reset an inset or recover a previously hidden
/// column. The repeating selector applies to every row of a grid.
fn web_frame(selector: String, v: entaxis-ui::PageVariant, after: Int, disclosure: Bool) -> String {
    let tracks = join_with(
        map(
            filter(v.tracks, |w| w >= 0),
            |w| if w == 0 { "minmax(0, 1fr)" } else { "minmax(0, " + str(w) + "px)" },
        ),
        " ",
    );
    let box = (if v.limit > 0 {
        " max-width: " + str(v.limit) + "px; margin-inline: "
            + (if default(v.leading, false) { "0 auto" } else { "auto" })
            + ";"
    } else {
        ""
    })
        + (if v.inset > 0 { " padding-inline: " + str(v.inset) + "px;" } else { "" });
    let display = if v.tracks == [-1] {
        "display: none;"
    } else if disclosure && v.tracks == [0] && v.gap == 0 {
        "display: block;" + box
    } else {
        "display: grid; grid-template-columns: " + tracks + "; gap: " + str(v.gap) + "px;" + box
    };
    let hidden = if v.tracks == [-1] {
        ""
    } else {
        join_with(
            map(
                filter(range(len(v.tracks)), |i| v.tracks[i] == -1),
                |i| "\n" + selector + " > :nth-child(" + str(len(v.tracks)) + "n+" + str(i + 1)
                    + ") { display: none; }",
            ),
            "",
        )
    };
    let rules = selector + " { " + display + " }" + hidden;
    let conditions = (if after > 0 { ["(width > " + css_length(after) + ")"] } else { [] })
        + (if v.max > 0 { ["(max-width: " + css_length(v.max) + ")"] } else { [] });
    if len(conditions) == 0 {
        rules
    } else {
        "@media " + join_with(conditions, " and ") + " {\n  " + rules + "\n}"
    }
}

examples web_frame {
    case(
        ".sample",
        {max: 0, tracks: [0], gap: 0, limit: 100, inset: 0, leading: true},
        500,
        true,
    ) => "@media (width > 31.25rem) {\n  .sample { display: block; max-width: 100px; \
             margin-inline: 0 auto; }\n}";
    case(
        ".sample",
        {max: 0, tracks: [-1, 0], gap: 8, limit: 0, inset: 0},
        0,
        false,
    ) => ".sample { display: grid; grid-template-columns: minmax(0, 1fr); gap: 8px; }\n.sample > \
             :nth-child(2n+1) { display: none; }";
}

/// A rule targets its binding, independent of the page, region or name of a theme class.
fn page_styles(layouts: List<entaxis-ui::PageLayout>) -> String {
    join_with(
        map(
            layouts,
            |rule| join_with(
                map(
                    range(len(rule.variants)),
                    |i| web_frame(
                        "[data-eui-layout=\"" + rule.name + "\"]",
                        rule.variants[i],
                        if i == 0 { 0 } else { rule.variants[i - 1].max },
                        any(rule.variants, |r| r.tracks == [-1]),
                    ),
                ),
                "\n",
            ),
        ),
        "\n",
    )
}
