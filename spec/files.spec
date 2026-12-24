/// What a file of this repository may not be. `task check` judges every file git tracks with these
/// rules: `entaxis-systems rules check --book tutorial-files/Files --on repository`, then `--on
/// text`, exit 1 with each file that breaks one.
package tutorial-files;
layer world;
use agent-rules;

/// The repositories of Entaxis hold no Python: no file with the name of one, and none whose first
/// line starts a Python interpreter.
#[extends(agent-rules::RuleBook), domain(agent-rules::agent-rules)]
system Files {
    params {
        title = "The files of the tutorial's repository";
        rules = [
            {
                id: "no-python-file",
                section: "Files",
                says: "No tracked file ends in .py, .pyw or .pyi.",
                source: "",
                scope: "",
                on: "repository",
                severity: "error",
                provenance: {
                    who: "the organization",
                    at: "2026-12-23",
                    said: "The repositories of Entaxis hold no Python.",
                },
                check: "!matches_regex(r.path, '^.*[.](py|pyw|pyi)$')",
                found: "'the repositories of Entaxis hold no Python: ' + r.path",
                advice: "",
                examples: {
                    pass: [
                        {path: "spec/ux.spec", ext: "spec"},
                        {path: "content/py.md", ext: "md"},
                    ],
                    fail: [
                        {path: "tools/report.py", ext: "py"},
                        {path: "tools/window.pyw", ext: "pyw"},
                        {path: "tools/types.pyi", ext: "pyi"},
                    ],
                },
            },
            {
                id: "no-python-first-line",
                section: "Files",
                says: "No tracked file starts with a line that starts a Python interpreter.",
                source: "",
                scope: "",
                on: "text",
                files: ["**"],
                severity: "error",
                provenance: {
                    who: "the organization",
                    at: "2026-12-23",
                    said: "The repositories of Entaxis hold no Python.",
                },
                check: "r.line != 1 || !startswith(r.raw, '#!') || !contains(r.raw, 'python')",
                found: "'the repositories of Entaxis hold no Python: ' + r.file",
                advice: "",
                examples: {
                    pass: [
                        {file: "tools/report", line: 1, raw: "#!/bin/sh"},
                        {file: "content/tools.md", line: 1, raw: "# Not python"},
                        {file: "content/tools.md", line: 9, raw: "#!/usr/bin/env python3"},
                    ],
                    fail: [{file: "tools/report", line: 1, raw: "#!/usr/bin/env python3"}],
                },
            },
        ];
    }
}
