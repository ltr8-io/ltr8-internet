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
| Python | none: every read but a URI Template's takes a `str` or its UTF-8 as octets, so the 1,543 cases of `octets` are run, and no case is skipped |
| Rust | `lone_surrogates`, `NOT_UNICODE`, `CODE_POINT` and `other_family_network`: a `str` holds no lone surrogate, which the 5 cases of `NOT_UNICODE` and the 4 of `CODE_POINT` fall within, and an `Ipv4Network` option cannot hold a network of the other family, so 148 cases are skipped, 123 and 25 |
| Go | `lone_surrogates`, `NOT_UNICODE` and `CODE_POINT`: a `string` holds any octets and a JSON lone surrogate cannot reach one, so 123 cases are skipped, the 5 of `NOT_UNICODE` and the 4 of `CODE_POINT` within them. It runs the 1,543 of `octets`, the 25 of `other_family_network` (a `netip.Prefix` holds a network of either family) and the 20 of `PREFIX_OF_COMPOSITE` |

Every port's reader, on its `main`, not released, reads version 3 of the case format, at `fca64b7`,
a commit of this hub's `main`, of 9,493 cases. That commit states the suite's `refuse_idn`,
`refuse_no_port`, `refuse_relative` and `refuse_fragment` (ltr8-io/ltr8-internet#80), and every
port's `main` holds the four and reads their cases. Each port's own count of the suite:

| Port | At `fca64b7` |
| --- | --- |
| Java | 9,493 run, none skipped |
| TypeScript | 7,950 run, the 1,543 of `octets` skipped |
| Python | 9,493 run, none skipped |
| Go | 9,370 run, the 123 of `lone_surrogates` skipped, the 5 of `NOT_UNICODE` and the 4 of `CODE_POINT` within them |
| Rust | 9,345 run, of which 8,097 pass and 1,248 are asked nothing by a stated cause, and 148 skipped: the 123 of `lone_surrogates` and the 25 of `other_family_network` |

No port
declares `write_options` or `count`: each writes under options through its formats, and each one's
length refusals carry the count. The TypeScript's reader asks the writer's reason of each refused
write of Punycode of `punycodeWriteRefusal`, a function of `src/punycode.ts` that the package does
not export, so it declares no `write_reasons`; a caller of the package's `encodePunycode` is
answered `undefined`, and no reason.

- The Java's `IriConstraintException`, `MailboxConstraintException` and
  `UriTemplateConstraintException` have `bound()` and `count()`, and its `ReadRefusal`'s `length` is
  handed the count.
- The TypeScript's `IriConstraintError`, `MailboxConstraintError` and `UriTemplateConstraintError`
  have `bound` and `count`, each a `number`, absent on every other constraint, and its
  `readRefusal`'s `length` is handed the count.
- The Python's `IriConstraintError`, `MailboxConstraintError` and `UriTemplateConstraintError` have
  `bound` and `count`, each an `int`, `None` on every other constraint, and its `ReadRefusal`'s
  `length` is handed the count.
- The Go's `IRIConstraintError`, `MailboxConstraintError` and `URITemplateConstraintError` have
  `Count` and `Bound`, each an `int64`, -1 on every other constraint, and its `ReadRefusal`'s
  `Length` is handed the count.
- The Rust's `IriParserError`, `MailboxParserError` and `UriTemplateParserError` refuse a length as
  `Length`, of `constraint`, `count` and `bound`, the two figures each a `u64`.

## Ones that change an answer

- **A lone surrogate written as Punycode.** The suite refuses the write of a text holding one, with
  the writer's reason `CODE_POINT`, since its Punycode is a text every read refuses (the manager's
  reading; `conformance/cases/README.md`, The writer's reasons). The Java's `Idna.encodePunycode` at
  its `main`, not released, refuses it with an empty `Optional`, where its 1.0.1 wrote U+D800 as
  `ib9b`, a change of an answer its changelog records. It judges the surrogate before it encodes,
  after a text's 256 code points, so `punycode.value.14` to `.18` agree with it on the verdict; its
  write gives no reason. The Python's `encode_punycode` at its `main`, not released, run, refuses
  it in the suite's order, with an `InternetTextError`, a `ValueError`, whose `reason` is
  `CODE_POINT`: `punycode.value.17`, of 257 code points, with its `PunycodeLimitError` of
  `TOO_LONG`, and `punycode.value.18`, of 101 code points whose Punycode would have 284, with the
  `InternetTextError`, before it encodes. Its 1.0.0 raised a `ValueError` that names no reason, and
  its changelog records the change of the error's type and `args`. The TypeScript's
  `encodePunycode` at its `main`, not released, refuses it in the suite's order, answering
  `undefined` with no reason, where its 1.0.1 wrote U+D800 as `ib9b`, a change of an answer its
  changelog records. The Go's and the Rust's strings cannot hold one, and they lack
  `lone_surrogates`.

- **The Unicode version a host name is judged by.** Each port judges by its host's version, so two
  hosts of different versions may part, in one port or between two, by the rule in
  `conformance/cases/README.md`, The Unicode version. Every case answers alike in each version from
  the floor to the ceiling it states. Two hosts part on:
  - a code point assigned between their versions;
  - U+1171E, which 16.0 made a spacing mark. From 16.0 it is refused in a right-to-left label, and
    it no longer joins, so that U+1820 U+200C U+1171E U+1820 is read at 15.1 and refused from 16.0;
  - U+1B3A, U+1B3C and U+1B42, whose Bidi_Class 18.0 changed. From 18.0 they are refused in a
    right-to-left label.
- **The Go judges by the Unicode of the Go that builds it**, 15.0 in Go 1.26 and 17.0 in Go 1.27,
  and the properties of a code point by `unicode` and ltr8-unicode-identifier's tables. It parts
  from a host of another version on a code point assigned between them. Measured over 2,223,878
  texts of host names, the single code points among them and the contexts of each, Go 1.26 and Go
  1.27 answer differently on 19,371 texts, 19,126 of them in the verdict and the rest in the reason
  or index. Those texts hold 9,688 distinct code points besides `a`. The count of texts is no count
  of code points, and neither is a count of the code points assigned between the versions. One of
  them is the text U+1820 U+200C U+1171E U+1820 above. Go 1.27 parts from the 16.0 of the Java and
  the TypeScript on 9,334, each assigned in 17.0.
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

The Python, the Go and the Rust do not expand a URI Template and read the result as a reference in
one call, as the Java and the TypeScript do. A caller expands to a text and reads it with a
reference format. Whether they need it is worked out
when a project uses the type:
[ltr8-io/ltr8-internet#73](https://github.com/ltr8-io/ltr8-internet/issues/73).

## Of the surface

Four questions are asked of some ports and not others, or are answered in shapes that differ. No
case of the suite asks any of them.

- **A write's refusal of a value no text spells is given in five sets of reasons.** The Java's
  formats refuse, at their `WriteRefusal`'s `unwritable`, with a reason of `InternetTextException`:
  an IPv6 address with a scope, `SCOPED_ADDRESS`; an EUI of another width than the format's,
  `EUI_WIDTH`; a prefix length outside 0 to the family's width, given by parts, `PREFIX_LENGTH`; and
  a port outside -1 to 65535, `PORT`. No value of the suite's shape is one: an `ipv6` value is 16
  octets and holds no scope, an EUI's holds the format's width, a network's prefix length is 0 to
  the width, and a port's 0 to 65535. So none is a writer's reason of the suite
  (`conformance/cases/README.md`, The writer's reasons), and the Java's own tests hold them. The
  TypeScript's formats on its `main`, not released, refuse at their `writeRefusal`'s `unwritable`
  with a reason of `InternetTextError`: `EUI_WIDTH`, `PREFIX_LENGTH` and `PORT`, a port being no
  integer of 0 to 65535 nor `undefined`. Its value is its canonical text, which holds no scope, so
  it has no `SCOPED_ADDRESS`, and its own tests hold the three. The Python's formats on its `main`,
  not released, refuse at their `WriteRefusal`'s `unwritable` with a reason of `InternetTextError`:
  `SCOPED_ADDRESS`, `EUI_WIDTH` and `PREFIX_LENGTH`, and its own tests hold the three. It has no
  `PORT`: a `HostPort` refuses a port outside 0 to 65535 when it is made. The Go's formats refuse at
  their `WriteRefusal`'s `Unwritable` with a `*TextError` of a `TextReason`: the zero `Addr` or
  `Prefix`, `ZERO_ADDRESS`; an address with a zone, `SCOPED_ADDRESS`; `EUI_WIDTH`; `PREFIX_LENGTH`;
  and a port given by parts outside -1 to 65535, `PORT`. The Rust's formats refuse as `Unwritable`,
  of an `UnwritableReason`, an EUI of another width, `EuiWidth`, and a prefix length given by parts
  above the width, `PrefixLength`; an `Ipv6Addr` holds no scope and a port is a `u16`, so it has no
  other. Each port's own tests hold its reasons (`surface.md`, A write).

- **A label's first character that IDNA2008 refuses, and the Bidi rule it breaks, answer in three
  shapes.** The Java's `Idna.characterViolation` and `Idna.bidiViolation` answer an
  `Optional<Idna.Violation>`, and the TypeScript's `idnaCharacterViolation` and `idnaBidiViolation`
  an `IdnaViolation` or `undefined`: each a rule, an index and a message, the Bidi rule named
  `BIDI_RULE_1` to `BIDI_RULE_6`. The Python answers the character's index in code points, or the
  condition's number, 1 to 6, or `None`. The Go answers the character's index in bytes, or the
  condition's number, with whether there is one. The Rust answers an `Option` of the character's
  place in bytes, or an `Option<IdnaBidiRule>`.
- **Whether a name holds an internationalized label** is asked of the Java (`HostName.isIdn()`),
  the TypeScript (`isIdnHostName`) and the Rust (`HostName::is_internationalized`), each true where
  a label is written as an A-label or a U-label. The Python and the Go have no such entry point.
- **What the library's own refusal makes of the host's reason a caller hands it.** On each port's
  `main`, in no release, a host and port's `syntax` refusal is handed the host's reason
  (`surface.md`, Hosts and ports), and a caller's refusal may hand its arguments on to the library's
  own. The Java's `ReadRefusal.throwing()` and `WriteRefusal.throwing()` throw a
  `NullPointerException` for a null `host`, and an `IllegalArgumentException` for an empty one with
  `HOST` or `HOST_TOO_LONG`, a present one with any other reason, or a host's reason the text is not
  refused for. The Python's `DEFAULT_READ_REFUSAL` and `DEFAULT_WRITE_REFUSAL` raise a `ValueError`
  where the host's reason does not fit: a host's reason for `HOST`, `NAME_TOO_LONG` for
  `HOST_TOO_LONG`, and `None` for every other reason, and a `TypeError` where it is neither a `str`
  nor `None`. They make the cause of the reason handed, and do not judge it against the text, so
  `xn--zz:80` handed `EMPTY_LABEL` answers a cause of `EMPTY_LABEL`. The TypeScript's
  `HOST_PORT_READ_REFUSAL` and `HOST_PORT_WRITE_REFUSAL` do not read the argument, and read the text
  again for the cause. The Go has no refusal of the library's own that a caller calls: a format
  whose `ReadRefusal` or `WriteRefusal` is nil gives the library's errors. The Rust takes no
  caller's refusal. A caller's refusal written with the earlier parameters, without the host's
  reason, no longer compiles in the Java and the Go. In the TypeScript it keeps working, handed the
  argument it leaves unread. In the Python it is taken when the format is made, since a refusal is
  held to the names of its methods alone, and raises Python's own `TypeError` when a read or a write
  calls it. No case states a cause.

## Ones that change no answer

- **A value is the host's type in Java and its canonical text in TypeScript.** The Java answers
  with `Inet4Address`, `Inet6Address` and `byte[]`, and records of its own where the JDK has no
  type that holds the value; the TypeScript answers each value as its text under a branded type,
  and an EUI as a `Uint8Array`. The ports agree in their answers, not in their types. An
  `Inet6Address` may hold a scope, which no value of the suite holds, so a case asks the JDK's type
  only of what it holds exactly. The Java's format refuses an address with a scope, and
  `InternetAddress.text` writes none (Of the surface).
- **A value's own text is no write the suite asks.** The Java's `CidrInet4Network.text()` and
  `toString()`, and a host's `toString` of an address, take no option, and the suite asks no
  `value` case of them; it asks a format's write, and of a case with no option the port's plain
  writes, `InternetAddress.text` and the networks' `writeText` in the Java
  (`conformance/cases/README.md`, A write).
- **Only the Java converts a reference to its host's URI type.** JavaScript's `URL` resolves,
  normalises and maps a host, so no conversion to it keeps a reference as it is.
- **A refusal holds no part of a reference, userinfo included.** The rule is every ltr8 library's
  (the contract's Judging a case, and `conformance/cases/README.md`, What a refusal holds): a
  message states the reason, the index and a length or count, and no message, field or cause holds
  a character of the text, as a host's own URI type's exception would. Nothing is quoted, so
  nothing is masked, and no case states a message.
- **The Rust cannot say an option no type holds.** A length below 0, a prefix or a port above what a
  `u8` or a `u16` holds, are no value a program can write, so the 20 cases that state one run as
  refusals of the options: the reader holds that they cannot be said.
- **The Rust reads octets that are no UTF-8** as a character of no code point, each maximal subpart
  of them one, refused where it stands. The Python reads them so too, each subpart a character that
  no format admits, refused at its first octet. The Java and the Go read octets besides them, and
  the TypeScript reads none. No read goes through `from_utf8_lossy`.
- **A host and port's refusal carries the host's reason as data.** `HostPortReason::Host` holds a
  `HostReason`, and `HostTooLong` holds none, where the Java and the TypeScript attach the host's
  `NAME_TOO_LONG` as the cause.
- **An expansion's refusal has no `variable`** in any port: it has the reason and the index of the
  variable's name in the template.
- **A refusal's index counts bytes in the Go**, an `int` that is -1 where a reason names no
  position, in every error. The `*...SyntaxError` types hold `Reason` and `Index`, and a refusal by
  an option, `*...ConstraintError`, holds a `Constraint` and no index. The cases count code points,
  which the Go's reader converts.
- **The index of an expansion's refusal does not count bytes in the Java, the TypeScript and the
  Python.** The Go and the Rust give the byte where the variable's name stands in the template; for
  `aé{/lw:30}` the Go says 5 where the Java, the TypeScript and the Python say 4, the Python
  counting code points. No case states the index.
- **A zero value in the Go is no value, but for a reference and a template.** The zero `HostName`,
  `Host`, `HostPort` and `Mailbox` are empty, and `MarshalText` answers `ErrZero`; `IsZero` of a
  `HostName` and a `Host` says so. The zero `IRI` and `URITemplate` are the empty reference and the
  empty template. A `Value` has no text form.
- **A Go `netip.Prefix` and `netip.Addr` hold either family**, so a format of IPv4 may be given an
  option of IPv6: it is refused as an option that admits nothing, the 25 cases of
  `other_family_network`.
- **A host and port's refusal wraps the host's in the Go.** A `*HostPortSyntaxError` of `HOST`
  unwraps to a `*HostSyntaxError`, and one of `HOST_TOO_LONG` to a `*HostSyntaxError` of
  `NAME_TOO_LONG`, as the Java and the TypeScript attach it as the cause. The Rust holds it as data.
- **A refusal's index counts bytes in the Rust.** It is an `Option<usize>` in the errors of host
  names, hosts, hosts and ports, mailboxes and Punycode, where a reason may name no position, and a
  plain `usize` in those of addresses, networks, EUIs, references and templates. The cases count
  code points, which the Rust's reader converts.
- **A plain read of a network answers an Interface in the Python, and a network format a Network.**
  `ipaddress.IPv4Interface` holds the host bits that a plain read, `parse_ipv4_network`, keeps, and
  `IPv4Network` holds none, which a network format asks for. A format writes a Network alone, and
  `network_text` either.
- **A position that is absent is `undefined` in the TypeScript, and -1 in the Java.** A refusal
  whose reason names no position, a host name's and a host's `NAME_TOO_LONG`, a host and port's
  `HOST_TOO_LONG`, and a mailbox's `LOCAL_PART_TOO_LONG` and `DOMAIN_TOO_LONG`, has no `index` in
  the TypeScript. On its `main`, not released, a caller's `syntax` refusal is handed `undefined` for
  that index, an `IriValue` is handed `undefined` for `schemeEnd`, `userinfoEnd`, `hostFrom`,
  `hostTo`, `portAt`, `queryAt` and `fragmentAt` where the reference has no such part, and a
  reference's `constraint` refusal `undefined` for the scheme's end where it has no scheme, where
  the Java hands -1 for each.
- **A refusal's index counts UTF-16 units in the Java and the TypeScript**, the units of their
  strings, so a character beyond U+FFFF counts two. The cases count code points, which each reader
  converts (`conformance/cases/README.md`, Indexes and lengths).
- **A refusal's index counts code points in the Python's read of a `str`**, as the cases do, and
  so needs no conversion; in its read of octets it counts octets, which its reader converts. It is
  `None` where a reason names no position.
- **The Python judges a host name by its host's Unicode**, 15.0 in 3.12 to 17.0 in 3.15, and parts
  from another host as the first entry above says.
- **A network, a name, a reference, a template and a mailbox are types of the library**, and an
  address is `core::net`'s. A format built again from the options its accessors answer is equal to
  it.
