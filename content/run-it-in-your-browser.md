# Run it in your browser

The library of the earlier chapters runs on this page. It is not a recording: the interpreter of the language, compiled to WebAssembly, loads the library's package and runs its scenarios and your steps in this tab.

```runner system=library/LibraryInBrowser
```

## What you see

The rows are the scenarios of `library/LibraryInBrowser`, each with what `entaxis-systems` computed on the command line when this page was built. **Run them in this page** runs each scenario again here and compares the two answers value by value; a row whose answers are equal is marked as the same as the command line. Both answers come from one interpreter, built twice: a match shows that the WebAssembly build agrees with the command line, not that the language's rules are right. Click a scenario's name to step through it: each command, its answer or refusal, and the state it left behind.

**Take the steps yourself** sends your own steps to the same interpreter. Check out four books: the fourth is refused with `none-free`, the reason the desk's `require` names. Check one in, and the shelf has a copy again. A value that changed flashes.

## A placement in a browser

The library is placed in a browser page by a system that extends it:

```spec excerpt=library#placement
```

A placement says where each part of a composition runs; it changes where the parts run, not what they do. This one puts the shelf and the desk into one unit, a place where parts run together. A unit runs on a host, a system of `synthesis` that says what the unit may do: `synthesis/BrowserPage` is a browser page. The unit's kind is `browser`; a unit can also be a `process` or a `deployment`. Its `view` names the controls a reader gets, each a button with the operation it calls and its input, and the parts the page shows. `synthesize` turns it into the request the page sends the interpreter:

```sh
entaxis-systems synthesize library/LibraryInBrowser --target browser --out unit
```

That writes `unit/unit.json`: the 35 declarations of 6 packages the library reaches, cut from the checked world, the view, and the expected results with the commit of the build that computed them.

## The interpreter as WebAssembly

The module is the interpreter of release 0.7.0, built from the same commit as its binaries as WebAssembly: `lib/entaxis_systems.wasm` of the release archive, 12,140,386 bytes, and it imports nothing. This site carries that file, as base64 text in a script; the archive's `release.json` names its commit and its SHA-256. `entaxis-systems synthesize --target browser --page` writes it beside a page of your own, and `entaxis-systems serve-page` serves the two. The page calls four of its exports, `alloc`, `call`, `free` and `memory`; a request goes in as JSON and the answer comes back as JSON:

| Request | Answer |
|---|---|
| `load` | keeps the unit's world: 6 packages, 35 declarations |
| `placed` | one scenario's row of the report the command line wrote |
| `steps` | every command of a scenario, its answer, and the state of each part after it |
| `session` | your steps from the start, each with its answer and the state |

The page loads the module only when you ask for a run, from files beside the page, in a web worker: a background thread of the page, so the page stays responsive while it runs. It reads nothing from another host, and it also runs when the page is opened from the file system.

> [!NOTE]
> The production, the system that writes this site ([How this tutorial is made](how-this-site-is-made.html)), holds the unit and the module to one build. A unit the command line computed with another commit than the module's breaks its rule `runner-version`, and the page is not written.
