/// The library with a page: the desk takes form posts and the page shows the desk and the shelf.
/// Then the front of a library whose shelf runs apart: the same desk and page, the shelf reached
/// over HTTP.
package library-web;
use library, synthesis, boundary-http, http, html;

// excerpt page
/// Fields sent together to the address of an operation; std html's form has no method or action.
element form {
    extends: "global";
    attributes: {method: "enum:get|post", action: "string"};
}

/// The desk's page: what is checked out, what is left, and a form per desk operation.
component DeskPage(checked_out: Int, left: Int) {
    <doctype/>
    <html lang="en">
        <head>
            <meta charset="utf-8"/>
            <title>Library desk</title>
        </head>
        <body>
            <h1>Library desk</h1>
            <p>{"Checked out: " + str(checked_out)}</p>
            <p>{"Left on the shelf: " + str(left)}</p>
            <form method="post" action="/check-out">
                <input name="card" value="c-1"/>
                <button type="submit">Check out</button>
            </form>
            <form method="post" action="/check-in">
                <input name="card" value="c-1"/>
                <button type="submit">Check in</button>
            </form>
        </body>
    </html>
}

// end page
// excerpt desk-web
/// The desk behind a page: check-out and check-in each bound to a form post.
#[extends(library::Desk), domain(library::lending)]
system DeskWeb {
    /// Check a book out; refused without a member's card, or when no copy is free.
    #[http({method: "POST", path: "/check-out", media: "application/x-www-form-urlencoded"})]
    operation check-out(card: String) {
        require card != "" else no-card;
        require state.free > 0 else none-free;
        emit lent;
        update {
            checked_out: state.checked_out + 1,
        }
    }

    /// Take a book back; refused without a card, or when no book is out.
    #[http({method: "POST", path: "/check-in", media: "application/x-www-form-urlencoded"})]
    operation check-in(card: String) {
        require card != "" else no-card;
        require state.checked_out > 0 else none-out;
        emit returned;
        update {
            checked_out: state.checked_out - 1,
        }
    }
}

// end desk-web
// excerpt library-web
/// The library with a page: its desk takes form posts, and `serve --page page` answers every
/// browser request with the page as the request left the library.
#[extends(library::Library), domain(library::lending)]
system LibraryWeb {
    part desk: DeskWeb;

    /// The page: the desk and the shelf as they are now.
    query page() -> html {
        DeskPage(parts.desk.checked_out, parts.shelf.params.copies - parts.shelf.on_loan)
    }
}

// end library-web
// excerpt shelf-over-http
/// The shelf at the back as the front reaches it: each operation one HTTP request to the shelf
/// service, refused as the shelf there refused it. It counts what it lent; the shelf at the back
/// holds the truth.
#[domain(library::lending)]
system ShelfOverHttp {
    effects network;

    params {
        /// Where the shelf service answers.
        url: String = "http://back:8080";
        /// The copies of the shelf at the back.
        copies: Int = 3;
    }

    state {
        on_loan: Int = 0;
    }

    port loans: offers library::lending;

    /// Lend one copy at the back; refused when the shelf there has none left.
    operation lend() answers { response: http::Response, failure: String }
        via boundary-http::http {
            request: {method: "POST", target: params.url + "/loans", headers: {}, content: ""},
        }
    {
        require answer.failure == "" else unreachable;
        require answer.response.status == 201 else none-left;
        update {
            on_loan: state.on_loan + 1,
        }
    }

    /// Give one copy back at the back; refused when none is out there.
    operation give-back() answers { response: http::Response, failure: String }
        via boundary-http::http {
            request: {method: "DELETE", target: params.url + "/loans", headers: {}, content: ""},
        }
    {
        require answer.failure == "" else unreachable;
        require answer.response.status == 200 else none-out;
        update {
            on_loan: state.on_loan - 1,
        }
    }
}

// end shelf-over-http
// excerpt library-front
/// The front: the desk and its page here, the shelf at the back. Nothing is carried: the front
/// learns from the shelf's answer, and the link is atomic, so a loan the back refuses is refused at
/// the desk.
#[domain(library::lending)]
system LibraryFront {
    part shelf: ShelfOverHttp;

    part desk: DeskWeb;

    #[atomic(true)]
    link desk.shelf -> shelf.loans {
        deliver desk.lent => shelf.lend;
        deliver desk.returned => shelf.give-back;
    };

    /// The page: the desk, and the shelf as the front counts it.
    query page() -> html {
        DeskPage(parts.desk.checked_out, parts.shelf.params.copies - parts.shelf.on_loan)
    }

    /// The back lends three copies and refuses the fourth, so the desk refuses it too.
    #[host({
        "shelf.lend": [
            {response: {status: 201, headers: {}, content: "null"}, failure: ""},
            {response: {status: 201, headers: {}, content: "null"}, failure: ""},
            {response: {status: 201, headers: {}, content: "null"}, failure: ""},
            {response: {status: 409, headers: {}, content: "{\"reason\":\"none-left\"}"}, failure: ""},
        ],
    })]
    scenario the-back-refuses-the-fourth {
        step desk.check-out(card: "c-1") * 3;
        step desk.check-out(card: "c-4") refused(none-left);
        expect {
            parts.desk.checked_out == 3;
            parts.shelf.on_loan == 3;
        }
    }

    /// The back does not answer: the check-out is refused and nothing is counted.
    #[host({
        "shelf.lend": [{response: {status: 0, headers: {}, content: ""}, failure: "connection refused"}],
    })]
    scenario the-back-is-down {
        step desk.check-out(card: "c-1") refused(unreachable);
        expect {
            parts.desk.checked_out == 0;
        }
    }
}
// end library-front
// excerpt apart
/// The desk with the operation a broken crossing is heard by.
#[extends(library::Desk), domain(library::lending)]
system DeskApart {
    state {
        /// Why the shelf last failed to answer.
        unheard: String = "";
    }

    /// The shelf did not answer: the link was broken.
    operation unheard(reason: String) {
        update {
            unheard: reason,
        }
    }
}

/// A library whose desk and shelf may stand apart: nothing is carried; the link is atomic, so a
/// check-out the shelf refuses is refused at the desk.
#[domain(library::lending)]
system LibraryApart {
    invariant parts.desk.checked_out == parts.shelf.on_loan;

    part shelf: library::Shelf;

    part desk: DeskApart;

    #[atomic(true), failure({"desk.lent": "desk.unheard", "desk.returned": "desk.unheard"})]
    link desk.shelf -> shelf.loans {
        deliver desk.lent => shelf.lend;
        deliver desk.returned => shelf.give-back;
    };

    /// The shelf refuses the fourth check-out, so the desk does too.
    scenario a-fourth-check-out-is-refused {
        step desk.check-out(card: "c-1") * 3;
        step desk.check-out(card: "c-4") refused(none-left);
        expect {
            parts.desk.checked_out == 3;
            parts.shelf.on_loan == 3;
        }
    }
}

/// The library apart in two processes: the desk at the front, the shelf at the back.
#[extends(LibraryApart), domain(library::lending)]
system LibraryTwoProcesses {
    placement {
        binding: "synthesis/NotifyOverHttp";
        units: {
            front: {
                kind: "process",
                host: "synthesis/ProcessHost",
                parts: ["desk"],
                endpoints: [{name: "web", protocol: "http", port: 8080}],
            },
            back: {kind: "process", host: "synthesis/ProcessHost", parts: ["shelf"]},
        };
    }
}

// end apart
