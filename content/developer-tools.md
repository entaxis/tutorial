# Developer tools

You write entaxis in a terminal and in an editor, and agents will use it too. The command line comes with every release. The language server, the editor support and the tools for agents live in the repository `entaxis-dev-tools` and come in an archive of their own. They are written in entaxis themselves.

## The command line

A release holds two programs. `entaxis-systems` checks, tests, formats, explores, model-checks and compares a world: 67 commands in 0.7.0. `entaxis-realize` writes what systems render and serves them: 13 commands, among them `simulate`, `serve` and `client`. [What you can do with it](what-you-can-do.html) maps the commands by task.

- **A world.** Each command loads the files the `-w` paths name, as in `entaxis-systems -w library.spec -w <release>/systems/specs/pillars -w <release>/systems/specs/std check`. Without `-w` it looks upward for `entaxis.world.yaml` and loads its `roots` ([A first system](a-first-system.html) shows one).
- **Run records.** Every run writes its record under `.entaxis-run/`, or under the directory `ENTAXIS_RUN_HOME` names. They are for reading runs back (`metrics`, `metrics diff`); keep the directory out of version control.
- **For other tools.** Many commands answer in JSON with `--json`. `entaxis-systems features` prints what the build offers as JSON: its commit, its 67 commands, its 226 built-in functions with their arity, and the 26 environment variables it reads. `tokens`, `spans` and `refs` give the tokens of a file, where each declaration is written, and every name with the declaration it resolves to. Editors and generators build on these.
- **One layout.** `fmt` rewrites a `.spec` file in its canonical form, and `fmt --check` says whether a file is in it.

## The language server

`entaxis-lsp` speaks the Language Server Protocol (LSP), which editors use to ask a language's tool for problems, completions and definitions, on its standard input and output, so any editor with an LSP client can use it. It is a package of entaxis, `language-server`. The system `Server` answers the protocol, and the system `Wire` frames its messages. The interpreter runs it: `entaxis-systems run --system language-server/Wire --serve`. Like any system it has scenarios and properties. Its first release checked five temporal properties of `Server` over its whole state graph, 12 states and 72 transitions: for example, shutdown is final and every open document can be closed.

What it gives you:

- **Problems.** Syntax errors at once. After typing pauses for 300 ms, the check of the whole project over the open texts, which also names closed files that the change breaks. In the tools' own measurement, ten edits 50 ms apart on the standard library's `math` package start one check, not ten, published 942 ms after the last edit, and completion answers in 42 ms while you type.
- **Reading.** Semantic tokens (colours by what a name is, not how it is spelled), the outline, folding, selection ranges, hover with the documentation of each field of the language, signature help, inlay hints, document links and colours.
- **Navigation across files and packages.** Definition, declaration, type definition, implementation, references, the type and call hierarchies, and workspace symbols. References and rename go by scope: a state field, an input, a parameter and a function of the same name stay apart.
- **Writing.** Completion of keywords where they fit, names in scope, members, inherited params and state fields, and packages, with the `use` line added. Code actions that fix a problem or refactor, rename, and formatting through `fmt`, which never drops a comment.

A session with this tutorial's folder open, and `params.copies` in `lend` of `library.spec` mistyped as `params.copie`. These are the server's answers, shortened:

```text
initialize          23 capabilities, answered in 152 ms
didOpen             1 problem, 564 ms after the file opened:
                    58:15 ES301 "state.on_loan < params.copie" reads params.copie,
                    which is not declared; did you mean copies?
hover on lend       operation lend()  ·  Line 58.  ·  Lend one copy; refused when none is left.
definition          #[extends(Shelf)] → library.spec, line 36
references          Shelf → library-web.spec, line 204; library.spec, lines 109 and 343
completion          after params.copie: copies
```

A folder with an `entaxis.world.yaml` is checked over the roots it names, like `entaxis-systems check` there. Any other folder is checked against the whole catalog the server was built with: the packages that come with a build of the language. `ENTAXIS_LSP_CATALOG` names another catalog.

> [!NOTE]
> Use `entaxis-dev-tools 0.4.3` with entaxis 0.6.3. Keep this pair in a separate directory for the editor. The other chapters use entaxis 0.7.0.

## Install the tools

