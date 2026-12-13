/// The look of the tutorial. Colours are numbers, each written once: the brand's own (brand), the
/// colours of code (code_colours), and the tokens of each colour scheme, which name those or hold
/// their own (light_tokens, dark_tokens). So the contrast of every pair of text, or of any other
/// mark, and its ground is computed, not assumed. The style sheet is the tokens as custom
/// properties, light first and dark under the reader's preference, then the rules (design.css), the
/// rules of each kind of block, and last the adjustments for narrow screens, reduced motion and
/// print (media.css); the rules name tokens only. No font is loaded from anywhere, and no text is
/// set under 14 px: the size of every font declaration is read from the style sheet
/// (type_findings).
package tutorial-design;

source wcag21 = "Web Content Accessibility Guidelines 2.1, W3C Recommendation 2018-06-05, \
    https://www.w3.org/TR/WCAG21/: success criterion 1.4.3 Contrast (Minimum), level AA, 4.5:1 \
    for text; success criterion 1.4.11 Non-text Contrast, level AA, 3:1 for a graphic and for \
    what shows the state of a control; relative luminance and contrast ratio as its glossary \
    defines them.";

source brand = "The entaxis brand of the catalog (brands/entaxis.spec of the release): ink \
    #0B1F2A and teal #0F9D86, in dark mode #E6EDF3 and #2DD4BF; the mark is two brackets around \
    a dot.";

/// A finding of a rule the production holds the site to: the rule broken, where, and what was
/// found. The look's rules (low-contrast, small-type) are found here; the production's stages find
/// every other (tutorial).
struct Finding {
    rule: String,
    at: String,
    what: String,
}

/// The colour tokens of both schemes, each scheme's tokens by name, each colour its red, green and
/// blue, 0 to 255.
struct Theme {
    light: Map<String, List<Int>>,
    dark: Map<String, List<Int>>,
}

/// The colours of the brand (brand): ink and teal, and their forms in dark mode.
fn brand() -> Map<String, List<Int>> {
    {
        ink: [11, 31, 42],
        teal: [15, 157, 134],
        ink_dark: [230, 237, 243],
        teal_dark: [45, 212, 191],
    }
}

/// The colours of code, the same in both schemes: a code block stands on a dark ground in each.
fn code_colours() -> Map<String, List<Int>> {
    {
        code_ink: [226, 232, 238],
        code_muted: [140, 162, 180],
        t_keyword: brand().teal_dark,
        t_string: [250, 204, 21],
        t_type: [125, 211, 252],
        t_number: [249, 168, 212],
        t_attr: [196, 181, 253],
        t_doc: [134, 239, 172],
    }
}

/// The tokens of the light scheme: the brand's ink and teal on a warm white, the rest tuned around
/// them and held to contrast by the production (contrast_findings).
fn light_tokens() -> Map<String, List<Int>> {
    let b = brand();
    let c = code_colours();
    let white = [255, 255, 255];
    {
        bg: [250, 250, 247],
        surface: white,
        raised: [241, 244, 243],
        ink: b.ink,
        muted: [70, 86, 98],
        border: [222, 228, 230],
        edge: [118, 131, 141],
        accent: b.teal,
        accent_text: [8, 108, 92],
        accent_soft: [226, 244, 239],
        btn_bg: b.ink,
        btn_ink: white,
        note_bg: [232, 245, 241],
        warn_bg: [253, 244, 228],
        warn_bar: [217, 119, 6],
        warn_text: [140, 60, 10],
        code_bg: b.ink,
        code_edge: b.ink,
        code_ink: c.code_ink,
        code_muted: c.code_muted,
        t_keyword: c.t_keyword,
        t_string: c.t_string,
        t_type: c.t_type,
        t_number: c.t_number,
        t_attr: c.t_attr,
        t_doc: c.t_doc,
        act_1: b.teal,
        act_2: [124, 58, 237],
        act_3: [180, 83, 9],
        act_4: [37, 99, 235],
        bad: [220, 38, 38],
        bad_soft: [254, 226, 226],
        bad_text: [153, 27, 27],
    }
}

