# Functions and unknowns

Not every rule is a system. A rule that computes one value from others is a function, and it carries its own tests. This chapter also shows how entaxis treats a value it does not know, and where a value comes from.

## Functions with examples

`fn` declares a function of the package; every package that uses this one can call it. `examples` lists calls and the values they must give, and `test` runs each case.

```spec excerpt=library#fee
```

Expressions have conditionals, `match` (one branch per form a value can take), strings and patterns, and arithmetic. A lambda is a small function written in place, `|x| x * 2`; `map`, `filter`, `all` and `fold` take one and apply it over a list or a map, so `map([1, 2], |x| x * 2)` gives `[2, 4]`. A function reads nothing but its arguments.

## Check a receipt

Suppose the desk receives one loan receipt as a line of JSON. A successful parse tells you that the line is JSON. It still might describe two loans, leave out the card number or use the wrong type.

Use `let rows = json_lines(text);` to read the lines and check that the list has one entry before taking `rows[0]`. For a record declared as `Receipt` in your own package `loans`, `type_problems(rows[0], "loans/Receipt")` gives an empty list when the value fits. Check the problems before you change the loan count.

For an import that can continue past a bad line, `json_lines(text, {bad_lines: "skip"})` gives you `records` and `skipped`. Keep both. One good record can hide a rejected line if you only count the records.

## Unknown is not true

A value is known or unknown. Unknown spreads through every operator, except where the other side decides: `||` with a true side and `&&` with a false side. `known` and `default` test for it.

| Expression | Value |
|---|---|
| `unknown + 1` | unknown |
| `known(unknown + 1)` | false |
| `unknown > 2 && false` | false |
| `unknown > 2 \|\| true` | true |
| `default(unknown, 0)` | 0 |
| `!unknown`, `unknown == unknown` | unknown |

A rule that gives unknown fails; it does not pass. A guard that reads unknown refuses the operation. So a scenario cannot go green on a value nobody knows.

Unknown comes in from outside the model. When a system served over HTTP ([Deploy the shelf as a web service](deploy-a-web-service.html)) gets a request without a field its operation takes, that field is unknown, and a guard that reads it refuses. An operation can also call the outside world through a primitive, such as an HTTP request: `via boundary-http::http` in [A page, and the library in two containers](a-page-and-two-containers.html) is one. Under `test`, such a call that the scenario gives no answer for answers unknown.

Values also say where they come from. `#[source(tuned)]` on the shelf's `copies` marks a number someone chose, and `#[source(measured)]` one that was measured. `#[source(<name>)]` cites a document: the name is a `source` the package declares, with a reference and a citation, as the pillar `computer-science` declares `source comparison-wiki { ref: ...; cite: ...; }`. `entaxis-systems provenance` counts the values of the world by their source: authored, imported, derived, measured, cited, recalled, tuned and unknown.

A function is checked by its examples. A system is checked by its scenarios, and past them by the two audits of [Scenarios and tests](scenarios-and-tests.html). `derive-suite` writes the runs a declaration asks for; `mutants` finds the rules no scenario would miss. The model checker of [The state space](the-state-space.html) searches every state a system can reach, within its bounds.
