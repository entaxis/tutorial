# What entaxis is

Entaxis is a language for describing systems so that the description can be checked, run and realized. You write what a system holds, what it does and what must stay true; the tools check the description, run it, search its states and build programs and files from it.

## Everything is a system

A shelf, a lending desk, a running service, an organisation and a specification are all systems. Every system is written with the same members:

- **params**: values fixed for one instance, such as how many copies of a book a shelf owns;
- **state**: values that change, such as how many copies are out on loan;
- **operations**: commands that change the state, each with the conditions it is refused on;
- **flows**: rates of change, for quantities that move continuously over time, such as water filling a tank (the library of these pages has none);
- **invariants** and **measures**: what must hold in every state, and what the system reports;
- **ports** and **contracts**: what a system offers to others and what it needs from them;
- **parts** and **links**: the systems a composition is made of, and how they are wired;
- **scenarios**: the tests, steps with the results they must give.

Here is one operation of a library shelf. It lends a copy, and it is refused, with a reason, when none is left.

```spec excerpt=library#lend
```

## A world, checked before it runs

Packages are loaded together into a world, and every command works on one world. A package names the packages it uses, and each package sits in a layer:

| Layer | What it holds |
|---|---|
| kernel | the language itself: for each kind of declaration, the rules it must hold (a metaspec) |
| pillar | a science or a first principle: logic, math, physics, economics |
| std | the standard library, built on the pillars |
| domain | a field of work, built on pillars and the standard library |
| vendor | a format, protocol or provider someone else publishes |
| world | instances and worlds: the systems you write |

A package uses only its own layer or a lower one. The kernel is a package of the language too: it declares what every package, system and scenario must hold, and it is held to those rules itself. `entaxis-systems check` reads the whole world and reports every problem it finds; a world with a problem runs nothing.

Release 0.3.0 ships 638 package files beside its binaries: 24 pillars, 64 packages of the standard library, 325 domains, 113 vendors, 111 examples, and one brand: the project's logo and colours written as data, which a page can wear.

## The loop

The project describes its work as one loop of seven phases:

1. **Specify**: the system written as data, with its parts, boundaries, contracts and invariants.
2. **Compose**: systems connected through the contracts they declare.
3. **Simulate**: scenarios and measures with expected ranges, run on the model.
4. **Validate**: evidence, every check passed or failed.
5. **Execute**: the running system, realized from the specification.
6. **Observe**: measured behaviour, and the drift: where what runs no longer matches its specification.
7. **Evolve**: a deliberate change to the specification, and the loop again.

## Two programs

`entaxis-systems` is the command line of the language: `check`, `test`, `simulate`, `explore`, `check-model`, `mutants`, `query`, `plan` and more. `entaxis-realize` writes what leaves the language as files: a state field of a system as one file or a tree of them, a model, a client library, and it validates written documents against the schemas of their formats.

> [!NOTE]
> Entaxis checks; it does not prove. A scenario holds for the steps it runs, and a search for the states it reaches within its bound. The next chapter puts that next to a proof assistant.
