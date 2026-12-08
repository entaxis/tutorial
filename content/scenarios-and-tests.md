# Scenarios and tests

A scenario is a run of a system written down: where it starts, the steps it takes, and what must hold along the way. `entaxis-systems test` runs every scenario of the world. Two audits then ask what the scenarios leave out: which runs the declaration obliges, and which rules no scenario would miss if they were gone.

## A scenario, step by step

The examples of this chapter and the next use a second system of the library, a branch. It lends one title from two shelves, north with three copies and south with two. Its invariant says one copy stays in the building, and its guards hold back `keep` copies: with `keep` 1, a loan that would take the fifth copy out is refused.

```spec excerpt=library#branch
```

`let room = ...` names a value computed from the params: the copies the guards may lend, 4 with `keep` 1. The guards read it as `let.room`. With `keep` 0, `let.room` is 5, the guards let the last copy out, and the invariant breaks. The first draft of the branch did that; [The state space](the-state-space.html) finds the run by search.

One of its scenarios:

```spec excerpt=library#branch-scenarios
```

- `step lend-north() * 3` takes the same step three times.
- `refused(keep-one)` says the step must be refused, by the refusal named `keep-one`. An accepted step fails the scenario.
- `expect` at the end holds each expression in the state the run ends in. It can read `state`, `params`, the measures, and the events the run emitted.

The second scenario, `empty-shelves`, asks both shelves to take a copy back while none is out (refused `none-out`), then lends the south shelf until it is empty (refused `none-left`).

The next two examples use the desk of [Contracts, ports and parts](contracts-and-parts.html). Its `check-out(card)` is refused `no-card` without a card, and `none-free` when its state field `free` is 0. An accepted check-out sends the event `lent`, a message to whatever the desk is joined to.

A step can carry its own `expect`, checked right after that step. `events` holds every event of the run so far, so the first check-out shows one event:

```spec excerpt=library#step-expect
```

`given` starts a run from another state than the declared one. The desk below starts with no copy free, without steps to empty the shelf first:

```spec excerpt=library#given
```

## What a test run checks

`test` runs every scenario of every system and every example of every function in the world. After each step it also checks every invariant of the system, and every guarantee (a rule over the state that a contract promises) of a contract its ports offer. A run that passes through a broken state fails, even when it ends in a good one. It also runs the properties a system declares: formulas that must hold on every path, which the next chapter shows.

When a run differs, `test` says where and by how much. With the expectation of `lend-them-all` changed to two copies out, it prints:

```text
FAIL library/Shelf / lend-them-all
       end: expected state.on_loan == 2 (left 3, right 2)
```

`end` is the final `expect`; `left` and `right` are the values of the two sides. A step that is accepted where the scenario said refused reads `step 2 lend-south: accepted, expected refused`.

A system declared `#[extends(Shelf)]` is a shelf with more. It has every param, state field, operation and scenario of `Shelf`, and adds or redeclares its own. The scenarios it inherits run on it too, as obligations: a change that breaks what a shelf promised fails there. `test` counts them on its line `inherited:`. [Deploy the shelf as a web service](deploy-a-web-service.html) builds one.

## The scenarios a declaration obliges

`derive-suite` reads the declaration, not the scenarios. For every operation it wants a run where it is accepted, for every named refusal a run that meets it, for every invariant a run that witnesses it. It finds the shortest run to each and prints them:

```sh
entaxis-systems derive-suite library/Branch
```

```text
- name: lend-south-refused-keep-one
  summary: 'Derived: lend-south refused keep-one.'
  steps:
  - do: lend-north
  - do: lend-north
  - do: lend-north
  - do: lend-south
  - do: lend-south
    refused: true
    reason: keep-one
```

For the branch it derived 11 scenarios over 11 states and reported `0 target(s) unreached`. It searches the way `explore` does, trying every sequence of operations from the start, to 6 steps and 2,000 states unless `--depth` and `--max-states` say otherwise. A target it does not reach within them is listed as unreached. It prints the scenarios as YAML and writes nothing into the package: copy the ones you want into the file, as steps.

## Which rules no scenario pins

`mutants` changes one thing in an operation at a time: it drops a refusal or an effect, negates a guard, or emits another event in place of the declared one. It negates a guard whole; it does not change a comparison inside it, such as `<` into `<=`. A scenario at the edge pins those: `lend-them-all` asks for the fourth of three copies, which `<=` would lend. `mutants` then runs the passing scenarios against each change. A change that no scenario notices survives, and points at a rule nothing pins down. With the first two scenarios of the branch, `one-copy-stays` and `empty-shelves`, the audit printed:

```text
survived: lend-north drop-refusal none-left
survived: return-south drop-effect south
library/Branch: 16 mutant(s), 14 killed, 2 survived, over 2 passing scenario(s)
```

No scenario asked the north shelf for a fourth copy, so no run needed its `none-left`. No scenario took a copy back to the south shelf and looked at the shelf after. Two scenarios pin both:

```spec excerpt=library#branch-pins
```

Now the audit reads `16 mutant(s), 16 killed, 0 survived, over 4 passing scenario(s)`. The shelf and the desk went the same way: a `give-back` that changed nothing passed every test of the shelf until `a-copy-comes-back` checked it, and the desk's `none-free`, `lent` and the card check of `check-in` survived until `nothing-free`, `a-book-comes-back` and the `expect` on its events pinned them. Today the shelf reads 6 mutants, 6 killed, and the desk 12, 12 killed.

> [!TIP]
> `entaxis-systems accept <system> <scenario>` runs one scenario and writes what each failing `X == <constant>` measured into the package file, its layout kept. Use it to fill in a new scenario, then read what it wrote.

Scenarios check the runs someone wrote down. [The state space](the-state-space.html) checks every run, within bounds.