The [release list](index.html#before-you-start) has separate entries for entaxis 0.6.3 and entaxis-dev-tools 0.4.3. Download both archives and their SHA-256 files. Check each download, then unpack the tools inside the entaxis directory, beside `bin/` and `systems/`. For Linux on x86-64, run these commands.

```sh
sha256sum -c entaxis-0.6.3-x86_64-unknown-linux-gnu.tar.gz.sha256
sha256sum -c entaxis-dev-tools-0.4.3.tar.gz.sha256
tar xzf entaxis-0.6.3-x86_64-unknown-linux-gnu.tar.gz
tar xzf entaxis-dev-tools-0.4.3.tar.gz -C entaxis-0.6.3-x86_64-unknown-linux-gnu
```

`entaxis-dev-tools/` then holds three launchers: `lsp/bin/entaxis-lsp`, the language server; `lsp/bin/entaxis-dap`, a debugger of scenarios over the Debug Adapter Protocol; and `mcp/bin/entaxis-dev-mcp`, the MCP server. Each first checks that the release around it is the one it was built for: beside another release it stops with exit code 1 and names the release it runs on and where to unpack it. An editor shows that message.

On macOS use `shasum -a 256 -c` and the archive for `aarch64-apple-darwin` on Apple silicon or `x86_64-apple-darwin` on Intel. The language server and MCP server read the reference chapters in `docs/reference/` from the entaxis release. See `entaxis-dev-tools/README.md` for editor setup.

## Editors

- **VS Code.** The extension `entaxis-vscode` starts the server for `.spec` files. Install it with `code --install-extension entaxis-dev-tools/vscode/entaxis-vscode-0.4.3.vsix`, then set `entaxis.server.command` in the user settings to the absolute path of `lsp/bin/entaxis-lsp`. It brings a grammar generated from the language's own, so `.spec` code is coloured in hovers, in diff views and in Markdown code fences marked `spec` too. A dashed name is one word, `///` comments continue on Enter, and a status bar item restarts the server or shows its log. Copy Reference copies `pkg/Name`, and in the terminal a `pkg/Name` or an ES code is a link: Ctrl+click opens the declaration, or the code's entry in the format document. A setting that starts a program can only be set by the user, and nothing runs in Restricted Mode.
- **Helix.** `editors/helix/` holds a tree-sitter grammar for `.spec` files (the parser format Helix highlights with), generated from the language's own grammar, with its highlight queries and a `languages.toml`. Copy that file to `~/.config/helix/languages.toml`, replace each `@root@` with the absolute path of `entaxis-dev-tools/`, link the queries and run `hx --grammar build`, which needs a C compiler. Helix then highlights `.spec` files, highlights the YAML, JSON, Markdown, CSS and JavaScript inside raw blocks, shows the server's problems, and runs the debugger with `:debug-start scenario <file> <scenario>`.
- **Other editors.** Any editor that starts a language server on standard input and output can start `lsp/bin/entaxis-lsp`. A configuration for Neovim is planned, generated like the other two.

Its `languages.toml` names the server and the grammar (shortened):

```text
[language-server.entaxis-lsp]
command = "@root@/lsp/bin/entaxis-lsp"

[[language]]
name = "entaxis"
scope = "source.entaxis"
file-types = ["spec"]
comment-token = "//"
language-servers = ["entaxis-lsp"]
grammar = "entaxis"
```

## For agents: MCP and a Claude Code plugin

`entaxis-dev-mcp` is an MCP server (Model Context Protocol: how an agent's model calls tools), written in entaxis like the language server. Its 44 tools come in eight groups:

- **docs**: the sections of the format, the constructs, the built-in functions, the keywords and examples.
- **query**: references, spans, semantic differences, provenance, and what a system inherits and offers.
- **simulate**: simulate, run a scenario, explore, model-check, and compare two systems for equivalence.
- **stats**: metrics, quality, scores, measures and sizes.
- **visualize**: a composition, a state machine, a refinement or a run, drawn as a diagram.
- **synthesise**: derive the scenarios a system obliges, run mutants, suggest expectations and accept them.
- **refactor** and **edit**: rename, code actions, formatting, and reading and changing a file by its outline, then check and test.

An edit is shown first and written only when the agent applies it, and only inside the workspace. The protocol itself is in the catalog too: release 0.6.3 has the package `mcp` (`domains/mcp.spec`), whose system `McpSession` agrees on one protocol version and calls a tool only with the arguments its input schema requires.

For Claude Code, the plugin `entaxis` bundles the language server, the MCP server and the knowledge to use them. `claude --plugin-dir entaxis-dev-tools/plugin` loads it for one session. Its skills cover the language, verifying, navigating and setting up. Its commands `/entaxis:check`, `/entaxis:test`, `/entaxis:review` and `/entaxis:new-package` run the tools, and its agents write and review packages. One agent works with the MCP tools, the language server and reading alone, without a shell or a file editor.

## How the tools are checked

The tools are held to what they ask of other code:

- **Their own systems.** Each of their 24 systems is model-checked, 62 properties in all, and the scenarios each obliges are derived: 119, none unreached. The count of surviving mutants may only go down.
- **Agents with them.** Ten tasks (refactor, rename with traps, repair, repair of a model, synthesis, mutants, analysis, analysis through inheritance, a move, writing a package) are graded by entaxis itself, each run three times in five setups, from no plugin to MCP tools only. In the latest suite 149 of 150 runs passed. With the whole plugin, the median run took 6 turns and 8.7 s, against 5 turns and 14.6 s without it. With MCP, the question about inheritance takes one `query` call, 2 turns and 3 to 4 s, against 9 turns and 29 s without the plugin. In the tools-only setup an agent needs 2 to 4 times the turns where a tool is missing, such as moving a declaration.
