# Deploy the shelf as a web service

The shelf from [A first system](a-first-system.html) can answer HTTP requests. Bind each operation to a request, serve the system with `entaxis-realize serve`, and pack it into a container image with Docker. The service keeps the shelf's rules, refusals and scenarios, and its state survives a restart.

## Bind the operations to HTTP

`ShelfService` extends `Shelf` and binds each operation to a request. It adds one query that reads the shelf:

```spec excerpt=library#shelf-service
```

- `#[http({...})]` gives the method, the path and a status for each outcome: `ok`, and each refusal by its reason. A reason with no status answers 409.
- A `query` reads the state and changes nothing. Here it answers `GET /shelf`; `-> Any` says its answer may be any value. A query can name a type there, such as a struct with the three fields; `check` warns that `Any` is to be refused. The example keeps `Any` from release 0.3.0, whose `fmt` printed every query's result type that way.
- `#[extends(Shelf)]` takes the shelf's params, state and invariant, and its scenarios. `ShelfService` declares `lend` and `give-back` again, with the same guards and updates, to bind them. In release 0.7.2 an operation is bound where it is declared, and a declaration without its body does not load. `test` runs the shelf's three scenarios on the service too, so a redeclared operation that behaves otherwise fails there: `ok library/ShelfService / lend-them-all`. To write each rule once, put the `#[http]` lines on `Shelf` itself and serve it; this chapter keeps the shelf of the earlier chapters free of HTTP.

## Serve it on your machine

In the directory of [A first system](a-first-system.html):

```sh
entaxis-realize -w library.spec -w <release>/systems/specs/pillars -w <release>/systems/specs/std \
  serve --system library/ShelfService --port 8080
```

It prints `serving library/ShelfService on http://127.0.0.1:8080` and runs one instance of the system until stopped. A request goes to the operation whose method and path it fits. An accepted operation answers its `ok` status, with the body `null`: `lend` returns no value. A refused one answers the status of its reason with a body such as `{"reason":"none-left"}`. A path no operation binds answers 404 `{"reason":"no-route"}`; there is no health route of its own, so a probe can ask `GET /shelf`.

An operation that takes an input reads it from the request by name: the fields of a JSON body, or of a form post. A request without the field leaves it unknown, and a guard that reads it refuses.

`serve` reads up to 8 connections at once (`--workers`), and its one instance takes their commands one at a time. 20 loans sent at once give three 201s and seventeen 409s.

With `--store dir:<directory>` the service writes every command it takes to that directory and replays them when it starts again. Every 100 commands it also writes a snapshot of the state (`--snapshot-every`). The params always come from the specification, never from the store, so a changed `copies` holds after a restart. Without `--store`, the state lives in memory and is gone when the service stops.

## Into a container

The binaries of release 0.7.2 are static: they need no C library. The image starts from a small base all the same, `distroless/cc` of Debian 12, which runs as the user 65532 and holds no shell. On top of that the image holds `entaxis-realize`, the package `library`, the release's `pillars` and `std`, and a volume `/data` for the store:

```dockerfile file=deploy/shelf/Dockerfile.txt
```

The entry point loads the world from `/world` with `-w` paths, as the command line does. `--closure library` keeps only the package `library` and the packages it uses, so the pillars and std that nothing uses are not read at start. `serve` answers a request that changes state only when its `Host` is one of its own addresses at the port it bound, or a host `--allow-host` names: behind Docker's port mapping a client reaches it at `127.0.0.1` on another port, so `--allow-host 127.0.0.1` admits that host at any port.

The build directory holds the binary, the world and an empty `data/`. With the Dockerfile saved as `Dockerfile` beside `library.spec`:

```sh
mkdir -p image/world image/data
cp <release>/bin/entaxis-realize image/
cp -r library.spec <release>/systems/specs/pillars <release>/systems/specs/std image/world/
docker build --tag entaxis-tutorial/shelf:0.7.2 --file Dockerfile image
docker run -d --name shelf -p 8080:8080 -v shelf-data:/data entaxis-tutorial/shelf:0.7.2
curl -s -X POST http://localhost:8080/loans
```

This site does the same with `task image`, a recipe of its `Taskfile.yml` (`task` is the runner that reads it). The image is 52.7 MB.

## A session with the container

`task session` runs the image, calls the service, restarts the container and calls it again. This is its record. `$URL` is the container's address: `http://localhost:8080` with the `docker run` above.

```text file=records/deploy/shelf-session.txt
```

The fourth loan is refused with the shelf's own reason, `none-left`, and status 409. After the restart the shelf still has two copies out: the service read the 5 commands kept in `/data`, the refused one included, and ran them again.

The record's first line names the digest of `library.spec` it ran with. When the package changes, this site's production refuses to publish until `task session` records a new session, so the page never shows a session of another shelf.

## Next steps

Generate a client in the directory that holds `library.spec`. Use the unpacked release so the command can find the standard library.

```sh
entaxis-realize -w library.spec --closure library client \
  --system library/ShelfService --lang ts --out shelf-client
```

The TypeScript package includes the HTTP client, types, decoders and scenario tests. The client runs in a browser or Node.js 22.18 or later. If you start with three copies and lend all three, the fourth loan raises a `Refusal` with status 409 and reason `none-left`. Use `--lang go` to generate a Go client.

The shelf joined to a desk is [Contracts, ports and parts](contracts-and-parts.html). The library on a page and in two containers is [A page, and the library in two containers](a-page-and-two-containers.html). This tutorial runs containers with Docker and Docker Compose and goes no further; [What you can do with it](what-you-can-do.html) maps the commands that take a system to a Kubernetes cluster.
