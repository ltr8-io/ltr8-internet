# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

## Capability declarations

The capabilities each port declares it lacks, which its reader of the conformance suite skips
(`conformance/cases/README.md`, The capabilities).

| Port | Declares it lacks |
| --- | --- |
| Java | none |
| TypeScript | `octets`: every read takes a `string`, and none takes octets |
| Rust | `lone_surrogates`, `NOT_UNICODE` and `other_family_network`: a `str` holds no lone surrogate, which the 5 cases of `NOT_UNICODE` fall within, so 130 cases are skipped; and an `Ipv4Network` option cannot hold a network of the other family |

## Ones that change an answer

- **The Unicode version a host name is judged by.** Each port judges by its host's version, so two
  hosts of different versions may part, in one port or between two, by the rule in
  `conformance/cases/README.md`, The Unicode version. Every case answers alike in each version from
  the floor to the ceiling it states. Two hosts part on:
  - a code point assigned between their versions;
  - U+1171E, which 16.0 made a spacing mark. From 16.0 it is refused in a right-to-left label, and
    it no longer joins, so that U+1820 U+200C U+1171E U+1820 is read at 15.1 and refused from 16.0;
  - U+1B3A, U+1B3C and U+1B42, whose Bidi_Class 18.0 changed. From 18.0 they are refused in a
    right-to-left label.
- **The Rust judges by the version of ltr8-unicode-identifier**, 18.0 at the commit it pins, and has
  no host version. It parts from a host of 17.0 on every code point that 18.0 assigned, 12,449 of
  them, which the Rust reads or refuses by their properties where the host finds them unassigned.
  It parts from a host of 17.0 also on U+1B3A, U+1B3C and U+1B42, by their Bidi_Class: the Rust
  refuses them in a right-to-left label with `BIDI_RULE`, as the entry above says. The hub's
  `names.py` is of Unicode 15.1 and parts from the Rust on 22,995 code points, all unassigned at
  15.1.
- **A JavaScript host whose `normalize` is older than its properties.** The TypeScript reads a
  character as unassigned there where `normalize` does not know it and its normalization matters,
  116 characters from 16.0 to 18.0. By Apple's published sources, Safari on macOS 26.0 to 26.3 is
  such a host. None has been run.

## Not yet written

The Rust is without three questions of [`surface.md`](surface.md), which no stated case asks:
[ltr8-io/ltr8-internet#40](https://github.com/ltr8-io/ltr8-internet/issues/40).

- The first character of a label that IDNA2008 does not permit, as `idna_character_violation`.
- Whether RFC 5893's Bidi rule applies to a label, and what it refuses: `idna_has_right_to_left`
  and `idna_bidi_violation`.
- Expanding a URI Template and reading the result as a reference.

The Rust judges a label's characters and its Bidi rule inside the read of a host name, and a
caller who expands a template reads the `String` it answers with a reference parser of its own.

## Ones that change no answer

- **A value is the host's type in Java and its canonical text in TypeScript.** The Java answers
  with `Inet4Address`, `Inet6Address` and `byte[]`, and records of its own where the JDK has no
  type that holds the value; the TypeScript answers each value as its text under a branded type,
  and an EUI as a `Uint8Array`. The ports agree in their answers, not in their types.
- **Only the Java converts a reference to its host's URI type.** JavaScript's `URL` resolves,
  normalises and maps a host, so no conversion to it keeps a reference as it is.
- **Only the Java masks a userinfo's password in a quotation so far.** The rule is every port's
  (`conformance/cases/README.md`, Judging a case): a quotation of a reference shows `***` after the
  first `:` of a userinfo, found lexically. The TypeScript, the Rust, the Go and the Python quote a
  reference as written until they move, and no case states a message. The Java's
  `JavaUriConversionException` keeps `java.net.URI`'s exception as its cause, whose message holds
  the text unmasked.
- **The Rust cannot say an option no type holds.** A length below 0, a prefix or a port above what a
  `u8` or a `u16` holds, are no value a program can write, so the 20 cases that state one run as
  refusals of the options: the reader holds that they cannot be said.
- **The Rust reads octets that are no UTF-8** as a character of no code point, refused where it
  stands. Only the Java reads octets besides it: the TypeScript reads none. No read goes through
  `from_utf8_lossy`.
- **A host and port's refusal carries the host's reason as data.** `HostPortReason::Host` holds a
  `HostReason`, and `HostTooLong` holds none, where the Java and the TypeScript attach the host's
  `NAME_TOO_LONG` as the cause.
- **An expansion's refusal has no `variable`** in the Rust: it has the reason and the byte index of
  the variable's name in the template.
- **A refusal's index counts bytes in the Rust.** It is an `Option<usize>` in the errors of host
  names, hosts, hosts and ports, mailboxes and Punycode, where a reason may name no position, and a
  plain `usize` in those of addresses, networks, EUIs, references and templates. The cases count
  code points, which the Rust's reader converts.
- **A network, a name, a reference, a template and a mailbox are types of the library**, and an
  address is `core::net`'s. The parsers made of the same options once resolved are equal.
