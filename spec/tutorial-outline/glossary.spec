part tutorial-outline;

/// A word the tutorial explains, and the file of the page that explains it.
struct Term {
    term: String,
    at: String,
}

/// Words a reader searches a section by that its text does not hold: the section by the file of its
/// page and the anchor of its heading, and the words as one text.
struct SearchWords {
    file: String,
    anchor: String,
    words: String,
}

/// The words the tutorial explains, each with the file of the page that explains it. The
/// walkthrough counts a page before that one that uses the word (it uses it before the reader could
/// know it); the search puts the section of that page that uses the word first for it, but for the
/// start page, which names its words in one line.
fn tutorial_glossary() -> List<Term> {
    [
        {term: "param", at: "index.md"},
        {term: "invariant", at: "what-is-entaxis.md"},
        {term: "measure", at: "what-is-entaxis.md"},
        {term: "contract", at: "index.md"},
        {term: "scenario", at: "index.md"},
        {term: "pillar", at: "what-is-entaxis.md"},
        {term: "metaspec", at: "what-is-entaxis.md"},
        {term: "world", at: "index.md"},
        {term: "domain", at: "what-is-entaxis.md"},
        {term: "refusal", at: "index.md"},
        {term: "carry", at: "contracts-and-parts.md"},
        {term: "link", at: "what-is-entaxis.md"},
        {term: "unknown", at: "functions-and-unknowns.md"},
        {term: "provenance", at: "functions-and-unknowns.md"},
        {term: "extends", at: "scenarios-and-tests.md"},
        {term: "mutant", at: "scenarios-and-tests.md"},
        {term: "state space", at: "the-state-space.md"},
        {term: "model checker", at: "entaxis-and-lean.md"},
        {term: "CTL", at: "the-state-space.md"},
        {term: "LTL", at: "the-state-space.md"},
        {term: "fairness", at: "the-state-space.md"},
        {term: "adapter", at: "what-you-can-do.md"},
        {term: "placement", at: "what-you-can-do.md"},
        {term: "code IR", at: "what-you-can-do.md"},
        {term: "Helm chart", at: "entaxis-and-lean.md"},
        {term: "LSP", at: "developer-tools.md"},
        {term: "MCP", at: "developer-tools.md"},
        {term: "unit", at: "what-you-can-do.md"},
        {term: "binding", at: "a-page-and-two-containers.md"},
        {term: "atomic", at: "a-page-and-two-containers.md"},
        {term: "port", at: "what-is-entaxis.md"},
        {term: "drift", at: "what-is-entaxis.md"},
        {term: "realize", at: "what-is-entaxis.md"},
        {term: "deadlock", at: "the-state-space.md"},
        {term: "host", at: "run-it-in-your-browser.md"},
    ]
}

/// The words a reader searches a section by that its text does not hold, each section by the file
/// of its page and the anchor of its heading ("" for the top of the page). The search ranks them as
/// it ranks the words of the section's heading.
fn tutorial_search_words() -> List<SearchWords> {
    [
        {
            file: "index.md",
            anchor: "before-you-start",
            words: "install installing installation download release setup getting started binary",
        },
    ]
}