/// The tokens of the dark scheme: the brand's dark-mode ink and teal on a near-black ground.
fn dark_tokens() -> Map<String, List<Int>> {
    let b = brand();
    let c = code_colours();
    let ground = [6, 17, 24];
    let amber = [251, 191, 36];
    {
        bg: ground,
        surface: [11, 26, 35],
        raised: [16, 34, 45],
        ink: b.ink_dark,
        muted: [156, 173, 186],
        border: [33, 52, 64],
        edge: [100, 118, 130],
        accent: b.teal_dark,
        accent_text: [56, 220, 200],
        accent_soft: [12, 46, 48],
        btn_bg: b.teal_dark,
        btn_ink: ground,
        note_bg: [10, 38, 40],
        warn_bg: [43, 30, 12],
        warn_bar: [245, 158, 11],
        warn_text: amber,
        code_bg: [3, 11, 17],
        code_edge: [100, 118, 130],
        code_ink: c.code_ink,
        code_muted: c.code_muted,
        t_keyword: c.t_keyword,
        t_string: c.t_string,
        t_type: c.t_type,
        t_number: c.t_number,
        t_attr: c.t_attr,
        t_doc: c.t_doc,
        act_1: b.teal_dark,
        act_2: [167, 139, 250],
        act_3: amber,
        act_4: [96, 165, 250],
        bad: [248, 113, 113],
        bad_soft: [69, 10, 10],
        bad_text: [252, 165, 165],
    }
}

/// The colour tokens of both schemes, as the style sheet names them and the icon is drawn with.
fn theme() -> Theme {
    {light: light_tokens(), dark: dark_tokens()}
}

// excerpt contrast
/// One colour channel, 0 to 255, as linear light (wcag21, relative luminance).
fn linear_channel(c: Number) -> Number {
    if c / 255 <= 0.04045 { c / 255 / 12.92 } else { pow((c / 255 + 0.055) / 1.055, 2.4) }
}

/// The relative luminance of a colour [red, green, blue] (wcag21).
fn luminance(rgb: List<Number>) -> Number {
    0.2126 * linear_channel(rgb[0]) + 0.7152 * linear_channel(rgb[1])
        + 0.0722 * linear_channel(rgb[2])
}

/// The contrast ratio of two colours, the lighter luminance over the darker, each raised by 0.05
/// (wcag21), rounded to two decimals.
fn contrast(a: List<Number>, b: List<Number>) -> Number {
    round(
        (max(luminance(a), luminance(b)) + 0.05) / (min(luminance(a), luminance(b)) + 0.05) * 100,
    )
        / 100
}

examples contrast {
    case([0, 0, 0], [255, 255, 255]) => 21;
    case([11, 31, 42], [11, 31, 42]) => 1;
}

// end contrast
/// Every pair of text and its ground a page puts together, [text, ground] by token. Text needs the
/// least contrast of text (wcag21, 1.4.3); a heading's anchor and a list's marker are text.
fn text_pairs() -> List<List<String>> {
    [
        ["ink", "bg"],
        ["ink", "surface"],
        ["ink", "raised"],
        ["ink", "accent_soft"],
        ["ink", "note_bg"],
        ["ink", "warn_bg"],
        ["muted", "bg"],
        ["muted", "surface"],
        ["muted", "raised"],
        ["accent_text", "bg"],
        ["accent_text", "surface"],
        ["accent_text", "raised"],
        ["accent_text", "accent_soft"],
        ["accent_text", "note_bg"],
        ["warn_text", "warn_bg"],
        ["btn_ink", "btn_bg"],
        ["code_ink", "code_bg"],
        ["code_muted", "code_bg"],
        ["t_keyword", "code_bg"],
        ["t_string", "code_bg"],
        ["t_type", "code_bg"],
        ["t_number", "code_bg"],
        ["t_attr", "code_bg"],
        ["t_doc", "code_bg"],
        ["bad_text", "surface"],
        ["bad_text", "raised"],
        ["ink", "bad_soft"],
    ]
}

