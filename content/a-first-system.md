# A first system

Build a library shelf with three copies of a book. Lend all three and check that the shelf refuses a fourth loan.

## A package and its world

Create a directory called `library` with two files. Run the commands in this chapter from that directory.

```text
library/
  entaxis.world.yaml
  library.spec
```

Copy the following into `entaxis.world.yaml`. Replace both occurrences of `<release>` with the path to the unpacked release directory. You can use an absolute path or one relative to the world file.

```yaml
format: entaxis:systems-world/1
roots: [library.spec, <release>/systems/specs/pillars, <release>/systems/specs/std]
```

For `library.spec`, copy the next three code blocks into the same file, in order. The first names the package, its dependencies and its domain.

```spec excerpt=library#package
```

The `use` line makes two packages available. The shelf uses the `exchange` domain from `economics`. A later chapter uses `synthesis` to [run the library in a browser](run-it-in-your-browser.html). The `::` in `economics::exchange` reads a name from another package.

The domain groups systems by subject. The `///` lines describe the package and its domain. Keep them when you copy the code. A missing summary or a system without a domain gives the diagnostic ES101.

## The shelf

Append this contract to `library.spec`. It names the two operations a shelf must offer and promises that the shelf will never lend more copies than it owns.

```spec excerpt=library#lending
```

Append the complete `Shelf` system below the contract. The line `port loans: offers lending;` connects the shelf to the promise you just declared.

```spec excerpt=library#shelf
```

The parameter `copies` stays fixed for a shelf. Its source, `tuned`, means someone chose the number. The state field `on_loan` changes with each loan or return. The invariant requires it to stay between zero and the number of copies.

The measure `available` reports how many copies remain. `#[aggregate(last)]` selects the last sample of a run. Other choices include `max`, `min` and `mean`.

## Operations and refusals

The `lend` operation first checks `state.on_loan < params.copies`. If that condition holds, `update` adds one to `on_loan`. Otherwise the operation refuses the loan with the reason `none-left` and leaves the state unchanged.

The `give-back` operation does the reverse. It refuses with `none-out` if there is nothing to return.

## Scenarios are the tests

In `lend-them-all`, `step lend() * 3` lends all three copies. The next step expects `refused(none-left)`. A different refusal fails the test. The final `expect` checks both the state and the measure.

The second scenario returns one of two borrowed copies. The third tries to return a copy to a full shelf. The test runner checks the invariant and the contract after every step.

## Run it

```sh
entaxis-systems check
entaxis-systems test --system library/Shelf
entaxis-systems simulate library/Shelf lend-them-all
```

`library/Shelf` selects the system `Shelf` in the package `library`. The first command checks the declarations. Look for `0 problem(s)` in the summary. The second runs the scenarios. These are the result lines from `test`.

```text
ok   library/Shelf / lend-them-all
ok   library/Shelf / a-copy-comes-back
ok   library/Shelf / nothing-to-give-back
3 scenario(s), 0 failed
```

The last command prints the run as JSON. Look at the fourth step in `steps`. These fields show which check refused the loan.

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
