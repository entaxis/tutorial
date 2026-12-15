# A page, and the library in two containers

A placement says where the parts of a system run. This chapter gives the library a page in the browser, then splits it in two: a front end that serves the page and runs the desk, and a back end that runs the shelf, each in its own container, talking over HTTP. In release 0.7.4 these are two pieces of work. The placement is what the checks and searches read; the two containers are wired by hand, from the same packages.

## Placements

[Run it in your browser](run-it-in-your-browser.html) placed the whole library in one unit, a browser page. A placement can also name several units. Each unit has a kind (`browser`, `process`, `deployment`), a host that runs it (`synthesis/ProcessHost` runs a process), the parts it holds, and the endpoints it listens on. A link between parts of two units crosses between them over the placement's `binding`: the way a crossing travels, here HTTP (`synthesis/NotifyOverHttp`):

```spec excerpt=library-web#apart
```

The library of the earlier chapters cannot be placed like this as it is, and the language says why:

- **A carry does not cross units.** `carry desk.free = ...` reads the shelf in the same instant. Across two processes that is refused: `ES414 … carry desk.free reads part shelf of unit back: a continuous coupling across units is not placed`. `LibraryApart` drops the carry. The desk learns from the shelf's answer instead.
- **A link that can break needs an answer for the break.** The link is marked `#[atomic(true)]`: a loan the shelf refuses refuses the desk's check-out too, where the plain link of [Contracts, ports and parts](contracts-and-parts.html) left it done. HTTP can break, so the link names the operation that hears a broken crossing: `failure({"desk.lent": "desk.unheard", ...})`.

`entaxis-systems synthesize library-web/LibraryTwoProcesses --target model` writes the placement model: the units, the front's peer (`back`), and each crossing with its event, its request and the faults the binding has. For HTTP these are `reorder`, `delay` and `break`. `entaxis-systems service library-web/LibraryTwoProcesses --unit front` runs one unit as a long-running process, which sends each delivery to the other unit with an id until it is answered.

`explore` and `check-model` search those faults too, at each crossing. Give them the desk's operations and a card, with the `explore` block of [Contracts, ports and parts](contracts-and-parts.html). On `LibraryTwoProcesses`, `check-model` then finds a path of one step: a check-out whose `lent` is held on its way to the back. The desk has counted the book and the shelf has not, so the invariant that they agree breaks. The same search on `LibraryApart`, the library without its placement, answers `holds`: the faults come from the binding. The package `library-search` keeps that search as `TwoProcessesSearched`, with a property that expects the break. `entaxis-systems check-model library-search/TwoProcessesSearched` prints it: `"verdict": "violated"`, and a counterexample of one step whose `fault` is `delay` at `desk.lent`.

> [!NOTE]
> In release 0.7.4 a service unit answers JSON only, and a browser page whose link crosses to another unit is not built yet. So the page below is served by `entaxis-realize serve --page`, and the two containers run two served systems that call each other over HTTP, started by a compose file written by hand. The placement above is what `check`, `synthesize`, `service` and the searches read: `check` refuses the carry across units, the searches take its faults. The containers do not use it.

## A page

`entaxis-realize serve --page <query>` answers `GET /`, and every request a browser sends (its `Accept` takes `text/html`), with the answer of that query: HTML, drawn from the state the request left. A form posts to an operation's HTTP binding, and the form's fields become the operation's input. The page is a component:

```spec excerpt=library-web#page
```

- A `component` is a function that returns HTML, written in JSX: tags, with `{...}` around every value it inserts. The renderer escapes each value.
- An `element` declares an HTML element a component may write, with the attributes it takes. The standard library's `html` package declares the usual ones; its `form` has no `method` or `action`, so this package declares a `form` that has them.

The desk binds its operations to form posts, and the library gets a query that draws the page:

```spec excerpt=library-web#desk-web
```

```spec excerpt=library-web#library-web
```

```sh
entaxis-realize <world> serve --system library-web/LibraryWeb --page page --port 8080
```

Open `http://localhost:8080`. Each button posts its form. Try checking out a book without a card. The browser receives the page again with HTTP status 409 and the counts unchanged. A JSON client receives the same status with `{"reason":"no-card"}`. Add the card and try again to see the counts change.

## Front end and back end

The back end is the shelf service of [Deploy the shelf as a web service](deploy-a-web-service.html), unchanged. The front end holds the desk and the page, and a part that stands for the shelf. Its operations call the back over HTTP with the primitive `boundary-http::http`. They take the back's refusal as their own, and a back that does not answer as `unreachable`:

```spec excerpt=library-web#shelf-over-http
```

- `effects network` declares that the system talks over the network. `check` refuses a call of a network primitive in a system that does not declare it (ES410).
- `operation lend() answers {...} via boundary-http::http {...}` makes the operation one call of the primitive `boundary-http::http`, with the request written after `via`. `answers` lists the fields of the call's answer. In the operation's body, `answer` is that answer: `answer.response.status` and `answer.failure`.
- A refusal of the back, status 409, becomes `none-left` here. No answer at all, a failure, becomes `unreachable`.

The front joins the desk to it with an `atomic` link: the desk's check-out and the shelf's lend happen together or not at all, so a loan the back refuses is refused at the desk too and the desk's count does not move. Its scenarios give the answers of the back in the scenario (`#[host({...})]` on a scenario lists, for each operation that calls the network, the answers the network gives, one per call), so `test` runs them without a network:

```spec excerpt=library-web#library-front
```

Both containers run one image: the release's `entaxis-realize`, the packages `library` and `library-web`, `pillars`, `std`, and the files of the release's `domains` that `boundary-http` needs. `task library-image` builds it.

```dockerfile file=deploy/library/Dockerfile.txt
```

The compose file starts the back with the shelf service and the front with the page. The front reaches the back by its service name, `http://back:8080`, the default of `ShelfOverHttp`'s `url`. A server answers a request that changes state only for its own addresses or a host `--allow-host` names, so the back admits `back`, the name the front calls it by, and the front `127.0.0.1`, where the published port is reached. Each container keeps its commands in its own volume:

```yaml file=deploy/library/compose.yaml.txt
```

## A session with both

`task library-session` starts both containers, uses the page the way a browser does, restarts them, stops the back for one check-out, and removes them. For each page answer it shows the two lines the page draws, and an answer that is no page as it came. `$FRONT` and `$BACK` are the two published ports.

```text file=records/deploy/library-session.txt
```

- The fourth check-out is refused at the front because the back refused it: 409 and `{"reason":"none-left"}`, for a browser as for a client that asks for JSON.
- The back holds the truth: its own answer, 2 copies on loan after the check-in, matches the page.
- After `docker compose restart` both replay their commands from their volumes, and the counts are the same.
- With the back stopped, a check-out is refused `unreachable` and nothing is counted. Once the back is up again, the same check-out goes through.

The page shows the shelf as the front counts it. A back that other clients also use can lend copies the front does not see, and then the page shows more than is left. The back still refuses the loan, so the desk still refuses it.

An answer lost on its way back has the same effect. The back has lent, but the front sees a failure, refuses `unreachable` and counts nothing. In the model the link is atomic; over HTTP that holds only while every answer arrives.
