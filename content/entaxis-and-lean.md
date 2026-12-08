# Entaxis and Lean

Lean and entaxis both read a formal text and check it, and they answer different questions. Lean asks whether a statement is true in every case and accepts a proof that it is. Entaxis asks whether a system does what its description says, runs it to find out, and builds the system from the same text.

## What Lean is

Lean is a proof assistant and a programming language. A theorem is a type, and a proof is a term of that type; a small kernel checks the term. A proof covers every case at once: every natural number, every list, every input of a function. Lean's library of mathematics holds a large body of results proved this way. Finding a proof is work: tactics, small programs that each build a piece of a proof, search for parts of it, and a person or a program supplies the rest.

## What entaxis does instead

Entaxis has no proof method. The evidence it gives is of four kinds:

- a **test**: a scenario run, its steps and what they gave;
- an **exploration**: the states a search reached within a bound, with no invariant broken;
- a **reference**: a value measured or published outside the model, which the model's value must match within a stated margin;
- an **endorsement**: a person or a body vouching for a claim.

Each is as strong as what was run. `explore` says so itself: it confirms only that no counterexample was found within its bound. Only the first two are checks a program runs: a reference is a value compared with one from outside, and an endorsement records who vouches.

## Side by side

| Aspect | Lean | entaxis |
|---|---|---|
| You write | definitions, theorems and proofs | systems: state, operations, contracts, parts, scenarios |
| The question | is this true in every case? | does this system do what it says, in these runs and states? |
| Evidence | a proof term the kernel checks | scenarios, invariants at every sample, bounded search, model checking |
| Reach of a result | every case | the runs made and the states within a bound |
| Time and quantities | modelled by hand | flows over time, measures and units in the language |
| What comes out | checked theorems, and programs compiled to native code | simulations and plans; websites, API services and client libraries; programs as WebAssembly or native binaries; container images, Helm charts (the packages a Kubernetes cluster installs from) and Compose files |

## Where each is ahead

Lean is ahead where a guarantee must hold for every input: a property of an algorithm, a bound in arithmetic, the safety of a protocol over runs of any length. Its trusted base is small, and a proof can be checked again by a second, independent checker.

Entaxis is ahead where a system must be described as a whole and then run: its parts and how they are wired, where each part runs, what it measures over time, what it becomes (services, binaries, libraries, pages, container images and the charts that deploy them), and whether those still pass its scenarios. It has a simulator with measures, and writers that build all of these from the same text. [Deploy the shelf as a web service](deploy-a-web-service.html) builds one: a service in a container image.

It also has a model checker, `check-model`. When the states a system can reach are finite and fit its bounds, it visits every one and decides temporal properties over every run. A temporal property says how states may follow each other along a run, such as "from every state, every copy can still come back". It is written as a formula of the logics CTL and LTL: for a branch of two shelves, that one is `AG EF {state.north == 0 && state.south == 0}`, which [The state space](the-state-space.html) reads letter by letter. When a bound cuts the search short, the verdict is `unknown`, not `holds`. The bounds are a number of states and a size in memory, and flags raise them.

The trusted base of entaxis is its two release binaries. A verdict is as right as the interpreter and the model checker inside them, and no second program checks it again.

## Using both

The two fit together. A property that must hold in every case is Lean's to prove; the system it sits in is entaxis's to describe, run and build. An export of a system's transitions and invariants to a proof assistant has been proposed for entaxis; it is not built. Until it is, a result of entaxis is as strong as the scenarios and bounds behind it; `explore` and `check-model` report the depth and the number of states behind each verdict.

> [!TIP]
> Read a green `test` as "these scenarios pass", a `holds` from `explore` as "no counterexample within this depth", a `holds` from `check-model` that was not `truncated` as "true in every state the system can reach", and a Lean proof as "true in every case".
