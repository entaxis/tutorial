/// The entaxis command line, `entaxis-systems`, as an installed program: the state graph the model
/// checker writes, the semantic difference of two packages as JSON, the build a binary is, and the
/// files and the time of a commit, read by the binary's own git code. Which release runs is the
/// directory of its binaries (`bin`), the only directory on the search path of each command it
/// starts.
package entaxis-cli;
use computer-science, boundary;

/// Command lines that check, run and compare specifications.
domain specification-cli within computer-science::program;

/// Two package files to compare, each a file or the name of a package of the world: the operands of
/// a difference. A caller's pair may carry more members of its own (a name, a file), so it is open.
#[open(true)]
struct DiffPair {
    a: String,
    b: String,
}

/// The world of a command: `-w` before each path; none, the manifest where the command starts.
fn ec_world(paths: List<String>) -> List<String> {
    flatten(map(paths, |p| ["-w", p]))
}

examples ec_world {
    case([]) => [];
    case(["a", "b"]) => ["-w", "a", "-w", "b"];
}

/// The environment a command adds: the release's binaries as the only search path, when named.
fn ec_env(bin: String) -> Map<String> {
    if bin == "" { {} } else { {PATH: bin} }
}

examples ec_env {
    case("") => {};
    case("dist/bin") => {PATH: "dist/bin"};
}

/// The model checker writing the state graph of a system into a file.
fn ec_check_model(world: List<String>, system: String, graph: String) -> List<String> {
    ["entaxis-systems"] + ec_world(world) + ["check-model", system, "--graph", graph]
}

examples ec_check_model {
    case(
        [],
        "lib/Shelf",
        "g.json",
    ) => ["entaxis-systems", "check-model", "lib/Shelf", "--graph", "g.json"];
}

/// The semantic difference of two packages as JSON, each a package file or the name of a package of
/// the world, the runs it makes kept under `home`.
fn ec_diff(world: List<String>, home: String, a: String, b: String) -> List<String> {
    ["entaxis-systems"] + ec_world(world) + ["--run-home", home, "diff", a, b, "--json"]
}

examples ec_diff {
    case(
        ["b/std"],
        "run",
        "a/std/x.spec",
        "b/std/x.spec",
    ) => [
             "entaxis-systems",
             "-w",
             "b/std",
             "--run-home",
             "run",
             "diff",
             "a/std/x.spec",
             "b/std/x.spec",
             "--json",
         ];
}

/// The time of a commit and of each commit before it, newest first, in seconds since 1970, read by
/// the binary's own git code.
fn ec_commit_time(repo: String, commit: String) -> List<String> {
    ["entaxis-systems", "repo", "-C", repo, "log", "--format", "%at", commit]
}

examples ec_commit_time {
    case(
        ".",
        "v0.1.0",
    ) => ["entaxis-systems", "repo", "-C", ".", "log", "--format", "%at", "v0.1.0"];
}

/// The files of a revision of a repository written under a directory, by the binary's own git code.
fn ec_archive(repo: String, rev: String, out: String) -> List<String> {
    ["entaxis-systems", "repo", "-C", repo, "archive", rev, out]
}

examples ec_archive {
    case(
        ".",
        "v0.1.0",
        "build/a",
    ) => ["entaxis-systems", "repo", "-C", ".", "archive", "v0.1.0", "build/a"];
}

/// What a command that failed left: its words, its exit and the start of its error. Nothing when it
/// ended with 0.
fn ec_failure(what: String, exit: Int, stderr: String) -> List<String> {
    if exit == 0 {
        []
    } else {
        [what + ": exit " + str(exit) + ": " + slice(trim(stderr), 0, 600)]
    }
}

examples ec_failure {
    case("diff", 0, "") => [];
    case("diff", 2, "no such file\n") => ["diff: exit 2: no such file"];
}

