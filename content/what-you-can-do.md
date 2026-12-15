# What you can do with it

A world of packages is something the commands read, run, search and build from. This chapter is a map of them, in the order of the loop. Each command is one of `entaxis-systems`, unless it says `entaxis-realize`; `--help` after any of them prints its options.

For a system of your own, three commands are the whole loop: `check` loads it and lists every problem, `test` runs its scenarios and examples, and `explore` or `check-model` searches its states for a broken rule. The rest of this map is for when you build from systems, run them, or follow them over time. For a service in a container, the short path is `entaxis-realize serve` in an image: [Deploy the shelf as a web service](deploy-a-web-service.html) takes it.

## Specify and check

| Command | What it does |
|---|---|
| `check` | reads every package against the kernel's rules and the rules the package declares itself, without running it, and prints every problem |
| `fmt` | rewrites `.spec` files in their canonical form, comments kept |
| `query` | reads the world as a graph and selects from it |
| `refs`, `spans` | where a name is used and where each declaration is written |
| `diff` | the difference of two declarations or packages: interface, structure and behaviour |

`query` follows the edges between declarations. Which systems offer the contract `lending`?

```sh
entaxis-systems query "contract library/lending <- offers <- port | select _key"
```

```text
value
library/Shelf
1 row(s)
```

## Simulate and validate

| Command | What it does |
|---|---|
| `test` | runs every scenario and every function's examples |
| `simulate` | runs one scenario and prints its trace: params, state, measures, steps |
| `explore` | searches the states of a system by sequences of its operations, up to a depth |
| `check-model` | builds the reachable state graph and decides temporal properties |
| `mutants` | runs the passing scenarios against one-change mutants and lists the survivors |
| `derive-suite` | writes the scenarios a declaration obliges, and lists what it could not reach |
| `optimize` | searches the params and variants of an objective for its best value |
| `sensitivity`, `breaking` | how much each measure moves with each param, and where a param starts to break a rule |
| `equivalent` | whether two systems give the same answers to the same commands, up to a bound; or whether one refines another: every run of it is a run of the other |

`derive-suite library/Shelf` writes five scenarios over the shelf's 4 states: `lend` accepted, `lend` refused with `none-left`, `give-back` accepted, `give-back` refused with `none-out`, and the invariant witnessed.

Try a scenario from the 0.7.4 catalog. Two browsers send requests over separate WebSocket connections. Can a reply go to the wrong browser? From the unpacked release directory, run the model.

```sh
bin/entaxis-systems -w systems/specs --closure sip-websocket simulate sip-websocket/SipWebSocketServer two-browsers
```

In the trace, `state.sent` sends the reply for call `a1` to connection `c1` and the reply for `b1` to `c2`. The measures report `peak_connections` of 2 and `misrouted_replies` of 0 for this run. The simulation opens no network connections.

## Realize and execute

| Command | What it does |
|---|---|
| `plan` | finds a chain of adapters from a system you have to the kind of system you want |
| `run` | runs a plan; without `--execute` it is a dry run |
| `entaxis-realize simulate` | runs a scenario and writes one state field as a file, or as a tree of files |
| `entaxis-realize validate` | checks a written document against its format's published schema and rules |
| `entaxis-realize client` | writes a typed client library of a system's HTTP interface |
| `entaxis-realize serve` | serves a system over its operations' HTTP bindings |
| `synthesize` | turns a placed composition into its placement model, a program per unit (one place a placement puts parts: a process, a container, a browser page), or a page that runs in a browser |
| `realize` | compiles a system into a WebAssembly program, through a form of its own in between, the code IR |
| `service` | runs one unit of a placement as a long-running service |
| `oci` | writes, pushes and pulls container images in the OCI format, the one Docker runs, with no container engine; `oci site` packs a static site |
| `kube` | applies files such as a Helm chart renders to a Kubernetes cluster, through its API, and reads their status |
| `entaxis-realize write` | writes a linked program as a Rust package |

An adapter is a declared step that turns a system of one kind into another, such as building a program from its source, importing, deploying or observing it. `plan` finds a path of adapters, and `run` takes it. The later chapters use `serve`, `synthesize`, `service` and `entaxis-realize simulate`; none of them needs a plan.

A placement says where each part of a composition runs: a pod of a cluster, a machine, a browser, and how the parts reach each other. [Run it in your browser](run-it-in-your-browser.html) shows one placement, and [A page, and the library in two containers](a-page-and-two-containers.html) one of two units. From it the standard library's `synthesis` package writes a Helm chart (the package a Kubernetes cluster installs an application from: `Chart.yaml`, values and templates), a `compose.yaml`, and a `Containerfile` per unit that starts `FROM scratch`. A unit runs in the interpreter, as WebAssembly, or as a native Rust or Go program. Every scenario of the placed system runs again through the placement, and `synthesize --target drive` runs them against the built programs themselves. That ties a build to its specification by tests, not by a proof.

`entaxis-realize simulate` is how this site is written: a system's scenario fills a state field with files, and the command writes them out.

## Observe and evolve

| Command | What it does |
|---|---|
| `observe`, `observe-world` | read declared instances from what runs and report where they differ from their declaration |
| `score` | scores the world by the measures its rules declare, and with `--against` judges a change |
| `gaps` | reads the log of what the language cannot say yet |
| `provenance` | where a declaration and each of its values come from |

## A typical session

```sh
entaxis-systems check
entaxis-systems test
entaxis-systems explore library/Shelf --depth 6
entaxis-systems mutants library/Shelf
entaxis-systems derive-suite library/Shelf
```

Write, `check` until the world loads clean, `test` until the scenarios pass, then let `explore`, `mutants` and `derive-suite` show what the scenarios do not cover yet.

> [!WARNING]
> `run --execute` acts on the machine: it runs the steps of a plan for real. Read the dry run first.
