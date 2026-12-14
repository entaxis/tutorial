/// The structure of the tutorial: which pages there are, in which order, in which parts, and which
/// markdown file of content/ holds the text of each. It holds no prose: a page's title, lead and
/// text are read from its file. Beside it, in tutorial-outline/: the words the pages put around the
/// text (labels.spec), and the files the pages show besides the text (sources.spec): the packages
/// examples are cut from, the state graphs, the runner's runtime, the recorded sessions and the
/// releases.
package tutorial-outline;
use tutorial-design, tutorial-runner, tutorial-charts, tutorial-releases;

/// What the site is called (its name, the word of its mark and the label beside it), its language,
/// the system that produces it, the page of the chapter that explains how it is made, and the words
/// its pages put around the text.
struct Site {
    name: String,
    wordmark: String,
    label: String,
    lang: String,
    producer: String,
    making: String,
    labels: Labels,
}

/// A text of the book: its markdown file and the file's text (null when the file is not there).
struct Source {
    file: String,
    text: String?,
}

/// A part of the book: its title and its chapters in reading order.
struct BookPart {
    title: String,
    chapters: List<Source>,
}

/// The tutorial as a book (tutorial_book): the site, the start page, the parts, every markdown file
/// there is, the look, the text of each package examples are cut from, the runtime of the runner,
/// the state graphs by name, the releases oldest first, the record of every release there is, and
/// the shown files by path.
struct Book {
    site: Site,
    home: Source,
    parts: List<BookPart>,
    files: List<String>,
    theme: tutorial-design::Theme,
    specs: Map<String, String>,
    runtime: tutorial-runner::Runtime,
    graphs: Map<String, tutorial-charts::GraphDoc>,
    releases: List<tutorial-releases::ReleaseRecord>,
    release_files: List<String>?,
    texts: Map<String, String>,
}

/// What the site is called, the chapter that explains how it is made, and the words its pages put
/// around the text (tutorial_labels).
fn tutorial_site() -> Site {
    {
        name: "Entaxis tutorial",
        wordmark: "entaxis",
        label: "tutorial",
        lang: "en",
        producer: "tutorial/Production",
        making: "how-this-site-is-made",
        labels: tutorial_labels(),
    }
}

// excerpt book
/// The tutorial as a book: the site, the start page, the parts in reading order with the file of
/// each chapter and its text, every markdown file there is, the look, the packages its examples are
/// cut from, the runtime of its runner, its state graphs and its releases. A chapter's page is
/// named after its file.
fn tutorial_book() -> Book {
    {
        site: tutorial_site(),
        home: {file: "index.md", text: index_md()},
        parts: [
            // excerpt first-part
            {
                title: "Understand",
                chapters: [
                    {file: "what-is-entaxis.md", text: what_is_entaxis_md()},
                    {file: "entaxis-and-lean.md", text: entaxis_and_lean_md()},
                ],
            },
            // end first-part
            {
                title: "Write",
                chapters: [
                    {file: "a-first-system.md", text: a_first_system_md()},
                    {file: "contracts-and-parts.md", text: contracts_and_parts_md()},
                    {file: "functions-and-unknowns.md", text: functions_and_unknowns_md()},
                ],
            },
            {
                title: "Check",
                chapters: [
                    {file: "scenarios-and-tests.md", text: scenarios_and_tests_md()},
                    {file: "the-state-space.md", text: the_state_space_md()},
                ],
            },
            {
                title: "Use",
                chapters: [
                    {file: "what-you-can-do.md", text: what_you_can_do_md()},
                    {file: "developer-tools.md", text: developer_tools_md()},
                    {file: "run-it-in-your-browser.md", text: run_it_in_your_browser_md()},
                    {file: "deploy-a-web-service.md", text: deploy_a_web_service_md()},
                    {file: "a-page-and-two-containers.md", text: a_page_and_two_containers_md()},
                    {file: "how-this-site-is-made.md", text: how_this_site_is_made_md()},
                    {file: "what-changed.md", text: what_changed_md()},
                ],
            },
        ],
        files: map(content_files(), |r| r.path),
        theme: theme(),
        specs: tutorial_specs(),
        runtime: tutorial_runtime(),
        graphs: tutorial_graphs(),
        releases: tutorial_releases(),
        release_files: map(release_files(), |r| r.path),
        texts: tutorial_texts(),
    }
}

// end book
// excerpt input
/// The start page.
data-input index_md {
    file: "../content/index.md";
}

// end input
/// Chapter: what entaxis is.
data-input what_is_entaxis_md {
    file: "../content/what-is-entaxis.md";
}

/// Chapter: entaxis next to a proof assistant.
data-input entaxis_and_lean_md {
    file: "../content/entaxis-and-lean.md";
}

/// Chapter: a first system.
data-input a_first_system_md {
    file: "../content/a-first-system.md";
}

/// Chapter: contracts, ports and parts.
data-input contracts_and_parts_md {
    file: "../content/contracts-and-parts.md";
}

/// Chapter: functions and unknown values.
data-input functions_and_unknowns_md {
    file: "../content/functions-and-unknowns.md";
}

/// Chapter: scenarios, tests and the audits past them.
data-input scenarios_and_tests_md {
    file: "../content/scenarios-and-tests.md";
}

/// Chapter: the state space of a system and the model checker.
data-input the_state_space_md {
    file: "../content/the-state-space.md";
}

/// Chapter: what the commands do with a world.
data-input what_you_can_do_md {
    file: "../content/what-you-can-do.md";
}

/// Chapter: the command line, the language server, the editors and MCP.
data-input developer_tools_md {
    file: "../content/developer-tools.md";
}

/// Chapter: the library run in the reader's browser.
data-input run_it_in_your_browser_md {
    file: "../content/run-it-in-your-browser.md";
}

/// Chapter: the shelf deployed as a web service in a container.
data-input deploy_a_web_service_md {
    file: "../content/deploy-a-web-service.md";
}

/// Chapter: placements, a page, and the library in two containers.
data-input a_page_and_two_containers_md {
    file: "../content/a-page-and-two-containers.md";
}

/// Chapter: how this tutorial is produced.
data-input how_this_site_is_made_md {
    file: "../content/how-this-site-is-made.md";
}

/// Chapter: what changed in each release of this tutorial.
data-input what_changed_md {
    file: "../content/what-changed.md";
}

/// Every markdown file under content/: a file that no page reads is an orphan.
data-input content_files {
    tree: {root: "../content", files: ["**.md"]};
}
