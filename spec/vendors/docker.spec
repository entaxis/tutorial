/// Docker's command line, `docker`, as an installed program: build an image, run a container from
/// it with its ports published on the loopback address, read the address a port is published on,
/// restart it, read its log, wait for a line of its log, remove it and its volume; and the same for
/// the services of a compose file. Every container it starts carries the label its caller names
/// (`label`), so the machine it runs on can tell whose it is; the specification holds none.
package docker;
use computer-science, boundary;

/// Engines that build container images and run containers from them.
domain container-cli within computer-science::program;

/// The label flags of a container: one `key=value` label, or none.
fn dk_label(label: String) -> List<String> {
    if label == "" { [] } else { ["--label", label] }
}

/// The label as compose writes labels: a mapping of its key to its value.
fn dk_labels(label: String) -> Map<String, String> {
    if label == "" {
        {}
    } else {
        from_entries(
            [
                {
                    key: split(label, "=")[0],
                    value: join_with(slice(split(label, "="), 1, len(split(label, "="))), "="),
                },
            ],
        )
    }
}

examples dk_labels {
    case("") => {};
    case("owner.pid=7") => {"owner.pid": "7"};
    case("a=b=c") => {a: "b=c"};
}

/// Build an image from a build file and a directory, tagged; prints the image's id only.
fn dk_build(context: String, file: String, tag: String) -> List<String> {
    ["docker", "build", "--quiet", "--tag", tag, "--file", file, context]
}

/// Run a container in the background: its name, each port published on a free port of the loopback
/// address, each volume (`name:/path`), the label, the image.
fn dk_run(name: String, image: String, ports: List<String>, volumes: List<String>,
    label: String) -> List<String> {
    ["docker", "run", "--detach", "--name", name] + flatten(
        map(ports, |p| ["--publish", "127.0.0.1::" + p]),
    )
        + flatten(map(volumes, |v| ["--volume", v]))
        + dk_label(label)
        + [image]
}

examples dk_run {
    case(
        "s",
        "img:1",
        ["8080"],
        ["s:/data"],
        "owner.pid=7",
    ) => [
             "docker",
             "run",
             "--detach",
             "--name",
             "s",
             "--publish",
             "127.0.0.1::8080",
             "--volume",
             "s:/data",
             "--label",
             "owner.pid=7",
             "img:1",
         ];
}

/// A command of compose over a project of compose files.
fn dk_compose(project: String, files: List<String>, args: List<String>) -> List<String> {
    ["docker", "compose", "--project-name", project] + flatten(map(files, |f| ["--file", f]))
        + args
}

examples dk_compose {
    case(
        "p",
        ["a.yaml", "b.json"],
        ["up", "--detach"],
    ) => [
             "docker",
             "compose",
             "--project-name",
             "p",
             "--file",
             "a.yaml",
             "--file",
             "b.json",
             "up",
             "--detach",
         ];
}

/// The first address a port answers with (`127.0.0.1:32768`), from what `port` printed.
fn dk_address(stdout: String) -> String {
    default(first(lines(stdout)), "")
}

examples dk_address {
    case("127.0.0.1:32768\n[::1]:32768\n") => "127.0.0.1:32768";
    case("") => "";
}

/// What a command that failed left: its words, its exit and the start of its error. Nothing when it
/// ended with 0.
fn dk_failure(what: String, exit: Int, stderr: String) -> List<String> {
    if exit == 0 {
        []
    } else {
        [what + ": exit " + str(exit) + ": " + slice(trim(stderr), 0, 600)]
    }
}

