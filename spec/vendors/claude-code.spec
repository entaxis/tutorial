/// Claude Code's command line, `claude`, as a vendor's tool: one headless turn of a session
/// (`claude -p`), with no tools and none of the machine's settings or instructions, its answer held
/// to a JSON schema. The first turn starts a session; every later turn resumes it, so the model
/// reads each turn after the ones before.
package claude-code;
use computer-science, boundary;

/// Programs that answer in natural language, driven from the command line.
domain language-model-cli within computer-science::program;

/// What one turn answered (cc_reply): the answer, of the shape the schema the caller gives asks for
/// (so any; null when there is none), the session, the cost in US dollars of the session so far,
/// and the failure, empty when there is none.
struct Reply {
    answer: Any,
    session: String,
    cost: Number,
    failure: String,
}

/// The arguments of one headless turn: print mode, JSON out, no tools, no setting sources (so no
/// instructions and no hooks of the machine), the system prompt, the schema the answer must fit,
/// the session to resume (none on the first turn), and the model when one is named. A JSON schema
/// is a document of the JSON Schema standard, its members by keyword, each of the type its keyword
/// gives it, so any.
fn cc_argv(system: String, schema: Any, session: String, model: String) -> List<String> {
    [
        "claude",
        "-p",
        "--output-format",
        "json",
        "--tools",
        "",
        "--setting-sources",
        "",
        "--system-prompt",
        system,
        "--json-schema",
        to_json(schema),
    ]
        + (if session == "" { [] } else { ["--resume", session] })
        + (if model == "" { [] } else { ["--model", model] })
}

examples cc_argv {
    case(
        "Read.",
        {type: "object"},
        "",
        "",
    ) => [
             "claude",
             "-p",
             "--output-format",
             "json",
             "--tools",
             "",
             "--setting-sources",
             "",
             "--system-prompt",
             "Read.",
             "--json-schema",
             "{\"type\":\"object\"}",
         ];
    case(
        "Read.",
        {type: "object"},
        "s-1",
        "opus",
    ) => [
             "claude",
             "-p",
             "--output-format",
             "json",
             "--tools",
             "",
             "--setting-sources",
             "",
             "--system-prompt",
             "Read.",
             "--json-schema",
             "{\"type\":\"object\"}",
             "--resume",
             "s-1",
             "--model",
             "opus",
         ];
}

/// What one turn answered, read from what `claude -p --output-format json` printed: the answer that
/// fits the schema, the session, the cost in US dollars of the session so far (a resumed session
/// reports its running total, not the cost of the turn), and the failure, empty when there is none.
fn cc_reply(stdout: String) -> Reply {
    let d = if trim(stdout) == "" { {} } else { parse_document(stdout) };
    let answer = if type_of(d) == "map" && has(d, "structured_output") {
        d.structured_output
    } else {
        null
    };
    {
        answer: answer,
        session: if type_of(d) == "map" && has(d, "session_id") { d.session_id } else { "" },
        cost: if type_of(d) == "map" && has(d, "total_cost_usd") { d.total_cost_usd } else { 0 },
        failure: if answer != null && !(has(d, "is_error") && d.is_error) {
            ""
        } else if trim(stdout) == "" {
            "no answer"
        } else {
            "no answer that fits the schema"
        },
    }
}

examples cc_reply {
    case(
        "{\"structured_output\": {\"a\": 1}, \"session_id\": \"s-1\", \"total_cost_usd\": 0.5, \
            \"is_error\": false}",
    ) => {answer: {a: 1}, session: "s-1", cost: 0.5, failure: ""};
    case("") => {answer: null, session: "", cost: 0, failure: "no answer"};
}

/// The turns a session offers: ask with a prompt, the answer comes back as the event answered.
#[domain(language-model-cli), operations(["ask"])]
contract headless-turns {
    guarantee state.turns >= 0;
}

/// One Claude Code session. Each ask sends a prompt with the schema its answer must fit and emits
/// the answer. A turn that gets no answer is kept as the session's failure, and every later ask is
/// refused: a reader of a session does not go on without it.
#[domain(language-model-cli)]
system ClaudeCode {
    effects exec;

    params {
        /// The system prompt of every turn.
        #[source(tuned)]
        system: String = "";
        /// The JSON schema every answer must fit: a document of the JSON Schema standard, its
        /// members by keyword, each of the type its keyword gives it, so any.
        #[source(tuned)]
        schema: Any = {type: "object"};
        /// The model; empty: the command's default.
        #[source(tuned)]
        model: String = "";
    }

    state {
        session: String = "";
        turns: Int = 0;
        /// What the session has cost so far, in US dollars.
        cost: Number = 0;
        failure: String = "";
    }

    /// The answer of a turn, of the shape the schema asks for (so any), and the cost of the session
    /// so far.
    event answered { answer: Any, cost: Number }

    port turns: offers headless-turns;

    /// One turn: the prompt on standard input, the answer read from standard output.
    operation ask(prompt: String) answers { exit: Int, stdout: String, stderr: String }
        via boundary::exec {
            argv: cc_argv(params.system, params.schema, state.session, params.model),
            stdin: prompt,
            env: {},
        }
    {
        let exit = default(answer.exit, -1);
        let reply = cc_reply(default(answer.stdout, ""));
        let failure = if exit != 0 {
            "exit " + str(exit) + ": " + slice(default(answer.stderr, "no call made"), 0, 200)
        } else {
            reply.failure
        };
        let session = if reply.session == "" { state.session } else { reply.session };
        let cost = if reply.cost > state.cost { reply.cost } else { state.cost };
        require state.failure == "" else failed-before;
        if failure == "" {
            emit answered {answer: reply.answer, cost: cost};
            update {
                cost: cost,
                failure: if failure == "" { state.failure } else { failure },
                session: session,
                turns: state.turns + 1,
            }
        }
        update {
            cost: cost,
            failure: if failure == "" { state.failure } else { failure },
            session: session,
            turns: state.turns + 1,
        }
    }

    confine {
        programs: ["claude"];
    }

    stand_in {
        gap: "agent-cli-installed-program";
        risk: "medium";
        what: "Each turn starts claude, an installed program, as a child process; what it does \
            is held by its own flags (no tools, no setting sources), not by a confinement of \
            ours.";
        tools: ["claude"];
    }
}
