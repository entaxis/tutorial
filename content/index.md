# Systems you can check, run and build

Entaxis is a language for describing systems so that the description can be checked, run and built from. This tutorial shows what that means, where it differs from a proof assistant such as Lean, and what you can do with it.

```spec excerpt=library#lend
```

That is one operation of a shelf in a library: `lend` counts one more copy out on loan, and when every copy is out it is refused, and the refusal has a name, `none-left`.

## What you will learn

- What a system is in entaxis: the values fixed for it (params), the values that change (state), the operations that change them, the promises it makes to others (contracts), the systems it is made of (parts), and the runs that test it (scenarios).
- Where entaxis stops and a proof assistant starts.
- How to write, test and search a small library of shelves and desks.
- What the commands do with a world, the packages loaded together, from `check` to model checking: a search of every state a system can reach.
- How the library runs in your browser, on the interpreter compiled to WebAssembly.
- How this site was produced by a system written in entaxis.

## Before you start

You need a release of entaxis unpacked on your machine. Releases are published at `https://github.com/entaxis/entaxis/releases`, one archive for Linux on x86_64 and one for macOS on arm64, each with its SHA-256 beside it; every command on these pages is `entaxis-systems` or `entaxis-realize` from its `bin/` directory. The release carries the standard library and a catalog of packages beside the binaries, so a package that uses them loads without anything else.

The examples are one package, `library`. [A first system](a-first-system.html) shows its file and the world file beside it; put both in an empty directory and run the commands there. Every example on these pages is cut from that package, which `entaxis-systems test` checks before a page is written.