/// One docker command line. Each operation runs one command to its end and keeps what it needs of
/// its output; a command that ends with another exit than 0 is kept among the failures. Waiting for
/// a line of a log follows the log until the line comes (no polling), then stops following.
#[domain(container-cli)]
system Docker {
    effects exec, fs;

    params {
        /// The label every container it starts carries, `key=value`; empty: none.
        label: String = "";
    }

    state {
        runs: Int = 0;
        /// The id of the image built last.
        image: String = "";
        /// The address a port was published on, asked last.
        address: String = "";
        /// The log read last, standard output then standard error.
        log: String = "";
        /// The process following a log, 0 when none does.
        follower: Int = 0;
        /// The compose file that labels each service, once written.
        override: String = "";
        failures: List<String> = [];
    }

    /// Build an image.
    operation build(context: String, file: String, tag: String)
        answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: dk_build(context, file, tag),
            stdin: "",
            env: {},
        }
    {
        update {
            failures: state.failures + dk_failure(
                "build " + tag,
                default(answer.exit, 0),
                default(answer.stderr, ""),
            ),
            image: trim(default(answer.stdout, "")),
            runs: state.runs + 1,
        }
    }

    /// Start a container in the background.
    operation run(name: String, image: String, ports: List<String>, volumes: List<String>)
        answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: dk_run(name, image, ports, volumes, params.label),
            stdin: "",
            env: {},
        }
    {
        update {
            failures: state.failures + dk_failure(
                "run " + name,
                default(answer.exit, 0),
                default(answer.stderr, ""),
            ),
            runs: state.runs + 1,
        }
    }

    /// The address a port of a container is published on.
    operation port(name: String, port: String) answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: ["docker", "port", name, port + "/tcp"],
            stdin: "",
            env: {},
        }
    {
        update {
            address: dk_address(default(answer.stdout, "")),
            failures: state.failures + dk_failure(
                "port " + name,
                default(answer.exit, 0),
                default(answer.stderr, ""),
            ),
            runs: state.runs + 1,
        }
    }

    /// Stop a container and start it again.
    operation restart(name: String) answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: ["docker", "restart", name],
            stdin: "",
            env: {},
        }
    {
        update {
            failures: state.failures + dk_failure(
                "restart " + name,
                default(answer.exit, 0),
                default(answer.stderr, ""),
            ),
            runs: state.runs + 1,
        }
    }

    /// The log of a container so far.
    operation logs(name: String) answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: ["docker", "logs", name],
            stdin: "",
            env: {},
        }
    {
        update {
            failures: state.failures + dk_failure(
                "logs " + name,
                default(answer.exit, 0),
                default(answer.stderr, ""),
            ),
            log: default(answer.stdout, "") + default(answer.stderr, ""),
            runs: state.runs + 1,
        }
    }

    /// Remove a container, running or not, with its anonymous volumes.
    operation remove(name: String) answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: ["docker", "rm", "--force", "--volumes", name],
            stdin: "",
            env: {},
        }
    {
        update {
            failures: state.failures + dk_failure(
                "rm " + name,
                default(answer.exit, 0),
                default(answer.stderr, ""),
            ),
            runs: state.runs + 1,
        }
    }

    /// Remove a named volume.
    operation remove-volume(name: String) answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: ["docker", "volume", "rm", name],
            stdin: "",
            env: {},
        }
    {
        update {
            failures: state.failures + dk_failure(
                "volume rm " + name,
                default(answer.exit, 0),
                default(answer.stderr, ""),
            ),
            runs: state.runs + 1,
        }
    }

    /// Follow the log of a container from an instant on (RFC 3339, or seconds since 1970) until a
    /// line holds `text`; a log that ends first, or no such line within the time, is a failure.
    operation follow(name: String, since: String, text: String, timeout_ms: Int)
        answers { process: Int, line: String, failure: String }
        via boundary::spawn {
            argv: ["docker", "logs", "--follow", "--since", since, name],
            env: {},
            ready: text,
            timeout_ms: timeout_ms,
        }
    {
        let failure = default(answer.failure, "");
        update {
            failures: state.failures
                + (if failure == "" { [] } else { ["logs of " + name + ": " + failure] }),
            follower: default(answer.process, 0),
            runs: state.runs + 1,
        }
    }

    /// Follow the log of a service of a compose project, as follow does for a container.
    operation compose-follow(project: String, files: List<String>, service: String, since: String,
        text: String, timeout_ms: Int) answers { process: Int, line: String, failure: String }
        via boundary::spawn {
            argv: dk_compose(
                project,
                files + (if state.override == "" { [] } else { [state.override] }),
                ["logs", "--follow", "--since", since, service],
            ),
            env: {},
            ready: text,
            timeout_ms: timeout_ms,
        }
    {
        let failure = default(answer.failure, "");
        update {
            failures: state.failures
                + (if failure == "" { [] } else { ["logs of " + service + ": " + failure] }),
            follower: default(answer.process, 0),
            runs: state.runs + 1,
        }
    }

    /// Stop following a log.
    operation unfollow() answers { exit: Int }
        via boundary::kill {
            process: state.follower,
        }
    {
        update {
            follower: 0,
        }
    }

    /// Write the compose file that gives each service the label, laid over the project's files by
    /// every compose command after it.
    operation label-services(path: String, services: List<String>) answers { ok: Bool }
        via boundary::fs_write {
            path: path,
            content: to_json(
                {
                    services: from_entries(
                        map(services, |s| {key: s, value: {labels: dk_labels(params.label)}}),
                    ),
                },
            )
                + "\n",
        }
    {
        update {
            failures: state.failures
                + (if default(answer.ok, true) { [] } else { ["cannot write " + path] }),
            override: path,
        }
    }

    /// A compose command over the project's files, with more environment.
    #[input({
        project: "string",
        files: "list<string>",
        args: "list<string>",
        env: "map<string>",
        exit: "int",
        stdout: "string",
        stderr: "string",
    })]
    #[answers(["exit", "stdout", "stderr"])]
    #[via({
        primitive: "boundary/exec",
        input: {
            argv: "dk_compose(input.project, input.files + if(state.override == '', [], \
                [state.override]), input.args)",
            stdin: "''",
            env: "input.env",
        },
    })]
    operation compose() {
        update {
            failures: state.failures + dk_failure(
                "compose " + join_with(input.args, " "),
                default(input.exit, 0),
                default(input.stderr, ""),
            ),
            runs: state.runs + 1,
        }
    }

    /// The address a port of a compose service is published on.
    operation compose-port(project: String, files: List<String>, service: String, port: String)
        answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: dk_compose(
                project,
                files + (if state.override == "" { [] } else { [state.override] }),
                ["port", service, port],
            ),
            stdin: "",
            env: {},
        }
    {
        update {
            address: dk_address(default(answer.stdout, "")),
            failures: state.failures + dk_failure(
                "compose port " + service,
                default(answer.exit, 0),
                default(answer.stderr, ""),
            ),
            runs: state.runs + 1,
        }
    }

    confine {
        programs: ["docker"];
        roots: ["build"];
    }

    stand_in {
        gap: "agent-cli-installed-program";
        risk: "medium";
        what: "Each command starts docker, an installed program, as a child process; what the \
            containers it starts may do is held by docker and the image, not by a confinement of \
            ours.";
        tools: ["docker"];
    }
}
