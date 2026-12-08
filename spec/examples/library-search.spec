/// The library given to the searches. `explore` and `check-model` take a system's own operations,
/// and the library has none: its operations are its parts'. Listed, with the inputs they take, they
/// are searched. Beside it the first version of the library, whose flaw the search finds, and the
/// library in two processes, where the search takes the faults of the crossing too.
package library-search;
use library, library-web;

// excerpt searched
/// The library, its desk's operations and the cards they take given to the searches.
#[extends(library::Library), domain(library::lending)]
system LibrarySearched {
    explore {
        actions: ["desk.check-out", "desk.check-in"];
        inputs: {"desk.check-out": {card: ["", "c-1"]}, "desk.check-in": {card: ["c-1"]}};
    }
}

// end searched
/// The first version of the desk: it checks a book out whenever the card is there, whatever the
/// shelf has left.
#[domain(library::lending)]
system FirstDesk {
    state {
        checked_out: Int = 0;
    }

    event lent {}
    event returned {}

    port shelf: requires library::lending;

    /// Check a book out; refused without a member's card.
    operation check-out(card: String) {
        require card != "" else no-card;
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
}

/// The first version of the library: no carry, so the desk lends what the shelf no longer has.
#[domain(library::lending)]
system FirstLibrary {
    invariant parts.desk.checked_out == parts.shelf.on_loan;

    part shelf: library::Shelf;

    part desk: FirstDesk;

    link desk.shelf -> shelf.loans {
        deliver desk.lent => shelf.lend;
        deliver desk.returned => shelf.give-back;
    };

    /// The fourth check-out of three copies: the desk counts four, the shelf three.
    property the-fourth-check-out-breaks-the-count {
        formula: "AG invariants";
        expect: "violated";
        length: 4;
    }

    explore {
        actions: ["desk.check-out", "desk.check-in"];
        inputs: {"desk.check-out": {card: ["c-1"]}, "desk.check-in": {card: ["c-1"]}};
    }
}

/// The library in two processes, its desk's operations and a card given to the searches. The search
/// takes the faults of the HTTP crossing as well: a loan held on its way to the back leaves the
/// desk counting a book the shelf has not lent.
#[extends(library-web::LibraryTwoProcesses), domain(library::lending)]
system TwoProcessesSearched {
    /// A delayed crossing: the desk counts one, the shelf none.
    property a-delayed-loan-splits-the-counts {
        formula: "AG invariants";
        expect: "violated";
        length: 1;
    }

    explore {
        actions: ["desk.check-out", "desk.check-in"];
        inputs: {"desk.check-out": {card: ["c-1"]}, "desk.check-in": {card: ["c-1"]}};
    }
}
