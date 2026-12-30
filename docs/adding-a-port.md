# Adding a port

A port is the library in another language: the same questions, answered in that language's idiom.

A new port is written from this repository: the contract,
[`conformance/cases/README.md`](../conformance/cases/README.md), the cases beside it,
[`surface.md`](surface.md) and [`differences.md`](differences.md). No port is the reference, and no
answer is taken from another port's code. A question that these do not answer is an issue here, and
is answered here for every port.

## Before any code

1. **An issue here, labelled `new port`.**
2. **What does the platform give?** List what the language's standard library already does with
   these text forms. Where it has a type that holds a value exactly, that type is the port's value,
   and the port adds what it lacks as functions over it; an immutable type is preferred. Where it
   has none, the port defines its own. List also where the platform's own parsers read text that the
   RFCs refuse, or read another grammar, as `java.net.URI` reads RFC 2396: the port answers those
   questions itself. [`surface.md`](surface.md) gives the types of the Python, the Go and the Rust.
   What it says of each was run, and is to be run again at the versions the port admits. It is the
   port's first design decision and goes in its `CLAUDE.md`.
3. **What judges a host name.** The port takes the properties of Unicode from its language's
   standard library and from ltr8-unicode-identifier, and has no table of its own.
   [`surface.md`](surface.md) lists what is asked and who answers it. The port is
   written after that library's in its language, and what that one does not answer is an issue at
   its hub.
4. **How it refuses.** A read refuses with a typed error that carries a stable reason and, but where
   the contract gives none, an index, or the option broken. A language that raises has a typed
   exception, and one that does not returns the error: a `Result` in Rust, an `error` in Go. The
   reason, the index and the option are the contract between ports; the message is the port's own.
   Beside that read a port may have one that answers nothing where it refuses, and one that answers
   a boolean.
5. **What a text is**, and what an index counts: characters, code units or octets. Characters beyond
   ASCII may stand before a refusal in a host name, a reference, a template and a mailbox, so the
   units part, and the port's reader converts its own to the cases'. An option's length is code
   points in every port, each maximal subpart of ill-formed UTF-8 one, whatever an index counts.
6. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice. A port
   need not have an entry point for every row, and an empty cell says that it has none. A column
   marked as a proposal is a start and not a ruling: the port changes it here where the language
   asks for another name.
7. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

## The repository

`ltr8-io/ltr8-internet-<language>`, its directory beside the others, with:

- a `CLAUDE.md` of its own: its build, the checks before a pull request, its conventions, its
  invariants each with the test that holds it, and its release steps. It says the port is managed
  from here. A worker on the port reads that and not this repository's.
- runtime dependencies of the ltr8 family alone: ltr8-unicode-identifier, by which a host name is
  judged, and ltr8-unicode-units, by which a length is counted in code points, and nothing outside
  the family.
- a `README.md` with the siblings' sections, Issues and contributions and the Licence's copyright
  line among them, and a `CONTRIBUTING.md` that points here.
- the `LICENSE` every ltr8 repository carries, and a `NOTICE`.
- a `CHANGELOG.md`, of what each version changed for its users. It names no version until the owner
  has agreed one.
- CI on the oldest runtime the package admits and on the newest released line.

The repository is created with the siblings' settings, on the owner's word: public, Apache-2.0,
issues off, the creation of pull requests restricted to collaborators, and `main` protected so
that it takes only a pull request whose checks passed. Its package's issues URL is this
repository's.

## Joining the suite

The port has a test that reads every case of [`conformance/cases/`](../conformance/cases/) and asks
it of the library, its reader. [`conformance/cases/README.md`](../conformance/cases/README.md) is
all that its author needs.

- It reads the suite at a commit of this repository, pinned by its full SHA in the port. A script of
  the port fetches it, in CI as on a desk. A suite that was not fetched fails the test.
- It states the versions of the case format it reads, and refuses a suite of another, as the
  contract's The version says. The suite is written to version 3, and every port's reader reads
  version 3.
