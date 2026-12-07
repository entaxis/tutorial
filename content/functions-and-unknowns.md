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
| `!unknown`, `unknown == unknown` | unknown |

A rule that gives unknown fails; it does not pass. A guard that reads unknown refuses the operation. So a scenario cannot go green on a value nobody knows.

Unknown comes in from outside the model. When a system served over HTTP ([Deploy the shelf as a web service](deploy-a-web-service.html)) gets a request without a field its operation takes, that field is unknown, and a guard that reads it refuses. Under `test`, a call to the outside world that the scenario gives no answer for answers unknown.

Values also say where they come from. `#[source(tuned)]` on the shelf's `copies` marks a number someone chose. `entaxis-systems provenance` counts the values of the world by their source: tuned, measured, cited, derived, unknown and more.

A function is checked by its examples. A system is checked by its scenarios, and past them by the two audits of [Scenarios and tests](scenarios-and-tests.html), `derive-suite` and `mutants`, and the model checker of [The state space](the-state-space.html).
