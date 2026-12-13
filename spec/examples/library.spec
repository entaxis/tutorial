// excerpt package
/// A lending library, the example the tutorial is written around: a shelf that lends copies of a
/// title, a desk that checks books out, and the library that joins them. Every `spec` block of the
/// tutorial is cut from this package, so `entaxis-systems test` checks each of them.
package library;
use economics, synthesis;

/// Lending things that come back.
domain lending within economics::exchange;

// end package
// excerpt fee
/// The fee for a loan brought back late: a rate for every day past the days allowed, never more
/// than the cap.
fn late_fee(days: Int, allowed: Int, rate: Number, cap: Number) -> Number {
    min(max(days - allowed, 0) * rate, cap)
}

examples late_fee {
    case(10, 14, 0.5, 20) => 0;
    case(20, 14, 0.5, 20) => 3;
    case(90, 14, 0.5, 20) => 20;
}

// end fee
// excerpt lending
/// What a desk can count on from a shelf it lends from: never more copies out than the shelf owns.
#[domain(lending), operations(["lend", "give-back"])]
contract lending {
    guarantee state.on_loan <= params.copies;
}

// end lending
// excerpt shelf
// excerpt shelf-head
/// One title on a shelf: the library owns some copies, and some of them are out on loan.
#[domain(lending)]
system Shelf {
    params {
        /// How many copies the library owns.
        #[source(tuned)]
        copies: Int = 3;
    }

    state {
        on_loan: Int = 0;
    }

    invariant state.on_loan >= 0 && state.on_loan <= params.copies;

    #[aggregate(last)]
    measure available = params.copies - state.on_loan;

    port loans: offers lending;

    // end shelf-head
    // excerpt shelf-ops
    // excerpt lend
    /// Lend one copy; refused when none is left.
    operation lend() {
        require state.on_loan < params.copies else none-left;
        update {
            on_loan: state.on_loan + 1,
        }
    }

    // end lend
    /// Take one copy back; refused when none is out.
    operation give-back() {
        require state.on_loan > 0 else none-out;
        update {
            on_loan: state.on_loan - 1,
        }
    }

    // end shelf-ops
    // excerpt shelf-scenarios
    /// Three copies go out; a fourth loan is refused, and nothing is left on the shelf.
    scenario lend-them-all {
        step lend() * 3;
        step lend() refused(none-left);
        expect {
            state.on_loan == 3;
            measures.available == 0;
            // end shelf-scenarios
        }
    }

    /// Two copies go out and one comes back.
    scenario a-copy-comes-back {
        step lend() * 2;
        step give-back();
        expect {
            state.on_loan == 1;
        }
    }

    /// Nothing is out, so nothing comes back.
    scenario nothing-to-give-back {
        step give-back() refused(none-out);
        expect {
            state.on_loan == 0;
        }
    }
}

// end shelf
// excerpt shelf-service
/// The shelf as a web service: the same shelf, each operation bound to an HTTP request, and a query
/// that answers what is on the shelf. It extends Shelf, so it runs the shelf's scenarios.
#[extends(Shelf), domain(lending)]
system ShelfService {
    /// Lend one copy; refused when none is left.
    #[http({method: "POST", path: "/loans", status: {ok: 201, "none-left": 409}})]
    operation lend() {
        require state.on_loan < params.copies else none-left;
        update {
            on_loan: state.on_loan + 1,
        }
    }

    /// Take one copy back; refused when none is out.
    #[http({method: "DELETE", path: "/loans", status: {ok: 200, "none-out": 409}})]
    operation give-back() {
        require state.on_loan > 0 else none-out;
        update {
            on_loan: state.on_loan - 1,
        }
    }

    /// What is on the shelf.
    #[http({method: "GET", path: "/shelf", status: {ok: 200}})]
    query shelf() -> Any {
        {copies: params.copies, on_loan: state.on_loan, available: params.copies - state.on_loan}
    }
}

// end shelf-service
// excerpt branch
/// One title on the two shelves of a branch, north with three copies and south with two. One copy
/// must stay in the building for reading: that is the invariant. `keep` is how many copies the
/// lending guards hold back; the first draft, `keep` 0, held back none.
#[domain(lending)]
system Branch {
    params {
        #[source(tuned)]
        north_copies: Int = 3;
        #[source(tuned)]
        south_copies: Int = 2;
        /// Copies the guards keep in the building.
        #[source(tuned)]
        keep: Int = 1;
    }

    state {
        north: Int = 0;
        south: Int = 0;
    }

    let room = params.north_copies + params.south_copies - params.keep;

    invariant state.north + state.south < params.north_copies + params.south_copies;

    /// Lend a copy from the north shelf.
    operation lend-north() {
        require state.north < params.north_copies else none-left;
        require state.north + state.south < let.room else keep-one;
        update {
            north: state.north + 1,
        }
    }

    /// Lend a copy from the south shelf.
    operation lend-south() {
        require state.south < params.south_copies else none-left;
        require state.north + state.south < let.room else keep-one;
        update {
            south: state.south + 1,
        }
    }

    /// Take a copy back to the north shelf.
    operation return-north() {
        require state.north > 0 else none-out;
        update {
            north: state.north - 1,
        }
    }

    /// Take a copy back to the south shelf.
    operation return-south() {
        require state.south > 0 else none-out;
        update {
            south: state.south - 1,
        }
    }

    // end branch
    // excerpt branch-scenarios
    /// Four copies go out; the fifth is held back, whichever shelf it is asked from.
    scenario one-copy-stays {
        step lend-north() * 3;
        step lend-south();
        step lend-south() refused(keep-one);
        step return-north();
        step lend-south();
        step lend-north() refused(keep-one);
        expect {
            state.north == 2 && state.south == 2;
            // end branch-scenarios
        }
    }

    /// An empty shelf lends nothing, and gives nothing back.
    scenario empty-shelves {
        step return-north() refused(none-out);
        step return-south() refused(none-out);
        step lend-south() * 2;
        step lend-south() refused(none-left);
        expect {
            state.south == 2;
        }
    }

    // excerpt branch-pins
    /// The north shelf runs out after its three copies, before the branch keeps one back.
    scenario north-runs-out {
        step lend-north() * 3;
        step lend-north() refused(none-left);
        expect {
            state.north == 3;
        }
    }

    /// A copy lent from the south shelf comes back to it.
    scenario a-copy-comes-back-south {
        step lend-south();
        step return-south();
        expect {
            state.south == 0;
        }
    }

    // end branch-pins
    // excerpt branch-properties
    /// No loan takes the last copy: one stays in the building.
    property one-copy-stays-in {
        formula: "AG invariants";
    }

    /// From every state the branch reaches, every copy can still come back.
    property all-can-come-back {
        formula: "AG EF {state.north == 0 && state.south == 0}";
    }

    /// The first draft keeps no copy back: five loans take the last one, and the invariant breaks.
    property the-first-draft-lends-the-last-copy {
        params: {keep: 0};
        formula: "AG invariants";
        expect: "violated";
        length: 5;
    }

    // end branch-properties
    // How deep explore searches: the first draft breaks at the fifth step.
    explore {
        depth: 6;
    }
}

