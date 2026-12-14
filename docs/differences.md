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
- **A JavaScript host whose `normalize` is older than its properties.** The TypeScript reads a
  character as unassigned there where `normalize` does not know it and its normalization matters,
  116 characters from 16.0 to 18.0. By Apple's published sources, Safari on macOS 26.0 to 26.3 is
  such a host. None has been run.

## Ones that change no answer

- **A value is the host's type in Java and its canonical text in TypeScript.** The Java answers
  with `Inet4Address`, `Inet6Address` and `byte[]`, and records of its own where the JDK has no
  type that holds the value; the TypeScript answers each value as its text under a branded type,
  and an EUI as a `Uint8Array`. The ports agree in their answers, not in their types.
- **Only the Java converts a reference to its host's URI type.** JavaScript's `URL` resolves,
  normalises and maps a host, so no conversion to it keeps a reference as it is.
