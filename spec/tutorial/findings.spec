part tutorial;

/// A finding: the rule broken, where, and what was found.
fn finding(rule: String, at: String, what: String) -> Any {
    {rule: rule, at: at, what: what}
}

/// Whether no finding of a rule is open.
fn no_finding(findings: List<Any>, rule: String) -> Bool {
    !any(findings, |f| f.rule == rule)
}

// excerpt rules
/// Every rule a production holds the site to, read from the refusals of publish: its name, the
/// stage that finds a break of it, and what it asks.
fn rules() -> List<Any> {
    map(
        filter(
            find(decl("tutorial/Production").operations, |o| o.name == "publish").refuse,
            |r| r.reason != "out-of-order",
        ),
        |r| {rule: r.reason, stage: split(r.summary, ": ")[0], asks: split(r.summary, ": ")[1]},
    )
}

// end rules
/// Whether a finding was recorded no earlier than the stage its rule names: that stage, an
/// operation, has run by the stage the production is at.
fn found_in_time(f: Any, at: String) -> Bool {
    index_of(
        pluck(decl("tutorial/Production").operations, "name"),
        find(rules(), |r| r.rule == f.rule).stage,
    )
        < index_of(decl("tutorial/Stage").enum, at)
}