- It asks every `value` case through every write the port has of the format: a format's write
  made with the case's options, of the value and of its parts, into a sink that already holds text
  and into an array, with the format's check of a write, and of a case with no option the port's
  plain writes too ([`surface.md`](surface.md), A write). A refused write leaves its sink or its
  array as it was. A refusal's `count` is compared where the case holds one.
- It asks every accepted case that holds `written` the write of the value read, which writes exactly
  `written`, and every case with `input` the port's write of a text, where it has one, which appends
  the input as given or refuses as the read does. A case of `mailbox`, `uri-reference`,
  `iri-reference` or `uri-template` holds no `written`: the value holds its text, so a port that
  has a value type of them writes the value read and compares the text appended with the `input`
  ([`conformance/cases/README.md`](../conformance/cases/README.md), A write).
- It skips no case but those of a capability the port declares it lacks. The declaration is a row of
  [`differences.md`](differences.md), Capability declarations.
- A wrong answer planted in a copy of the cases is shown to fail it. `ltr8cases.py plant` makes the
  copy, and the contract's section The tools has the command.
- The port's own tests hold what no case states:
  - octets that are no UTF-8, to `punycode` and `uri-template`, whose cases hold none, where a read
    takes octets or the language's string is octets: a Go `string` in a variable of an expansion
    among them;
  - a value its host's type holds and no format reads: an address with a zone, and Go's `Addr` and
    `Prefix` that are none, in each write, each option and each making of a value;
  - a value that does not change, and two that are equal have one hash, where the language has one;
  - the list given to an option, or the variables given to an expansion, changed after;
  - an option of a wrong type, where the language lets a caller write it, a text given for a list
    among them;
  - every code point of the host's Unicode against RFC 5892's property as the suite's `names.py`
    derives it, or against IANA's table, since the suite asks of few;
  - a read of a range of a larger text, where the port has one: what stands before and after the
    range changes no answer, the length is the range's, and an index counts from the start that
    `surface.md` says;
  - a write's refusal of a value no text spells, which no value of the suite's shape is: an IPv6
    address with a scope, an EUI of another width, a prefix length outside 0 to the width or a port
    outside -1 to 65535, each given by parts, as each port's write refuses
    ([`differences.md`](differences.md), Of the surface);
  - the index of a host name's and a host and port's write of a value refused under `refuse_idn`
    or `refuse_no_port`, which no case compares: the index the read of the text the write would
    have made gives, into that text, the cause of `HOST` at its own index, and that text and that
    index handed to a caller's write refusal, where the port takes one;
  - the host's reason a host and port's `syntax` refusal is handed, of a read and of a write,
    where the port takes a caller's refusal, since no case states a cause: for `HOST` the host's
    reason under the format's own options, `refuse_idn` among them, `NAME_TOO_LONG` for
    `HOST_TOO_LONG`, and none for every other reason;
  - the reader's own comparisons, by the contract's A reader's own tests: for each kind of answer it
    compares, a planted wrong answer of that kind in place of the port's, which the reader fails.
    The kinds are the verdict, the reason, the index, the constraint, the kind of the refusal, the
    count, the bound where the port's refusal carries one, the value read, the text written, the
    check of a write, and a refused write that appends to its sink.

A port is one of the ports when its reader passes every case it is asked, and every difference is
an entry of `differences.md`. The comparison of ports that
[`conformance/README.md`](../conformance/README.md) describes is not written, and a new port writes
no adapter for it.

## Joining the project

1. Its column in [`surface.md`](surface.md), with its mark as a proposal gone; its row in
   `README.md`'s table and in each of `CLAUDE.md` and [`releasing.md`](releasing.md), in place of
   "to be written"; and its option in the issue form.
2. A release candidate through a trusted publisher where the registry has one, with no token stored
   anywhere, approved by the owner. A Go module has no candidate: its tag is as public and as
   lasting as a release's.
3. The release that aligns it, on the owner's word: the current `MAJOR.MINOR`, with a patch of its
   own, normally 0 and higher where its registry already holds that number
   ([`releasing.md`](releasing.md)). The project version is released, so it joins that one.