// excerpt desk
/// The lending desk: it checks books out to members and takes them back, and tells the shelf.
#[domain(lending)]
system Desk {
    state {
        checked_out: Int = 0;
        /// Copies the shelf has left; a library carries it from its shelf.
        free: Int = 1;
    }

    event lent {}
    event returned {}

    port shelf: requires lending;

    /// Check a book out; refused without a member's card, or when no copy is free.
    operation check-out(card: String) {
        require card != "" else no-card;
        require state.free > 0 else none-free;
        emit lent;
        update {
            checked_out: state.checked_out + 1,
        }
    }

    /// Take a book back; refused without a card, or when no book is out.
    operation check-in(card: String) {
        require card != "" else no-card;
        require state.checked_out > 0 else none-out;
        emit returned;
        update {
            checked_out: state.checked_out - 1,
        }
    }

    // excerpt step-expect
    /// A check-out needs a card; it tells the shelf with the event lent.
    scenario a-card-is-needed {
        step check-out(card: "") refused(no-card);
        step check-out(card: "c-17") expect { len(events) == 1 && events[0].event == "lent"; };
        expect {
            state.checked_out == 1;
        }
    }

    // end step-expect
    // excerpt given
    /// With no copy free, the desk refuses.
    scenario nothing-free {
        given { free: 0 }
        step check-out(card: "c-17") refused(none-free);
    }

    // end given
    /// A book goes out and comes back; the second check-in finds none out.
    scenario a-book-comes-back {
        step check-out(card: "c-17");
        step check-in(card: "") refused(no-card);
        step check-in(card: "c-17") expect { len(events) == 2 && events[1].event == "returned"; };
        step check-in(card: "c-17") refused(none-out);
        expect {
            state.checked_out == 0;
        }
    }
}

// end desk
// excerpt library
/// A library of one shelf and its desk: every check-out at the desk lends a copy from the shelf,
/// every check-in gives one back.
#[domain(lending)]
system Library {
    invariant parts.desk.checked_out == parts.shelf.on_loan;

    part shelf: Shelf;

    part desk: Desk;

    #[aggregate(last)]
    measure on_loan = parts.shelf.on_loan;

    link desk.shelf -> shelf.loans {
        deliver desk.lent => shelf.lend;
        deliver desk.returned => shelf.give-back;
        carry desk.free = parts.shelf.params.copies - parts.shelf.on_loan;
    };

    scenario check-outs-lend-copies {
        step desk.check-out(card: "c-1");
        step desk.check-out(card: "c-2");
        expect {
            parts.desk.checked_out == 2;
            parts.shelf.on_loan == 2;
            measures.on_loan == 2;
        }
    }

    /// The desk sees the shelf is empty and refuses a fourth check-out.
    scenario a-fourth-check-out-is-refused {
        step desk.check-out(card: "c-1") * 3;
        step desk.check-out(card: "c-4") refused(none-free);
        expect {
            parts.desk.checked_out == 3;
            parts.shelf.on_loan == 3;
        }
    }

    /// A book that comes back can go out again.
    scenario a-returned-copy-goes-out-again {
        step desk.check-out(card: "c-1") * 3;
        step desk.check-in(card: "c-1");
        step desk.check-out(card: "c-4");
        expect {
            parts.desk.checked_out == 3;
            parts.shelf.on_loan == 3;
        }
    }
}

// end library
// excerpt placement
/// The library placed in one browser page: the shelf and the desk run there as one WebAssembly
/// program. A reader checks books out and in, and the page shows both parts after every step.
#[extends(Library), domain(lending)]
system LibraryInBrowser {
    placement {
        units: {
            page: {
                kind: "browser",
                host: "synthesis/BrowserPage",
                parts: ["shelf", "desk"],
                view: {
                    controls: [
                        {name: "check-out", do: "desk.check-out", input: {card: "c-1"}},
                        {name: "check-in", do: "desk.check-in", input: {card: "c-1"}},
                    ],
                    show: ["shelf", "desk"],
                    measures: ["on_loan"],
                },
            },
        };
    }
}
// end placement
