part tutorial-outline;

/// The packages a text may cut its examples from, each with its own text as the world loaded it.
fn tutorial_specs() -> Map<String, String> {
    from_entries(
        map(
            [
                "library",
                "library-web",
                "library-search",
                "tutorial",
                "tutorial-outline",
                "tutorial-markdown",
                "tutorial-design",
                "tutorial-pages",
                "tutorial-runner",
                "tutorial-charts",
                "tutorial-releases",
            ],
            |p| {key: p, value: package_text(p)},
        ),
    )
}

/// The text of a package as the world loaded it: its root file's, then each of its parts', every
/// part on a line of its own, so an excerpt finds a region in any file of the package.
fn package_text(p: String) -> String {
    let s = spec_source(p);
    s.text + join_with(map(default(s.parts, []), |x| "\n" + x.text), "")
}

/// The state graphs the pages draw, by name: what `check-model --graph` wrote for a system of the
/// library, one graph for each set of params its properties ask for (`task graphs`).
fn tutorial_graphs() -> Map<String, tutorial-charts::GraphDoc> {
    {shelf: shelf_graph(), branch: branch_graph()}
}

/// The interpreter of the language built as WebAssembly for the browser, as base64 text: the module
/// the entaxis release ships beside its binaries (`lib/entaxis_systems.wasm`), of the commit of
/// core its `release.json` names (`task module` copies both; `task check` holds them to the
/// release). With it the browser units the runner runs (`task unit`).
fn tutorial_runtime() -> tutorial-runner::Runtime {
    {
        commit: entaxis_release().core,
        module: entaxis_systems_wasm(),
        units: {"library/LibraryInBrowser": library_in_browser_unit()},
    }
}

/// Files of the repository a page shows as they are, by path: the Dockerfiles of the shelf's image
/// and the library's, the compose file of the library's two containers, and the sessions `task
/// session` and `task library-session` recorded with them.
fn tutorial_texts() -> Map<String, String> {
    {
        "deploy/shelf/Dockerfile.txt": shelf_dockerfile(),
        "records/deploy/shelf-session.txt": shelf_session(),
        "deploy/library/Dockerfile.txt": library_dockerfile(),
        "deploy/library/compose.yaml.txt": library_compose(),
        "records/deploy/library-session.txt": library_session(),
    }
}

// excerpt releases
/// Every release of this tutorial, oldest first, each with the semantic difference of every package
/// of the tutorial from the release before it and its pages compared by their text (`task
/// release`). A new release adds its record here; the production refuses a list out of order and a
/// difference computed by another entaxis than the release the tutorial is built on.
fn tutorial_releases() -> List<tutorial-releases::ReleaseRecord> {
    [release_v0_1_0(), release_v0_2_0(), release_v0_3_0(), release_v0_4_0(), release_v0_5_0()]
}

// end releases
/// The reachable states of library/Shelf (`check-model library/Shelf --graph`).
data-input shelf_graph {
    file: "../records/graphs/shelf.json";
}

/// The reachable states of library/Branch, as it is and as its first draft was (`check-model
/// library/Branch --graph`).
data-input branch_graph {
    file: "../records/graphs/branch.json";
}

/// The browser unit of the library: the request a page sends the interpreter, with the results the
/// command line computed (`synthesize library/LibraryInBrowser --target browser`; `task unit`).
data-input library_in_browser_unit {
    file: "../runtime/library-in-browser.unit.json";
}

/// The interpreter as WebAssembly, as base64 text (tutorial_runtime): the release's module, whose
/// SHA-256 and size `release.json` names under `module`.
data-input entaxis_systems_wasm {
    file: "../runtime/entaxis_systems.wasm.b64.txt";
}

/// The `release.json` of the entaxis release the tutorial is built on (`task module`): its version,
/// its tag, the commits of core, realize and the catalog, and its interpreter module.
data-input entaxis_release {
    file: "../runtime/entaxis-release.json";
}

/// The Dockerfile of the shelf's image (`task image`).
data-input shelf_dockerfile {
    file: "../deploy/shelf/Dockerfile.txt";
}

/// A session with the shelf's container, recorded by `task session`; its first line names the
/// digest of the package it ran.
data-input shelf_session {
    file: "../records/deploy/shelf-session.txt";
}

/// The Dockerfile of the image both containers of the library run (`task library-image`).
data-input library_dockerfile {
    file: "../deploy/library/Dockerfile.txt";
}

/// The compose file of the library's two containers.
data-input library_compose {
    file: "../deploy/library/compose.yaml.txt";
}

/// A session with the library's two containers, recorded by `task library-session`; its first line
/// names the digests of the packages it ran.
data-input library_session {
    file: "../records/deploy/library-session.txt";
}

/// What changed in release v0.1.0 of the tutorial, the first: every package and every page, new.
data-input release_v0_1_0 {
    file: "../records/releases/v0.1.0.json";
}

/// What changed in release v0.2.0 of the tutorial, against v0.1.0.
data-input release_v0_2_0 {
    file: "../records/releases/v0.2.0.json";
}

/// What changed in release v0.3.0 of the tutorial, against v0.2.0.
data-input release_v0_3_0 {
    file: "../records/releases/v0.3.0.json";
}

/// What changed in release v0.4.0 of the tutorial, against v0.3.0.
data-input release_v0_4_0 {
    file: "../records/releases/v0.4.0.json";
}

/// What changed in release v0.5.0 of the tutorial, against v0.4.0.
data-input release_v0_5_0 {
    file: "../records/releases/v0.5.0.json";
}

/// Every record of a release of the tutorial under records/releases/: one the list of releases
/// leaves out is refused (rule unlisted-release, UXF-040).
data-input release_files {
    tree: {root: "../records/releases", files: ["**.json"]};
}
