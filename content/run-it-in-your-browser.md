# Run it in your browser

The library of the earlier chapters runs on this page. It is not a recording: the interpreter of the language, compiled to WebAssembly, loads the library's package and runs its scenarios and your steps in this tab.

```runner system=library/LibraryInBrowser
```

## What you see

The rows are the scenarios of `library/LibraryInBrowser`, each with what `entaxis-systems` computed on the command line when this page was built. **Run them in this page** runs each scenario again here and compares the two answers value by value; a row whose answers are equal is marked as the same as the command line. Click a scenario's name to step through it: each command, its answer or refusal, and the state it left behind.

**Take the steps yourself** sends your own steps to the same interpreter. Check out four books: the fourth is refused with `none-free`, the reason the desk's `require` names. Check one in, and the shelf has a copy again. A value that changed flashes.

## A placement in a browser

The library is placed in a browser page by a system that extends it:

```spec excerpt=library#placement
```

A placement says where each part of a composition runs. This one puts the shelf and the desk into one browser unit; its `view` names the controls a reader gets and the parts the page shows. `synthesize` turns it into the request the page sends the interpreter:

```sh
entaxis-systems synthesize library/LibraryInBrowser --target browser --out unit
```

That writes `unit/unit.json`: the 35 declarations of 6 packages the library reaches, cut from the checked world, the view, and the expected results with the commit of the build that computed them.

## The interpreter as WebAssembly

The module is the interpreter of release 0.3.0, built from the same commit as its binaries for the target `wasm32-unknown-unknown`: 6,679,380 bytes, and it imports nothing. The page calls four of its exports, `alloc`, `call`, `free` and `memory`; a request goes in as JSON and the answer comes back as JSON:

| Request | Answer |
|---|---|
| `load` | keeps the unit's world: 6 packages, 35 declarations |
| `placed` | one scenario's row of the report the command line wrote |
| `steps` | every command of a scenario, its answer, and the state of each part after it |
| `session` | your steps from the start, each with its answer and the state |

The page loads the module only when you ask for a run, from files beside the page, in a web worker: a background thread of the page, so the page stays responsive while it runs. It reads nothing from another host, and it also runs when the page is opened from the file system.

> [!NOTE]
> The production holds the unit and the module to one build: a unit the command line computed with another commit than the module's is a finding of the rule `runner-version`, and the page is not written.
