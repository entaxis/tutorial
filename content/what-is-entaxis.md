# What entaxis is

Entaxis is a language for describing how a system works. You write what it holds, what it can do and what must stay true. The tools can then run it, explore its states and build a program from it.

You can [try the library in your browser](run-it-in-your-browser.html) or [set up the command line](index.html#before-you-start).

## Everything is a system

A shelf, a lending desk, a running service, an organisation and a specification are all systems. Every system is written with the same members:

- **params**: values fixed for one instance, such as how many copies of a book a shelf owns;
- **state**: values that change, such as how many copies are out on loan;
- **operations**: commands that change the state, each with the conditions it is refused on;
- **flows**: rates of change, for quantities that move continuously over time, such as water filling a tank (the library of these pages has none);
- **invariants**: what must hold in every state;
- **measures**: numbers the system reports during a run, such as how many copies are left;
- **ports** and **contracts**: a port is a named socket of a system; the contract on it lists the operations and promises one side offers and the other needs;
- **parts** and **links**: the systems a composition is made of, and the wires between their ports;
- **scenarios**: the tests, steps with the results they must give.

Here is one operation of a library shelf. It lends a copy, and it is refused, with a reason, when none is left.

```spec excerpt=library#lend
```

## A world, checked before it runs

Packages are loaded together into a world, and every command works on one world. A package names the packages it uses, and each package sits in a layer:

| Layer | What it holds |
|---|---|
| kernel | the language itself: for each kind of declaration, the rules it must hold |
| pillar | a science or a first principle: logic, math, physics, economics |
| std | the standard library, built on the pillars |
| domain | a field of work, built on pillars and the standard library |
| vendor | a format, protocol or provider someone else publishes |
| world | instances and worlds: the systems you write |

A package uses only its own layer or a lower one. The kernel is a package of the language too: it declares what every package, system and scenario must hold, and it is held to those rules itself.

`entaxis-systems check` reads the whole world without running it. Every name must resolve, and every link must join ports whose contracts fit. Every declaration must hold the kernel's rules: a system needs a domain, the area of work it is filed under, for one. It reports every problem it finds, and a world with a problem runs nothing. Running a system is `test`; searching its states is `explore` and `check-model`.

Release 0.7.2 ships 671 packages beside its binaries: 24 pillars, 70 packages of the standard library and one driver for it, 341 domains, 122 vendors, 112 examples, and one package of the project's logo and colours. A package of your own names the few it uses.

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

`entaxis-systems` is the command line of the language. It checks, tests, searches and compares a world: `check`, `test`, `explore`, `check-model` and more. [What you can do with it](what-you-can-do.html) maps them.

`entaxis-realize` realizes systems: it turns them into something that runs or is read outside the language. It writes a state field of a system as one file or a tree of them, writes a client library, and serves a system over HTTP. `serve` needs no generated code: it reads the package and runs it, so a container of it holds the binary and the package files. [Deploy the shelf as a web service](deploy-a-web-service.html) puts one in a container.

> [!NOTE]
> Entaxis checks; it does not prove. A scenario holds for the steps it runs. A search holds for the states it reaches within its bounds: a number of steps from the start, a number of states, a size in memory. The next chapter puts that next to a proof assistant.
