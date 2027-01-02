# Build a lending library in Entaxis

Your shelf has three copies of a book. What happens on the fourth loan? Write the lending rule, check every reachable state of the shelf and run the library in your browser.

```spec excerpt=library#lend
```

`lend` adds one to `state.on_loan`. When that count reaches `params.copies`, the next loan is refused with `none-left`.

## Before you start

This tutorial covers `entaxis:systems/1` and the two programs of Entaxis 0.7.5, `entaxis-systems` and `entaxis-realize`. It does not cover Entaxis 2, whose preview releases bring another program, `entaxis`, for `systems 2` specifications.

You can read the examples and [run the library in your browser](run-it-in-your-browser.html) without installing anything.

To follow along in a terminal, download Entaxis 0.7.5 from `https://github.com/entaxis/entaxis/releases`. That page lists the releases of several programs: take the one named `entaxis 0.7.5`. Choose Linux or macOS and the archive for your processor, x86_64 or ARM64. Check the download against its SHA-256 file, then unpack it. Add the archive’s `bin/` directory to your path for `entaxis-systems` and `entaxis-realize`.

[A first system](a-first-system.html) shows the two files you need. Put them in an empty directory and run the commands there. The lending library examples come from the same packages that the tutorial tests.

## Checked, run and built

The same text does three jobs:

- **Checked.** `entaxis-systems check` reads the file without running it. It refuses a name that does not resolve, or two systems joined by contracts that do not fit: the promises one offers and the other needs.
- **Run.** `entaxis-systems test` runs the scenarios, the tests written next to the system: three loans, then a fourth that must be refused with `none-left`. `check-model` goes further and visits every state the shelf can reach.
- **Built.** `entaxis-realize serve` answers HTTP requests with the same operations. `POST /loans` lends a copy, and the fourth answers 409 with `{"reason":"none-left"}`. The same command runs in a container image.

## What you will learn

- What a system is in entaxis: the values fixed for it (params), the values that change (state), the operations that change them, the promises it makes to others (contracts), the systems it is made of (parts), and the runs that test it (scenarios).
- Where entaxis stops and a proof assistant starts.
- How to write, test and search a small library of shelves and desks.
- What the commands do with a world, the packages loaded together, from `check` to model checking: a search of every state a system can reach.
- How the library runs in your browser, on the interpreter compiled to WebAssembly.
- How this site was produced by a system written in entaxis.
