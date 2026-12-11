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
| TypeScript | none |

## Ones that change an answer

- **The Unicode version a host name is judged by.** Two ports that judge by different Unicode
  versions may part on a code point assigned between them, and nowhere else, by the rule in
  `conformance/cases/README.md`, The Unicode version. Every case answers alike in each version
  from the floor to the ceiling it states. The Java judges by its host's version, from
  `Character`; the TypeScript by its tables', 16.0, which `IDNA_UNICODE_VERSION` gives.

## Ones that change no answer

- **A value is the host's type in Java and its canonical text in TypeScript.** The Java answers
  with `Inet4Address`, `Inet6Address` and `byte[]`, and records of its own where the JDK has no
  type that holds the value; the TypeScript answers each value as its text under a branded type,
  and an EUI as a `Uint8Array`. The ports agree in their answers, not in their types.
- **Only the Java converts a reference to its host's URI type.** JavaScript's `URL` resolves,
  normalises and maps a host, so no conversion to it keeps a reference as it is.
