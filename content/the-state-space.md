# The state space

A scenario follows one run. The state space holds all of them: every state a system can be in, and every step from one state to another. The model checker builds the part a system can reach from its start and decides properties over every path in it.

## States and moves

A state is one value for every field of `state`, with the params fixed. The shelf has one field, `on_loan`, and three copies. It starts at 0. `lend` moves it up by one, `give-back` down by one. A refused step is no move at all: `lend` at 3 and `give-back` at 0 lead nowhere.

```graph name=shelf
```

`check-model library/Shelf` built this graph: 4 states and 10 transitions. 6 are the moves drawn here. The other 4 are idle steps, one in each state, in which nothing happens; they let every path go on for ever, and the drawing leaves them out. A state where no operation can be taken is a deadlock, and the answer counts those in `deadlocks`. Every scenario of the shelf is a path through it. `lend-them-all` is the path 0, 1, 2, 3, then a refused step at 3.

## Two fields, a grid

The branch of [Scenarios and tests](scenarios-and-tests.html) keeps one title on two shelves, `north` and `south`, and holds back `keep` copies. Two fields make a grid: `north` across, `south` down. Four values of `north` times three of `south` make 12 states, and the branch reaches 11 of them. The corner (3, 2), every copy out, is not among them. Each way there passes (3, 1) or (2, 2), with four copies out: there the lend from the full shelf is refused `none-left` and the other `keep-one`.

```graph name=branch
```

## A property is about every path

A scenario says what holds after the steps it wrote. A property says what holds on every path. The branch declares three:

```spec excerpt=library#branch-properties
```

The formulas are CTL. `A` is every path and `E` some path; `G` is every state along it and `F` some state along it. A name in braces, such as `{state.north == 0 && state.south == 0}`, is an expression of the system, and `invariants` is all of its invariants.

- `AG invariants`: in every state on every path, the invariants hold.
- `AG EF {...}`: from every state reached, some path still leads back to every copy in. No state traps a copy. No finite scenario can say that.
- `params`, `expect` and `length` check a variant: with `keep` 0, the invariant must break, and the shortest path to the break must have 5 steps.

`check-model` also decides LTL formulas, which speak of each path on its own (`G F p`: `p` holds again and again along it), and a property can declare weak or strong fairness for operations, `fairness: {weak: ["return-north"]}`. Weak fairness leaves out the paths that skip such an operation for ever while it stays possible. `entaxis-systems test` runs every declared property with the scenarios, so these three are checked on every test run.

## The first draft and its counterexample

The first draft of the branch had no `keep`: its guards let all five copies out. The model checker builds that variant from the property's params and finds the state where the invariant breaks, (3, 2), and the shortest path to it.

```graph name=branch keep=0
```

The path is three loans from the north shelf and two from the south. A scenario that took those steps would have found the fault. Nobody had to write it.

## Explore: runs to a depth

`explore` searches runs of the system's operations up to a depth and stops at the first state where an invariant or an offered guarantee breaks. The branch sets the depth in its declaration, `explore { depth: 6; }`, and with `keep` 0 the search returns the same five steps:

```sh
entaxis-systems explore library/Branch --set keep=0
```

Part of its answer, each step on one line:

```text
"ok": false,
"states": 12,
"depth": 5,
"counterexample": {
  "steps": [
    {"do": "lend-north", "input": {}},
    {"do": "lend-north", "input": {}},
    {"do": "lend-north", "input": {}},
    {"do": "lend-south", "input": {}},
    {"do": "lend-south", "input": {}}
  ],
  "broken": [
    "invariant of library/Branch broken: state.north + state.south < params.north_copies + params.south_copies"
  ],
  "state": {"north": 3, "south": 2}
}
```

Without the `explore` block the search stopped at depth 4, saw 11 states and answered `holds`: the broken state is five steps from the start. Its answer showed `"depth": 4` and `"truncated": false`, and `truncated` only reports a bound on states or memory, not the depth, so nothing in it says that states lie further out. When a `holds` matters, raise the depth (`--depth 8`, or `explore { depth: 8; }`) until the answer stops changing, or run `check-model`, which has no depth bound by default and searches every reachable state up to its bounds on states (100 000) and memory (512 MB). When a bound cuts it short, its answer reads `"truncated": true` and the verdict `unknown`. `check-model --write-scenario <file>` writes the path it found as a scenario to run again.

## What a search takes

A search fixes every param: the declared values, or those `--set` gives, as in `--set keep=0`. `breaking`, `sensitivity` and `optimize` are the commands that vary a param.

A search takes the operations the system declares. One that takes an input is taken only with the values `explore { inputs: {...} }` lists, such as `inputs: {"check-out": {card: ["", "c-1"]}}`; without them, it is not taken. The searches of 0.3.0 do not step the operations of a composition's parts, so `check-model library/Library` reaches one state and answers `holds`. Read `actions` and `states` in an answer before you trust its `holds`.

> [!IMPORTANT]
> `explore` and `check-model` search within bounds: a depth, a number of states, a size in memory. A verdict of `holds` says that no counterexample exists within them. For a system whose states never end, such as a counter with no limit, it is not a proof for every case. Give such a field a limit in a guard, as the shelf's `copies` limits `on_loan`.

The drawings on this page come from the graphs `check-model --graph` wrote; [How this site is made](how-this-site-is-made.html) shows how the production lays them out.