/// Every pair of a mark that is no text and its ground, [mark, ground] by token: the accent of the
/// focus ring, of the current part and chapter and of a state graph's start, on every ground it
/// stands on; the edge of a control (a button, a field, the menu button) on every ground (UXF-049,
/// UXF-037, UXF-033); the edge of a code block on the page (UXF-019); the colour of each move of a
/// state graph and of its broken state on the graph's ground (UXF-046). A mark needs the least
/// contrast of a graphic (wcag21, 1.4.11).
fn mark_pairs() -> List<List<String>> {
    [
        ["accent", "bg"],
        ["accent", "surface"],
        ["accent", "raised"],
        ["edge", "bg"],
        ["edge", "surface"],
        ["edge", "raised"],
        ["code_edge", "bg"],
        ["act_1", "surface"],
        ["act_2", "surface"],
        ["act_3", "surface"],
        ["act_4", "surface"],
        ["bad", "surface"],
    ]
}

/// The pairs of one scheme's tokens below the least contrast `least`, each a finding of the rule
/// low-contrast; a token a pair names that the scheme lacks is a finding too.
fn pair_findings(tokens: Map<String, List<Int>>, scheme: String, pairs: List<List<String>>,
    least: Number) -> List<Finding> {
    map(
        filter(
            pairs,
            |p| !has(tokens, p[0]) || !has(tokens, p[1])
                || contrast(tokens[p[0]], tokens[p[1]]) < least,
        ),
        |p| {
            rule: "low-contrast",
            at: "theme " + scheme,
            what: p[0] + " on " + p[1] + ": "
                + (if has(tokens, p[0]) && has(tokens, p[1]) {
                    str(contrast(tokens[p[0]], tokens[p[1]]))
                } else {
                    "no such token"
                })
                + " < "
                + str(least),
        },
    )
}

/// The pairs of a theme below their least contrast, in both schemes: text below `text`, any other
/// mark below `mark`.
fn contrast_findings(theme: Theme, text: Number, mark: Number) -> List<Finding> {
    flatten(
        map(
            ["light", "dark"],
            |s| pair_findings(theme[s], s, text_pairs(), text)
                + pair_findings(theme[s], s, mark_pairs(), mark),
        ),
    )
}

/// A colour as CSS.
fn css_rgb(c: List<Number>) -> String {
    "rgb(" + join_with(c, " ") + ")"
}

/// One hexadecimal digit, 0 to 15.
fn hex_digit(d: Int) -> String {
    slice("0123456789ABCDEF", d, d + 1)
}

/// A colour as a hex triplet, for the icon: a file a browser draws apart from the style sheet.
fn css_hex(c: List<Number>) -> String {
    "#" + join_with(map(c, |v| hex_digit(floor(v / 16)) + hex_digit(mod(v, 16))), "")
}

examples css_hex {
    case([11, 31, 42]) => "#0B1F2A";
    case([230, 237, 243]) => "#E6EDF3";
}

/// The tokens of one scheme as custom properties of the root, `_` in a name written `-`.
fn custom_properties(tokens: Map<String, List<Int>>) -> String {
    css_rule(":root", map(keys(tokens), |k| ["--" + replace(k, "_", "-"), css_rgb(tokens[k])]))
}

examples custom_properties {
    case(
        {ink: [11, 31, 42], accent_text: [8, 108, 92]},
    ) => ":root{--ink:rgb(11 31 42);--accent-text:rgb(8 108 92)}";
}

/// The style sheet: the tokens, light then dark under the reader's preference; then the rules
/// (design.css), the rules of each kind of block (`kinds`, in order), and last the adjustments for
/// narrow screens, reduced motion and print (media.css), which win over the rules before them.
fn style_sheet(theme: Theme, kinds: List<String>) -> String {
    custom_properties(theme.light) + "\n" + css_rule(
        "@media (prefers-color-scheme: dark)",
        custom_properties(theme.dark),
    )
        + "\n"
        + join_with([design_css()] + kinds + [media_css()], "\n")
}

/// The size a font declaration sets, from its value: a `font-size` value, or the size of a `font`
/// shorthand (after its style and weight, before its line height and family).
fn font_size_of(value: String) -> String {
    let m = regex_captures(
        trim(value),
        "(?:(?:italic|oblique|normal|small-caps|bold|bolder|lighter|[0-9]{3})\\s+)*((?:max|min|\
            clamp)\\([^)]*\\)|[^\\s/]+).*",
    );
    if m == null { trim(value) } else { m[1] }
}

