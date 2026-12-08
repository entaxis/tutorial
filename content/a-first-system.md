# A first system

This chapter writes one system, a shelf in a library, and tests it.

## A package and its world

A package is one `.spec` file. Make a directory with two files in it:

```text
library/
  entaxis.world.yaml
  library.spec
```

The world file names what every command loads: your file, and the two layers of the release your package builds on. `<release>` is the directory you unpacked it into, as an absolute path or one relative to the world file:

```yaml
format: entaxis:systems-world/1
roots: [library.spec, <release>/systems/specs/pillars, <release>/systems/specs/std]
```

The package file opens with its name, the packages it uses, and its domain:

```spec excerpt=library#package
```

`use` makes the declarations of other packages readable here: `economics`, a pillar (a base package for one science), and `synthesis`, the package of the standard library that places systems, which [Run it in your browser](run-it-in-your-browser.html) needs. `::` reads a name of another package. A package of your own needs neither: with no `use` line and `domain lending;`, it loads on its own.

A domain is an area of knowledge, and it only sorts systems. `domain lending within economics::exchange` puts the area `lending` under the area `exchange` of `economics`, which the pillar sums up as "parties trading goods, services and money": a loan is such a trade. `#[domain(lending)]` on a system places it there, and `check` refuses a system without a domain. Every problem `check` prints carries a code, this one ES101. It also wants a `///` line, the summary, above the package, each domain and each system: without one it prints ES101 too. Every command below runs in this directory and finds the world file by itself.

## The shelf

A shelf owns some copies of one title and lends them out. `copies` is a param: it is fixed for one shelf, and `#[source(tuned)]` says where the number comes from: someone chose it, it was not measured or taken from a document ([Functions and unknowns](functions-and-unknowns.html) shows the other sources). `on_loan` is state: it changes. The invariant says what must hold in every state. It does not stop an operation, and `check` does not evaluate it. `test` fails any run that reaches a state where it does not hold, and the model checker of a later chapter searches for such a state. A measure is what the shelf reports: it is sampled during a run, and `#[aggregate(last)]` reports the last sample (`max`, `min` and `mean` report the largest, the smallest and the average). `port loans: offers lending` says the shelf offers the contract `lending` to whoever joins it. A contract lists the operations a system offers and what it promises about its state. `lending` is declared in the same file; the next chapter shows it and the joining. A shelf of your own can leave the port line out until then.

```spec excerpt=library#shelf-head
```

## Operations and refusals

An operation changes the state. Each `require` states a condition; when it is false the operation is refused, and `else none-left` gives the refusal its name. A caller, a scenario or another system sees that name, not only that something failed. `update` lists the new values of the state fields the operation changes; a field it does not list keeps its value. The operations, and the scenarios after them, go inside the braces of `system Shelf`, below the port. These operations take no input; one that does declares it, `operation check-out(card: String)`, and a step passes it by name, `step check-out(card: "c-1")`.

```spec excerpt=library#shelf-ops
```

## Scenarios are the tests

A scenario is a list of steps and the results they must give. `step lend() * 3` lends three times. `refused(none-left)` expects a refusal for that reason, so the scenario fails when the shelf refuses for any other one. After every step the invariants are checked, and `expect` checks the state and the measures at the end.

```spec excerpt=library#shelf-scenarios
```

The file holds two more scenarios, written the same way. `a-copy-comes-back` lends twice, gives one back and expects `state.on_loan == 1`. `nothing-to-give-back` expects `give-back()` refused `none-out` and `state.on_loan == 0`.

## Run it

```sh
entaxis-systems check
entaxis-systems test --system library/Shelf
entaxis-systems simulate library/Shelf lend-them-all
```

`library/Shelf` names the system `Shelf` of the package `library`, not a path. `check` loads the world, your package and the part of the standard library it uses, and prints every problem with its code and place. `test` runs the scenarios:

```text
ok   library/Shelf / lend-them-all
ok   library/Shelf / a-copy-comes-back
ok   library/Shelf / nothing-to-give-back
3 scenario(s), 0 failed
```

`simulate` prints one run as JSON: the params, the state at the end, the measures, and every step with what it gave. The fourth `lend` of `lend-them-all` reads, shortened:

```text
{
  "do": "lend",
  "accepted": false,
  "result": {
    "refused": "none-left",
    "guard": "state.on_loan < params.copies"
  }
}
```

> [!TIP]
> Name every refusal. A scenario that expects `refused(none-left)` fails when the shelf refuses for another reason, so a guard added later cannot pass a test that was written for a different one.
