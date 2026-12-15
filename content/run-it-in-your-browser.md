# Run it in your browser

Try a fourth loan with only three copies on the shelf. Run the scenarios below, then choose a row to see which step was refused and what happened to the shelf. The Entaxis interpreter runs in this tab through WebAssembly.

```runner system=library/LibraryInBrowser
```

## What you see

The rows are the scenarios of `library/LibraryInBrowser`, each with what `entaxis-systems` computed on the command line when this page was built. **Run them in this page** runs each scenario again here and compares the two answers value by value; a row whose answers are equal is marked as the same as the command line. Both answers come from one interpreter, built twice: a match shows that the WebAssembly build agrees with the command line, not that the language's rules are right. Click a scenario's name to step through it: each command, its answer or refusal, and the state it left behind.

**Take the steps yourself** sends your own steps to the same interpreter. Check out four books: the fourth is refused with `none-free`, the reason the desk's `require` names. Check one in, and the shelf has a copy again. A value that changed flashes.

## A placement in a browser

The library is placed in a browser page by a system that extends it:

```spec excerpt=library#placement
```

A placement says where each part of a composition runs. This one puts the shelf and desk together in a browser unit. The host, `synthesis/BrowserPage`, says what the unit may do. Its `view` names the parts to show and the operation and input for each button.

## Run a page locally

From the root of the tutorial checkout with the release installed as described in its README, run both commands. Open the address that the second command prints.

```sh
entaxis-systems synthesize library/LibraryInBrowser --target browser --verify --page --out unit
entaxis-systems serve-page unit
```

`--verify` compares the results from the full world and the smaller world sent to the browser. The `--page` flag writes `index.html` and `entaxis_systems.wasm` alongside `unit.json`. Without it the directory contains only the unit description and a fresh directory has no page to serve.

## The interpreter as WebAssembly

Release 0.7.3 ships the interpreter as `lib/entaxis_systems.wasm`, built from the same Core commit as the command line. The archive's `release.json` records the commit, byte count and SHA-256. This site embeds the module as base64 text in a script. It uses four exports, `alloc`, `call`, `free` and `memory`, to send requests and read replies as JSON.

| Request | Answer |
|---|---|
| `load` | keeps the unit's world in memory |
| `placed` | one scenario's row of the report the command line wrote |
| `steps` | every command of a scenario, its answer, and the state of each part after it |
| `session` | your steps from the start, each with its answer and the state |

The page loads the module only when you ask for a run, from files beside the page, in a web worker: a background thread of the page, so the page stays responsive while it runs. It reads nothing from another host, and it also runs when the page is opened from the file system.

> [!NOTE]
> The production, the system that writes this site ([How this tutorial is made](how-this-site-is-made.html)), holds the unit and the module to one build. A unit the command line computed with another commit than the module's breaks its rule `runner-version`, and the page is not written.