examples font_size_of {
    case("600 .68rem/1 var(--font-text)") => ".68rem";
    case(".85rem") => ".85rem";
    case("max(.875rem, .86em) var(--font-mono)") => "max(.875rem, .86em)";
    case(
        "600 clamp(2.25rem, 4.2vw, 3.15rem)/1.08 var(--font-display)",
    ) => "clamp(2.25rem, 4.2vw, 3.15rem)";
}

/// Whether a size with no function around it can set text under `least` CSS pixels, at the root
/// size of 16 px: a length under it, a size relative to the text around it under that text's own
/// (`em` under 1, `%` under 100: nested, it shrinks again), a keyword under the default size.
fn plain_size_low(size: String, least: Number) -> Bool {
    let m = regex_captures(size, "([0-9]*\\.?[0-9]+)(rem|px|em|%)");
    if m == null {
        any(["smaller", "small", "x-small", "xx-small"], |k| k == size)
    } else if m[2] == "rem" {
        parse_number(m[1]) * 16 < least
    } else if m[2] == "px" {
        parse_number(m[1]) < least
    } else if m[2] == "em" {
        parse_number(m[1]) < 1
    } else {
        parse_number(m[1]) < 100
    }
}

/// Whether a font size can set text under `least` CSS pixels: a `max()` when each of its sizes can,
/// a `min()` when one can, a `clamp()` when its least can, any other size by plain_size_low.
fn size_low(size: String, least: Number) -> Bool {
    let f = regex_captures(size, "(max|min|clamp)\\((.*)\\)");
    let args = if f == null { [] } else { map(split(f[2], ","), |a| trim(a)) };
    if f == null {
        plain_size_low(size, least)
    } else if f[1] == "max" {
        all(args, |a| plain_size_low(a, least))
    } else if f[1] == "min" {
        any(args, |a| plain_size_low(a, least))
    } else {
        plain_size_low(args[0], least)
    }
}

examples size_low {
    case(".68rem", 14) => true;
    case(".875rem", 14) => false;
    case("12px", 14) => true;
    case(".86em", 14) => true;
    case("1.2em", 14) => false;
    case("max(.875rem, .86em)", 14) => false;
    case("min(.875rem, .86em)", 14) => true;
    case("clamp(2.25rem, 4.2vw, 3.15rem)", 14) => false;
    case("smaller", 14) => true;
}

/// The font declarations of a style sheet that can set text under `least` CSS pixels, each a
/// finding of the rule small-type: its selector and the size.
fn type_findings(css: String, least: Number) -> List<Finding> {
    flatten(
        map(
            regex_find_all(css, "([^{}]*)\\{([^{}]*)\\}"),
            |r| map(
                filter(
                    map(
                        regex_find_all(r[2], "(?:^|;)\\s*font(?:-size)?\\s*:\\s*([^;]*)"),
                        |d| font_size_of(d[1]),
                    ),
                    |s| size_low(s, least),
                ),
                |s| {rule: "small-type", at: "style.css", what: trim(r[1]) + ": " + s},
            ),
        ),
    )
}

examples type_findings {
    case(
        ".a { color: red; font: 600 .68rem/1 var(--font-text); }\n@media (x) {\n  .b { \
            font-size: .875rem; }\n  .c code { font-size: .9em; }\n}",
        14,
    ) => [
             {rule: "small-type", at: "style.css", what: ".a: .68rem"},
             {rule: "small-type", at: "style.css", what: ".c code: .9em"},
         ];
    case(
        ":root { --font-mono: monospace; }\n.a { font: max(.875rem, .86em) var(--font-mono); }",
        14,
    ) => [];
}

/// The rules of the style sheet (design.css). They name tokens (`var(--...)`) and never a colour;
/// type is the reader's own system faces.
data-input design_css {
    file: "design.css";
}

/// The adjustments of the style sheet for narrow screens, reduced motion and print (media.css).
data-input media_css {
    file: "media.css";
}
