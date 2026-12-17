# ltr8-internet

ltr8-internet reads the text forms of network identifiers, each to its standard: URI and IRI
references ([RFC 3986](https://www.rfc-editor.org/rfc/rfc3986),
[RFC 3987](https://www.rfc-editor.org/rfc/rfc3987)), URI Templates
([RFC 6570](https://www.rfc-editor.org/rfc/rfc6570)), IPv4 addresses as RFC 3986 writes them, IPv6
addresses ([RFC 4291](https://www.rfc-editor.org/rfc/rfc4291),
[RFC 5952](https://www.rfc-editor.org/rfc/rfc5952)), CIDR networks
([RFC 4632](https://www.rfc-editor.org/rfc/rfc4632)), EUI-48 and EUI-64 addresses
([RFC 9542](https://www.rfc-editor.org/rfc/rfc9542)), host names
([RFC 1123](https://www.rfc-editor.org/rfc/rfc1123), and IDNA2008:
[RFC 5890](https://www.rfc-editor.org/rfc/rfc5890),
[RFC 5891](https://www.rfc-editor.org/rfc/rfc5891),
[RFC 5892](https://www.rfc-editor.org/rfc/rfc5892),
[RFC 5893](https://www.rfc-editor.org/rfc/rfc5893) and the Punycode of
[RFC 3492](https://www.rfc-editor.org/rfc/rfc3492)), hosts, and mailboxes
([RFC 5321](https://www.rfc-editor.org/rfc/rfc5321),
[RFC 5322](https://www.rfc-editor.org/rfc/rfc5322) and
[RFC 6531](https://www.rfc-editor.org/rfc/rfc6531)).

Each is a short text, written by a person or a program, that names something on a network: a
resource, an address, a network, a host or a mailbox. Its standard gives the grammar the text is
judged by. A host name may hold characters beyond US-ASCII, and IDNA2008 judges each of them by
its Unicode properties.

ltr8-internet is one library for these text forms in several languages, and every port answers
alike. This repository is the project's hub, and holds what the ports share and none of them
owns: the issues, the conformance suite and the versions, for every language. The documentation
of the ltr8 libraries is published at https://ltr8.io.

A URI or IRI reference and a URI Template longer than 8,192 code points are refused before they
are read, unless the caller raises the limit, to 65,536 at most. So is a mailbox longer than 1,024
where its domain may be any `dot-atom`, to 8,192 at most. [`docs/surface.md`](docs/surface.md) names
the option. These limits are the library's and no standard's, and a longer text takes a parser of
one's own. Punycode by itself is held to 256 code points, read and written, and no option raises it.
Every other text is bounded by its standard or its form, but for a port's leading zeros, which
nothing bounds.

Every port has released 1.0.0, and the Java and the TypeScript have released 1.0.1.
[`docs/surface.md`](docs/surface.md) gives each question and its name in each language.

## The ports

| Port       | Repository                                                                      | Package                                                                                | Released | Minimum runtime                                                            |
| ---------- | ------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | -------- | -------------------------------------------------------------------------- |
| Java       | [ltr8-internet-java](https://github.com/ltr8-io/ltr8-internet-java)             | [`io.ltr8:ltr8-internet`](https://central.sonatype.com/artifact/io.ltr8/ltr8-internet) | 1.0.1    | Java 21                                                                    |
| TypeScript | [ltr8-internet-typescript](https://github.com/ltr8-io/ltr8-internet-typescript) | [`@ltr8/internet`](https://www.npmjs.com/package/@ltr8/internet)                       | 1.0.1    | Node 24; Chrome or Edge 143, Firefox 134, Safari on macOS 15.4 or iOS 18.4 |
| Python     | [ltr8-internet-python](https://github.com/ltr8-io/ltr8-internet-python)         | [`ltr8-internet`](https://pypi.org/project/ltr8-internet/)                             | 1.0.0    | Python 3.12                                                                |
| Go         | [ltr8-internet-go](https://github.com/ltr8-io/ltr8-internet-go)                 | [`ltr8.io/internet`](https://pkg.go.dev/ltr8.io/internet)                              | 1.0.0    | Go 1.26                                                                    |
| Rust       | [ltr8-internet-rust](https://github.com/ltr8-io/ltr8-internet-rust)             | [`ltr8-internet`](https://crates.io/crates/ltr8-internet)                              | 1.0.0    | Rust 1.85                                                                  |

This table is the record of what is released, and is changed with each release. Each port's
README says how to install and use it.

A host name beyond ASCII is judged by its host's version of Unicode, but in the Rust, which has no
host version and judges by the 18.0 of ltr8-unicode-identifier's tables on every compiler
([`docs/differences.md`](docs/differences.md)). Every case answers alike in
each version from the suite's floor to its ceiling
([`conformance/cases/README.md`](conformance/cases/README.md), The Unicode version). Java 21
carries 15.0 and Java 25 16.0; Node 24.3 carries 16.0 and a later Node 24 17.0; Python 3.12 carries
15.0, 3.13 15.1, 3.14 16.0 and 3.15 17.0; Go 1.26 carries 15.0 and Go 1.27 17.0. A runtime older
than its port's minimum is not supported: the library cannot know every behaviour of an earlier
runtime, and what a port answers there is not promised.

## Versions

The ports agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at `1.0.x` has the
same surface and gives the answers of the conformance suite at `1.0`, but for the differences
[`docs/differences.md`](docs/differences.md) lists, and a conformance run that passed between the
commits released. A minor or major version changes what a caller sees, and is released in every port
together: a port with nothing to change still releases the number. A patch is one port's, a fix that
changes nothing of the surface and no answer the suite asks for, and moves no other port's number. A
prerelease is a port's own, spelled as its ecosystem spells one, and claims no alignment with the
other ports. A new port joins at the current `MAJOR.MINOR`, with a patch of its own: normally 0, and
higher where its registry already holds that number. It does so once it passes the suite. The
conformance suite at `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`, and a patch moves
no tag here. The table above records what each port has released.

The first project version is 1.0.0, and every port has released it; the Java and the TypeScript have
since released a patch, 1.0.1. This repository is tagged `v1.0.0` at `778b06d`.

## Conformance

The conformance suite is kept here, under [`conformance/`](conformance/README.md). It is what "the
ports agree" means. Its stated cases are written, with the contract a port's reader is written to;
its README says what the whole is held to.

## No port is the reference

The standards are. A port is right where it answers as the text form's standard says, and two
ports that disagree are settled by reading that standard, never by which was written first or
which is published. The suite finds the disagreement; it does not say who is wrong.

## Reporting a problem

A report about any port, or about the project, is filed at
[ltr8-io/ltr8-internet/issues](https://github.com/ltr8-io/ltr8-internet/issues). The ports' own
repositories take no issues.

A useful report of a wrong answer holds the value, the question asked of it, what its standard
says should happen, what each port you tried did, and the version of each with the runtime it ran
on. A value on which two ports disagree is a report even when you cannot tell which one is wrong.
A place where the documentation is wrong, or a proposal, is filed the same way.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says what to file and what
happens to it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE).
