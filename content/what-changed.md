# What changed in each release of this tutorial

Every release of this tutorial, newest first, with the pages it added, changed and removed and what changed in the packages it is made of. Nobody wrote these lists. The language's semantic difference computed them from the tutorial's own sources, and this page sums them up.

## A release of the tutorial

A release is a tag `vX.Y.Z` of the tutorial's repository. `task release VERSION=v0.2.0 PREV=v0.1.0` compares the working tree with the release before it; the release commit and its tag come after. The command line reads the release before with its own git code (`entaxis-systems repo archive`), so no other program is needed. An existing release is recorded from its tag (`REV=v0.1.0`), and the first one is compared with nothing, so every page and every package in it is new.

Two things are compared:

- **Packages.** `entaxis-systems diff --json` runs once for every package of `spec/`, paired by package name. A package one side lacks is compared with an empty package of that name.
- **Pages.** Each file of `content/` is added, removed, changed or the same, by its text. The list names each page by its title.

The result is one record in `records/releases/`, and the outline lists the records:

```spec excerpt=tutorial-outline#releases
```

## What a difference reports

For each declaration that differs, `diff` reports three kinds of change:

| Kind | What it compares | Example |
|---|---|---|
| interface | what a user of the package can name, call, offer or require | `function added` |
| structure | how a declaration is built: its ports, parts, fields and rules | `added ports` |
| behaviour | the scenarios of both versions, run, and their verdicts and values | `scenario publish: verdict` |

Each interface change says what it means for a user: it `widens` (a user can do more, such as call a new operation) or `narrows` (a user can do less, such as pass a value that is now refused), and it names the version bump it asks for: a new declaration is `minor`, a narrowed one `major`. A renamed declaration reads as one removed, `major`, and one added. A package asks for the largest bump among its declarations, and a release of the tutorial for the largest among its packages.

The behaviour kind compares only what the scenarios run; `diff --model-check` also compares the reachable states and the properties. For a package of your own in a git repository, `entaxis-systems diff library@HEAD~1 library` compares it with itself one commit back:

```text
diff library@HEAD~1 -> library
0 declaration(s) differ, 9 the same; interface 0, structure 0, behaviour 0; bump none
```

## The rules

The production holds the list to two rules: a release follows the one before it and names it, and its differences were computed by the entaxis release the tutorial is built on, the one whose interpreter the pages run. Each is a refusal of `publish`, so a list that breaks one is not published:

```spec excerpt=tutorial#release-rules
```

## The releases

```releases
```
