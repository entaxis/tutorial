# Contracts, ports and parts

One system is rarely the whole story. This chapter adds a lending desk and joins it to the shelf, through a contract that says what the desk can count on.

## A contract

A contract is what a port promises: the operations it exposes, and guarantees that hold over the state of the system that offers it. The shelf offers `lending`: never more copies out than it owns.

```spec excerpt=library#lending
```

`operations([...])` names the operations a system that offers the contract must have: `check` refuses a shelf without `give-back` (ES402). The shelf declares the offer in one line, `port loans: offers lending;`. Every guarantee of an offered contract is checked after every step of every run, as an invariant is.

## A system that needs one

The desk checks books out to members. Its port `shelf` requires `lending`, so the desk is meant to sit next to a system that offers it; `check` refuses a link to a port whose contract does not fit (ES401). A check-out needs a card and a free copy. When it is accepted, `emit lent` sends the event `lent`; a refused operation sends nothing.

```spec excerpt=library#desk
```

`given { free: 0 }` starts the scenario from another state than the declared one. The desk on its own cannot know how many copies are free; the library tells it.

## Parts and links

A library is a composition: two parts and a link between them. `link desk.shelf -> shelf.loans` joins the port `shelf` of the part `desk` to the port `loans` of the part `shelf`. It delivers the desk's event `lent` to the shelf's operation `lend`, and it carries the number of free copies from the shelf to the desk. Carries settle in the same instant, so the desk always reads what the shelf has left. One step is the operation, every delivery it causes and the carries; the invariants are checked once, after all of them. A carry cannot cross from one process to another: [A page, and the library in two containers](a-page-and-two-containers.html) shows what changes. An event can also carry fields, declared like `event answered { answer: Any, cost: Number }`, and a delivery passes them to the operation it calls as its input; `lent` carries none.

```spec excerpt=library#library
```

The invariant of the library says that the desk and the shelf agree on how many books are out.

## A flaw a scenario found

The first version of this library had no carry and no `none-free`. A fourth check-out was accepted by the desk, and the `lend` it delivered was refused by the shelf: the desk counted four books out, the shelf three. One run of one scenario showed it; the last two steps of its trace, abridged:

```text
{ "do": "desk.check-out", "accepted": true }
{ "do": "shelf.lend", "delivered": "desk.lent", "accepted": false,
  "result": { "refused": "none-left" } }
```

The carry gives the desk what the shelf has left, the desk refuses with `none-free`, and the invariant turns any later disagreement into a failed run.

The searches of release 0.3.0 would not have found this flaw. They do not step the operations of a composition's parts: `check-model library/Library` reaches the start state alone and answers `holds`, with `"actions": 0` in its answer.

```sh
entaxis-systems test --system library/Library
```

```text
ok   library/Library / check-outs-lend-copies
ok   library/Library / a-fourth-check-out-is-refused
ok   library/Library / a-returned-copy-goes-out-again
3 scenario(s), 0 failed
```

> [!NOTE]
> A delivered event that is refused does not undo the step that emitted it. Write the composition so the sender cannot ask for what the receiver will refuse, and state the agreement between them as an invariant. On a link marked `#[atomic(true)]`, the receiver's refusal refuses the sender's step too; [A page, and the library in two containers](a-page-and-two-containers.html) uses one.

The desk also takes books back: `check-in` emits `returned`, which the link delivers to the shelf's `give-back`. [Run it in your browser](run-it-in-your-browser.html) runs this library on the page, scenarios and your own steps.
