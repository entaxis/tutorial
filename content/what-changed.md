# What changed in each release

Every release of entaxis, newest first, with what changed in the libraries it ships: the packages of `pillars` and `std`. Nobody wrote these lists. The language's semantic difference computed them, declaration by declaration, and this page sums them up.

## How the lists are made

`entaxis-systems diff <a> <b>` compares two versions of a package file. For each declaration that differs it reports three kinds of change:

| Kind | What it compares | Example |
|---|---|---|
| interface | what a user of the package can name, call, offer or require | `offered contract computer-science/buildable added` |
| structure | how a declaration is built: its ports, parts, fields and rules | `added ports` |
| behaviour | the scenarios of both versions, run, and their verdicts and values | `scenario constants-and-ordered-inputs: verdict` |

Each interface change says what it means for a user: it `widens` (a user can do more, such as call a new operation) or `narrows` (a user can do less, such as pass a value that is now refused), and it names the version bump it asks for: a new declaration is `minor`, a narrowed one `major`. A package asks for the largest bump among its declarations, and so does a release.

`task release` runs `diff --json` for every package of a release against the release before it, with the release's own binary; the first release is compared with nothing, so every package in it is new. It writes the results as one record into `records/releases/`, and the outline lists the records:

```spec excerpt=tutorial-outline#releases
```

The production holds the list to three rules: a release follows the one before it and names it, its differences come from its own binary, and the interpreter the pages run is of the newest release listed. Each is a refusal of `publish`, so a list that breaks one is not published:

```spec excerpt=tutorial#release-rules
```

## The releases

```releases
```