/// One release's `entaxis-systems`. Each operation runs one command to its end (several at once for
/// the differences) and keeps what it printed; a command that ends with another exit than 0 is kept
/// among the failures, with the start of its error.
#[domain(specification-cli)]
system EntaxisSystems {
    effects exec;

    params {
        /// The directory of the release's binaries; empty: the search path the run started with.
        bin: String = "";
    }

    state {
        runs: Int = 0;
        /// The line `--version` printed: version, commit, kernel.
        version: String = "";
        /// The graph files the model checker wrote.
        graphs: List<String> = [];
        /// The JSON text of each difference, in the order asked.
        diffs: List<String> = [];
        /// When the commit asked about was written, in seconds since 1970; 0 when not read.
        commit_time: Int = 0;
        /// The directories revisions were written under.
        archives: List<String> = [];
        failures: List<String> = [];
    }

    /// The build of the binary.
    operation version() answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: ["entaxis-systems", "--version"],
            stdin: "",
            env: ec_env(params.bin),
        }
    {
        update {
            failures: state.failures + ec_failure(
                "--version",
                default(answer.exit, 0),
                default(answer.stderr, ""),
            ),
            runs: state.runs + 1,
            version: trim(default(answer.stdout, "")),
        }
    }

    /// The state graph of a system, written by the model checker into `graph`.
    operation check-model(world: List<String>, system: String, graph: String)
        answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: ec_check_model(world, system, graph),
            stdin: "",
            env: ec_env(params.bin),
        }
    {
        let exit = default(answer.exit, 0);
        update {
            failures: state.failures + ec_failure(
                "check-model " + system,
                exit,
                default(answer.stderr, "") + default(answer.stdout, ""),
            ),
            graphs: state.graphs + (if exit == 0 { [graph] } else { [] }),
            runs: state.runs + 1,
        }
    }

    /// The difference of each pair of package files `{a, b}`, at most `at_once` at a time (0: as
    /// many as the host has processors), in a world of the paths `world`. Its answer is typed as
    /// boundary::exec_all answers it, a list of any values (ES408 on another type): per command its
    /// exit, stdout and stderr.
    operation diff-all(pairs: List<DiffPair>, world: List<String>, home: String, at_once: Int)
        answers { results: List<Any> }
        via boundary::exec_all {
            argvs: map(pairs, |p| ec_diff(world, home, p.a, p.b)),
            stdin: "",
            env: ec_env(params.bin),
            at_once: at_once,
        }
    {
        let results = default(answer.results, []);
        update {
            diffs: map(results, |r| r.stdout),
            failures: state.failures + flatten(
                map(
                    range(len(results)),
                    |i| ec_failure(
                        "diff " + pairs[i].a + " " + pairs[i].b,
                        results[i].exit,
                        results[i].stderr,
                    ),
                ),
            ),
            runs: state.runs + len(results),
        }
    }

    /// When a commit of a repository was written; a commit it cannot read leaves 0.
    operation commit-time(repo: String, commit: String)
        answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: ec_commit_time(repo, commit),
            stdin: "",
            env: ec_env(params.bin),
        }
    {
        let at = if default(answer.exit, 1) == 0 {
            default(parse_number(split(trim(default(answer.stdout, "")), "\n")[0]), 0)
        } else {
            0
        };
        update {
            commit_time: at,
            runs: state.runs + 1,
        }
    }

    /// Write the files of a revision of a repository under the directory `out`.
    operation archive(repo: String, rev: String, out: String)
        answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: ec_archive(repo, rev, out),
            stdin: "",
            env: ec_env(params.bin),
        }
    {
        let exit = default(answer.exit, 0);
        update {
            archives: state.archives + (if exit == 0 { [out] } else { [] }),
            failures: state.failures + ec_failure(
                "repo archive " + rev,
                exit,
                default(answer.stderr, ""),
            ),
            runs: state.runs + 1,
        }
    }

    confine {
        programs: ["entaxis-systems"];
    }

    stand_in {
        gap: "agent-cli-installed-program";
        risk: "low";
        what: "Each command starts entaxis-systems, an installed program, as a child process; \
            what it reads and writes is held by its own arguments, not by a confinement of ours.";
        tools: ["entaxis-systems"];
    }
}
