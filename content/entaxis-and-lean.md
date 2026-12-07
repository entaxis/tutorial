# Entaxis and Lean

Lean and entaxis both read a formal text and check it, and they answer different questions. Lean asks whether a statement is true in every case and accepts a proof that it is. Entaxis asks whether a system does what its description says, runs it to find out, and builds the system from the same text.

## What Lean is

Lean is a proof assistant and a programming language. A theorem is a type, and a proof is a term of that type; a small kernel checks the term. A proof covers every case at once: every natural number, every list, every input of a function. Lean's library of mathematics holds a large body of results proved this way. Finding a proof is work: tactics, small programs that each build a piece of a proof, search for parts of it, and a person or a program supplies the rest.

## What entaxis does instead

Entaxis has no proof method. The evidence it gives is of four kinds:

- a **test**: a scenario run, its steps and what they gave;
- an **exploration**: the states a search reached within a bound, with no invariant broken;
- a **reference**: a value measured or published outside the model, held to a tolerance;
- an **endorsement**: a person or a body vouching for a claim.

Each is as strong as what was run. `explore` says so itself: it confirms only that no counterexample was found within its bound.

## Side by side

| | Lean | entaxis |
|---|---|---|
| You write | definitions, theorems and proofs | systems: state, operations, contracts, parts, scenarios |
| The question | is this true in every case? | does this system do what it says, in these runs and states? |
| Evidence | a proof term the kernel checks | scenarios, invariants at every sample, bounded search, model checking |
| Reach of a result | every case | the runs made and the states within a bound |
| Time and quantities | modelled by hand | flows over time, measures and units in the language |
| What comes out | checked theorems, and programs compiled to native code | simulations and plans; websites, API services and client libraries; programs as WebAssembly or native binaries; container images, Helm charts (the packages a Kubernetes cluster installs from) and Compose files |

## Where each is ahead

Lean is ahead where a guarantee must hold for every input: a property of an algorithm, a bound in arithmetic, the safety of a protocol over runs of any length. Its trusted base is small, and a proof can be checked again by a second, independent checker.

Entaxis is ahead where a system must be described as a whole and then run: its parts and how they are wired, where each part runs, what it measures over time, what it becomes (services, binaries, libraries, pages, container images and the charts that deploy them), and whether those still pass its scenarios. It has a model checker that visits every reachable state one by one and decides temporal properties, which say how states follow each other along every run, a simulator with measures, and writers that build all of these from the same text.

## Using both

The two fit together. A property that must hold in every case is Lean's to prove; the system it sits in is entaxis's to describe, run and build. An export of a system's transitions and invariants to a proof assistant has been proposed for entaxis; it is not built. Until it is, a result of entaxis is as strong as the scenarios and bounds behind it; `explore` and `check-model` report the depth and the number of states behind each verdict.

> [!TIP]
> Read a green `test` as "these scenarios pass", a `holds` from `explore` as "no counterexample within this depth", and a Lean proof as "true in every case".
