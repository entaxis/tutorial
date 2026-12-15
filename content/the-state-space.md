# The state space

A scenario follows one run. The state space holds all of them: every state a system can be in, and every step from one state to another. The model checker builds the part a system can reach from its start and decides properties over every path in it.

## States and moves

A state is one value for every field of `state`, with the params fixed. The shelf has one field, `on_loan`, and three copies. It starts at 0. `lend` moves it up by one, `give-back` down by one. A refused step is no move at all: `lend` at 3 and `give-back` at 0 lead nowhere.

```graph name=shelf
```

`check-model library/Shelf` built this graph: 4 states and 10 transitions. 6 are the moves drawn here. The other 4 are idle steps, one in each state: the shelf waits and nothing changes. They let every path go on for ever, and the drawing leaves them out. A state where no operation can be taken is a deadlock, and the answer counts those in `deadlocks`; an idle step is no operation, so it hides none. The shelf has no deadlock: in every state it can lend or take a copy back. Every scenario of the shelf is a path through it. `lend-them-all` is the path 0, 1, 2, 3, then a refused step at 3.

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

```sh
entaxis-systems check-model library/Branch
```

It answers in JSON, one record per property. Part of the second:

```text
"property": "all-can-come-back",
"formula": "AG EF {state.north == 0 && state.south == 0}",
"verdict": "holds",
"states": 11,
"transitions": 41,
"deadlocks": 0,
"truncated": false,
"actions": 4,
```

`actions` counts the operations the search took. In this `check-model` result, `truncated` says whether a bound cut the search short. The third record reads `"verdict": "violated"`, as its `expect` asks, with the five steps as its `counterexample`. The command exits 1 only when a verdict is not the expected one.

For a depth-limited search, inspect the graph as well as the summary.

```sh
entaxis-systems explore library/Branch --depth 2 --graph branch.json
```

The summary reports `holds` and `truncated: false` for six states. In `branch.json`, `graphs[0].bounds.by` is `"depth"` and `depth_reached` is 1. The search discovered states at depth 2 but left them unexpanded. The verdict covers only the requested depth.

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

Without the `explore` block the search stopped at depth 4, saw 11 states and answered `holds`: the broken state is five steps from the start. Its answer showed `"depth": 4` and `"truncated": false`, and in the answer `truncated` only reports a bound on states or memory: the depth is what the search claims, not a bound, so nothing in the answer says that states lie further out. The graph says it: `explore --graph <file>` writes the graph with its `bounds`, and there `by` reads `"depth"` when a state was left unexpanded at the depth, `truncated` is then `true`, and `depth_reached` is the deepest level expanded (3 here, counted from 0). When the depth cut nothing, `by` is `null`. When a `holds` matters, raise the depth (`--depth 8`, or `explore { depth: 8; }`) until the answer stops changing, or run `check-model`, which has no depth bound by default and searches every reachable state up to its bounds on states (100 000) and memory (512 MB). When a bound cuts it short, its answer reads `"truncated": true` and the verdict `unknown`. `check-model --write-scenario <file>` writes the path it found as a scenario to run again.

| Aspect | `explore` | `check-model` |
|---|---|---|
| What it searches | runs of operations from the start, to a depth | every state the system can reach |
| What it decides | the invariants and offered guarantees | the properties the system declares, in CTL or LTL; `AG invariants` when it declares none |
| Its bounds | 4 steps, or `explore { depth: n; }` and `--depth` | 100 000 states and 512 MB, or `--max-states` and `--max-mb` |

## What a search takes

A search fixes every param: the declared values, or those `--set` gives, as in `--set keep=0`. Other commands vary a param. `breaking` finds the largest value that breaks no rule, and `sensitivity` how much each measure moves with each param. `optimize` finds the params that give an objective its best value.

By default a search takes the operations the system declares itself. A composition, a system made of parts joined by links, often declares none. `library/Library`, the shelf and the desk joined in [Contracts, ports and parts](contracts-and-parts.html), declares none: its operations are its parts'. So `check-model library/Library` takes no action and reaches one state. It does not answer `holds`: its verdict is `unknown`, with `"vacuous": true` and a note that no command was taken from the start, and it exits 3; `test` prints such a property as `skip`. `explore { actions: [...] }` lists the operations of parts to take, such as `"desk.check-out"`. An operation that takes an input is taken with the values `explore { inputs: {...} }` lists, such as `inputs: {"desk.check-out": {card: ["", "c-1"]}}`. Without a list the search tries few values of its own, or none, and they may miss what the guards accept. `check-model` reads the same block; with both lists the library reaches 4 states over 10 transitions. Read `actions` and `states` in an answer before you trust its `holds`.

## When a step needs an answer

Suppose the desk asks a card reader whether a card is valid. The borrower chooses which card to present. The reader decides whether to accept it. Put the card numbers in `explore.inputs` and the reader's possible replies in `explore.host`.

If the part is called `reader` and its operation `validate` declares a Boolean answer `ok`, add `host: {"reader.validate": [{ok: true}, {ok: false}]};` inside the system's `explore` block. The search tries each reply when it reaches the call. Look for `host` in a counterexample to see which reply it took.

Try a working example from the release. From the directory you unpacked, run

```sh
bin/entaxis-systems -w systems/specs --closure cloudbase-stores check-model cloudbase-stores/CloudFilesOnS3
```

Find `file-read-back-over-s3` in the output. The property asks whether a file can be read back after a write. Open `systems/specs/vendors/cloudbase-stores/cloudbase-stores.spec` and find `bucket.get_object` in the first `explore` block. The model supplies the reply, so you can run this check without an account or a network connection.

> [!IMPORTANT]
> `explore` and `check-model` search within bounds: a depth, a number of states, a size in memory. A verdict of `holds` says that no counterexample exists within them. For a system whose states never end, such as a counter with no limit, it is not a proof for every case. Give such a field a limit in a guard, as the shelf's `copies` limits `on_loan`.

`check-model --graph <file>` writes the graph it built into a file. The drawings on this page are drawn from those files; [How this site is made](how-this-site-is-made.html) shows how the production lays them out.
