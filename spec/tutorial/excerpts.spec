part tutorial;

/// Whether a line marks where an excerpt starts or ends.
fn is_excerpt_mark(l: String) -> Bool {
    matches_regex(trim(l), "// (?:excerpt|end) [a-z0-9-]+")
}

/// Lines joined, the indent they share taken off, blank lines at either end dropped.
fn dedent(ls: List<String>) -> String {
    let filled = filter(ls, |l| trim(l) != "");
    let cut = if len(filled) == 0 {
        0
    } else {
        min(map(filled, |l| len(l) - len(regex_replace(l, "^ +", ""))))
    };
    regex_replace(join_with(map(ls, |l| slice(l, cut, len(l))), "\n"), "^\\n+|\\n+$", "")
}

examples dedent {
    case(["", "    a", "", "      b", ""]) => "a\n\n  b";
}

/// A text with the braces it leaves open closed, one line each, every one indented to its depth: a
/// region that ends inside a block still shows a whole declaration.
fn close_braces(t: String) -> String {
    let open = len(regex_find_all(t, "\\{")) - len(regex_find_all(t, "\\}"));
    t + join_with(
        map(
            range(max(open, 0)),
            |k| "\n" + join_with(map(range(open - 1 - k), |x| "    "), "") + "}",
        ),
        "",
    )
}

examples close_braces {
    case("a {\n    b {\n        c;") => "a {\n    b {\n        c;\n    }\n}";
    case("a;") => "a;";
}

/// The lines of a region: those between `// excerpt <name>` and `// end <name>`, or every line when
/// the name is empty; the marks of other regions left out, the braces it leaves open closed. Null
/// when the region is not there.
fn region(lines: List<String>, name: String) -> String? {
    let s = if name == "" {
        -1
    } else {
        default(find(range(len(lines)), |i| trim(lines[i]) == "// excerpt " + name), -2)
    };
    let e = if name == "" {
        len(lines)
    } else {
        default(find(range(len(lines)), |i| i > s && trim(lines[i]) == "// end " + name), -2)
    };
    if s == -2 || e == -2 {
        null
    } else {
        close_braces(dedent(filter(slice(lines, s + 1, e), |l| !is_excerpt_mark(l))))
    }
}

examples region {
    case(["a", "  // excerpt x", "    b", "  // end x"], "x") => "b";
    case(["a"], "x") => null;
    case(
        ["s {", "  // excerpt x", "  t {", "    u;", "  // end x", "  }", "}"],
        "x",
    ) => "t {\n  u;\n}";
}

// excerpt excerpt
/// The text an excerpt names, `<package>#<region>` or `<package>`, cut from the package's own files
/// as the world loaded them. Null when the package or the region is not there.
fn excerpt(ref: String, specs: Map<String, String>) -> String? {
    let src = default(specs[split(ref, "#")[0]], null);
    if src == null {
        null
    } else {
        region(split(src, "\n"), if contains(ref, "#") { split(ref, "#")[1] } else { "" })
    }
}
// end excerpt
