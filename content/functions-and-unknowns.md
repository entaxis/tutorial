# Functions and unknowns

Not every rule is a system. A rule that computes one value from others is a function, and it carries its own tests. This chapter also shows how entaxis treats a value it does not know, and where a value comes from.

## Functions with examples

`fn` declares a function of the package; every package that uses this one can call it. `examples` lists calls and the values they must give, and `test` runs each case.

```spec excerpt=library#fee
```

Expressions have conditionals, `match` (one branch per form a value can take), lambdas over lists and maps (`map`, `filter`, `all`, `fold`), strings and patterns, and arithmetic. A function reads nothing but its arguments.

## Unknown is not true

A value is known or unknown. Unknown spreads through every operator, except where the other side decides: `||` with a true side and `&&` with a false side. `known` and `default` test for it.

| Expression | Value |
|---|---|
| `unknown + 1` | unknown |
| `known(unknown + 1)` | false |
| `unknown > 2 && false` | false |
| `unknown > 2 \|\| true` | true |
| `default(unknown, 0)` | 0 |

A rule that gives unknown fails; it does not pass. A guard that reads unknown refuses the operation. So a scenario cannot go green on a value nobody knows.

Values also say where they come from. `#[source(tuned)]` on the shelf's `copies` marks a number that was chosen; a package declares its sources (a paper, a standard, a measurement with its file and date) and a value names the one it rests on. `entaxis-systems provenance` follows those chains for a declaration.

A function is checked by its examples. A system is checked by its scenarios, and past them by the two audits of [Scenarios and tests](scenarios-and-tests.html), `derive-suite` and `mutants`, and the model checker of [The state space](the-state-space.html).
