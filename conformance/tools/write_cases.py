"""Writes the suite's families into ``../cases/`` and its disputed cases into ``../disputed/``.

usage: write_cases.py [--check]

Every answer is computed here twice, by two means that share no code. The verdict, the reason and
the index are each format's scan, in ``addresses.py``, ``names.py`` and ``references.py``,
written from the rules ``../cases/README.md`` states. The verdict and the value are also read
independently: an address by Python's ``ipaddress`` and RFC 3986's ABNF as a regular expression; a
network and an EUI by regular expressions of their forms; a reference by RFC 3986 Appendix A's
and RFC 3987 section 2.2's ABNF and Appendix B's split; a mailbox by its ABNF; a host name by RFC
1123's LDH syntax and Python's Punycode codec. A case is written only where the two agree; a
disagreement stops the writer, since one of them is wrong. The text an address is written as is
Python's ``ipaddress``'s.

A value is written by the rule of a write, ``write_under``: a writer's reason first, then its text,
read back by the scan and the independent reading, which must both give the value, judged by the
options as that read judges it. Every accepted case's ``written`` is that write under its options,
and the value of every text refused for a constraint on it is written again and refused for the
same constraint, or the writer stops.

A case on which the Java module answers otherwise, and the RFC does not settle it for the module,
is written to ``../disputed/`` rather than the suite, with the sentence ``DISPUTED`` gives it.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import json
import random
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import addresses as ad  # noqa: E402
import hostports as hp  # noqa: E402
import ltr8cases as lc  # noqa: E402
import names  # noqa: E402
import punycode as pc  # noqa: E402
import references as rf  # noqa: E402
import templates as tp  # noqa: E402
import uritemplate_test  # noqa: E402

# Characters beyond ASCII put where a format's characters belong: a Latin-1 letter, a control, a
# separator, a fullwidth digit and letter, the replacement character, and two beyond the BMP.
BEYOND_ASCII = [0x80, 0xA0, 0xE9, 0x2028, 0x3000, 0xFF10, 0xFF41, 0xFFFD, 0x1D7CE, 0x1F600]
PRINTABLE = [chr(c) for c in range(0x20, 0x7F)]
# The printable characters that are no letter or digit, and one of each kind that is.
MARKS = [c for c in PRINTABLE if not c.isalnum()] + ["a", "Z", "0"]

# The cases on which the Java module and the suite differ, by format, text and options, each with
# its dispute.
DISPUTED: dict[tuple[str, str, str], str] = {}


def key(fmt: str, text, options) -> tuple[str, str, str]:
    return (fmt, json.dumps(lc.text(text)), json.dumps(options or {}, sort_keys=True))


# Each format: its scan, its independent reading, its value as JSON and its written text.

# A network parser's format reads a text as its network's format does, then holds the value to its
# rule, zero host bits, and its options.
# The formats whose text's length is held to options: max_length's default and its greatest.
LENGTHS = ("min_length", "max_length")
LIMITS = {
    "uri-reference": (8192, 65536),
    "iri-reference": (8192, 65536),
    "uri-template": (8192, 65536),
    "mailbox": (1024, 8192),
}
NETWORK_PARSERS = {"cidr4-network": "cidr4", "cidr6-network": "cidr6"}


def limits(fmt: str, options: dict) -> tuple[int, int] | None:
    """The default and the greatest max_length, or None where the text has no limit of the library's:
    a mailbox whose domain is a host name is bounded by its standards."""
    if fmt == "mailbox" and not options.get("allow_dot_atom_domain"):
        return None
    return LIMITS.get(fmt)


def length_refusal(fmt: str, options: dict, code_points: int) -> str | None:
    """The option that a text of ``code_points`` code points breaks."""
    limit = limits(fmt, options)
    if limit is None:
        return None
    if code_points < options.get("min_length", 0):
        return "min_length"
    return "max_length" if code_points > options.get("max_length", limit[0]) else None


def scan(fmt: str, t: list[int], options: dict):
    if fmt in ("ipv4", "ipv6"):
        return ad.scan_address(fmt, t)
    if fmt in ("cidr4", "cidr6"):
        return ad.scan_cidr(fmt, t)
    if fmt in ("eui48", "eui64"):
        return ad.scan_eui(fmt, t)
    if fmt == "host-name":
        return names.scan_host_name(t, options.get("refuse_idn") is True)
    if fmt == "host":
        return names.scan_host(t)
    if fmt == "mailbox":
        return rf.scan_mailbox(t, options)
    if fmt == "punycode":
        return pc.read(t)
    if fmt == "uri-template":
        return tp.scan_template(t)
    if fmt == "host-port":
        return hp.scan_host_port(t, options)
    return rf.scan_reference(fmt, t, options)


def independent(fmt: str, t: list[int], options: dict):
    if fmt in ("ipv4", "ipv6"):
        return ad.independent_address(fmt, t)
    if fmt in ("cidr4", "cidr6"):
        return ad.independent_cidr(fmt, t)
    if fmt in ("eui48", "eui64"):
        return ad.independent_eui(fmt, t)
    if fmt == "host-name":
        return names.independent_host_name(t, options.get("refuse_idn") is True)
    if fmt == "host":
        return names.independent_host(t)
    if fmt == "mailbox":
        return rf.independent_mailbox(t, options)
    if fmt == "punycode":
        return pc.independent_decode(t)
    if fmt == "uri-template":
        return tp.independent_template(t)
    if fmt == "host-port":
        return hp.independent_host_port(t, options)
    return rf.independent_reference(fmt, t, options)


def as_json(fmt: str, value):
    if fmt in ("ipv4", "ipv6", "eui48", "eui64"):
        return value.hex()
    if fmt in ("cidr4", "cidr6"):
        return {"address": value[0].hex(), "prefix_length": value[1]}
    if fmt == "punycode":
        return lc.text(value)
    return value


def written(fmt: str, value) -> str | None:
    if fmt in ("ipv4", "ipv6"):
        return ad.written_address(value)
    if fmt in ("cidr4", "cidr6"):
        return f"{ad.written_address(value[0])}/{value[1]}"
    if fmt == "host-name":
        return value["unicode"]
    if fmt == "host":
        return names.written_host(value)
    if fmt in ("eui48", "eui64"):
        return "-".join(f"{b:02X}" for b in value)
    if fmt == "punycode":
        text, other = pc.write(value), pc.independent_encode(value)
        assert text == (other if len(other) <= 256 else None), value
        return text
    if fmt == "host-port":
        return hp.written_host_port(value)
    return None


def networks(texts: list[str]):
    return [ad.network(t) for t in texts]


def constraint(fmt: str, options: dict, value) -> str | None:
    if fmt in ("ipv4", "ipv6"):
        if "within" in options and not any(
            ad.contains(n, value) for n in networks(options["within"])
        ):
            return "within"
        if any(ad.contains(n, value) for n in networks(options.get("excluding", []))):
            return "excluding"
        return None
    if fmt in ("cidr4", "cidr6"):
        assert not options, options
        return None
    if fmt in NETWORK_PARSERS:
        octets, length = value
        if not ad.host_bits_zero(octets, length):
            return "zero_host_bits"
        if "min_prefix" in options and length < options["min_prefix"]:
            return "min_prefix"
        if "max_prefix" in options and length > options["max_prefix"]:
            return "max_prefix"
        if "within" in options and not any(
            ad.contains(n, octets, length) for n in networks(options["within"])
        ):
            return "within"
        for n in networks(options.get("excluding", [])):
            if ad.contains(n, octets, length) or ad.contains((octets, length), n[0], n[1]):
                return "excluding"
        return None
    if fmt == "host-name":
        return None
    if fmt in ("uri-reference", "iri-reference"):
        return rf.iri_constraint(options, value)
    if fmt == "uri-template":
        return "max_level" if value["level"] > options.get("max_level", 4) else None
    if fmt == "host-port":
        port = value.get("port")
        if port is None:
            return None
        if port < options.get("min_port", 0):
            return "min_port"
        return "max_port" if port > options.get("max_port", hp.LARGEST_PORT) else None
    assert fmt == "mailbox" or not options, (fmt, options)
    return None


def builds(fmt: str, options: dict) -> bool:
    # A list that admits what it holds admits nothing when empty; excluding nothing builds.
    if options.get("within") == [] or options.get("schemes") == []:
        return False
    limit = limits(fmt, options)
    if limit is None and any(name in options for name in LENGTHS):
        return False
    if limit is not None:
        # The empty text is a reference and a template, and no mailbox.
        shortest = 1 if fmt == "mailbox" else 0
        least = options.get("min_length", 0)
        if least < 0 or not max(least, shortest) <= options.get("max_length", limit[0]) <= limit[1]:
            return False
    family = 4 if fmt in ("ipv4", "cidr4") else 6
    for name in ("within", "excluding"):
        for text in options.get(name, []):
            if (6 if ":" in text else 4) != family:
                return False
    if fmt in ("cidr4", "cidr6"):
        width = ad.WIDTH[fmt]
        lo, hi = options.get("min_prefix"), options.get("max_prefix")
        if any(v is not None and not 0 <= v <= width for v in (lo, hi)):
            return False
        if lo is not None and hi is not None and lo > hi:
            return False
    if fmt == "uri-template" and not 1 <= options.get("max_level", 4) <= 4:
        return False
    if fmt == "host-port":
        lo, hi = options.get("min_port", 0), options.get("max_port", hp.LARGEST_PORT)
        if not 0 <= lo <= hp.LARGEST_PORT or not 0 <= hi <= hp.LARGEST_PORT or lo > hi:
            return False
    return True


def counted(text, octets: bytes | None = None) -> int:
    """The code points of a text a length refuses, counted twice: as code points, and as the UTF-16
    units of the text less its pairs, or for octets as the characters Python's decoder gives, one
    U+FFFD for each maximal subpart of an ill-formed sequence."""
    n = len(lc.code_points(text))
    if octets is not None:
        other = len(octets.decode("utf-8", "replace"))
    else:
        s = "".join(map(chr, lc.code_points(text)))
        other = len(s.encode("utf-16-le", "surrogatepass")) // 2 - sum(ord(c) > 0xFFFF for c in s)
    if n != other:
        raise SystemExit(f"{text!r}: counted {n} code points, and {other}")
    return n


# The formats whose write of a value the suite states under options, by the rule of a write: the
# text the value is written as, read back by the format's scan and its independent reading, which
# must both give the value, and judged by the options as that read judges it. A network parser's
# format writes its network's text. A reference and a URI Template are written as their text, the
# text a case's value was read from (The formats).
WRITES_UNDER = {"ipv4", "ipv6", "cidr4", "cidr6", "cidr4-network", "cidr6-network", "eui48",
                "eui64", "host-name", "host", "host-port"}  # fmt: skip
WRITTEN_AS_TEXT = {"uri-reference", "iri-reference", "uri-template"}


# The options that narrow what a read admits, each refused as syntax: a value whose text the read
# under them refuses is refused for the read's reason (the contract's The kind of a write's refusal).
REFUSE = ("refuse_idn", "refuse_no_port", "refuse_relative", "refuse_fragment")


def write_under(fmt: str, value, options: dict) -> tuple | None:
    """What the format made with ``options`` writes for ``value``: ``("written", text)``,
    ``("reason", name)`` for a writer's reason, judged first, or for a reason of the read under
    ``options`` that refuses the text written, or ``("constraint", name, None)``. None for a format
    whose write under options the suite does not state."""
    reads = NETWORK_PARSERS.get(fmt, fmt)
    if fmt == "punycode":
        assert not options, options
        # The manager's order: the count of the text's code points, then a lone surrogate, whose
        # Punycode every read refuses for CODE_POINT, so that a write gives no text its own read
        # refuses, and then the length of the Punycode made.
        if len(value) > 256:
            return ("reason", "TOO_LONG")
        if any(0xD800 <= c <= 0xDFFF for c in value):
            return ("reason", "CODE_POINT")
        text = written(fmt, value)
        if text is None:
            return ("reason", "TOO_LONG")
        return ("written", text)
    if fmt not in WRITES_UNDER:
        return None
    text = written(reads, value)
    t = lc.code_points(text)
    # The text written reads back to the value under the options that widen or bound alone; under
    # all of them it is read as the format reads, and refused for the reason that read gives.
    wide = {k: v for k, v in options.items() if k not in REFUSE}
    back, other = scan(reads, t, wide), independent(reads, t, wide)
    if back[0] != "accepted" or back[1] != value or other != value:
        raise SystemExit(f"{fmt} {value!r}: written {text!r}, which reads back {back}, {other!r}")
    narrow, other = scan(reads, t, options), independent(reads, t, options)
    if (narrow[0] == "accepted") != (other is not None):
        raise SystemExit(
            f"{fmt} {value!r}: written {text!r}, read under {options} {narrow}, {other!r}"
        )
    if narrow[0] != "accepted":
        return ("reason", narrow[1])
    broken = constraint(fmt, options, back[1])
    return ("constraint", broken, None) if broken else ("written", text)


def hold_rewrite(fmt: str, text, options: dict, value, broken: str) -> None:
    """A text read and refused for a constraint on its value: the value, written again under all
    the case's options, is refused for the same constraint (the contract's Refused, with a
    constraint); and no text it is written again as breaks a length held by its default, which the
    case does not set (A value written again past a default length), or the writer stops."""
    reads = NETWORK_PARSERS.get(fmt, fmt)
    if fmt in WRITES_UNDER:
        got = write_under(fmt, value, options)
        if got != ("constraint", broken, None):
            raise SystemExit(f"{fmt} {text!r}: refused for {broken}, and written again {got}")
    again = written(reads, value)
    if again is None and fmt in WRITTEN_AS_TEXT:
        again = text
    if fmt not in WRITES_UNDER:
        # A format whose write under options this file does not make: the text written again
        # reads back to the value, which the options refuse for the same constraint.
        back = None if again is None else scan(reads, lc.code_points(again), options)
        if back is None or back[0] != "accepted" or back[1] != value:
            raise SystemExit(
                f"{fmt} {text!r}: refused for {broken}, and written again as {again!r}, {back}"
            )
        if constraint(fmt, options, back[1]) != broken:
            raise SystemExit(
                f"{fmt} {text!r}: refused for {broken}, and its value written again is not"
            )
    limit = limits(reads, options)
    held = limit and "max_length" not in options
    if again is not None and held and len(lc.code_points(again)) > limit[0]:
        raise SystemExit(
            f"{fmt} {text!r}: refused for {broken}, and written again past the default"
            f" max_length, {len(lc.code_points(again))} code points"
        )


def subparts(octets: bytes) -> tuple[str, list[int]]:
    """The text ``octets`` are read as, each maximal subpart a lone surrogate, and the octet each
    character begins at, then their end. Python's decoder hands its error handler one maximal
    subpart at a time."""
    text = []
    starts = []
    at = 0
    while at < len(octets):
        try:
            whole = octets[at:].decode("utf-8")
        except UnicodeDecodeError as error:
            good = octets[at : at + error.start].decode("utf-8")
            end = at + error.end
        else:
            good = whole
            end = None
        for c in good:
            text.append(c)
            starts.append(at)
            at += len(c.encode("utf-8"))
        if end is None:
            break
        text.append(chr(0xDC00 | octets[at]))
        starts.append(at)
        at = end
    starts.append(len(octets))
    return "".join(text), starts


class Writer:
    """Collects the cases of the suite and the disputed ones, each answer computed as the module's
    docstring says."""

    def __init__(self):
        self.families: list[lc.Family] = []
        self.disputed: dict[str, list[dict]] = {}
        self.counters: dict[str, int] = {}
        self.used: set = set()
        self.chosen: list[str] = []

    def family(self, name: str, about: str) -> list[dict]:
        cases: list[dict] = []
        self.families.append(lc.Family(name, about, cases))
        return cases

    def next_id(self, family: str, group: str) -> str:
        k = f"{family}.{group}"
        self.counters[k] = self.counters.get(k, 0) + 1
        return f"{k}.{self.counters[k]}"

    def read(
        self, cases, family: str, group: str, fmt: str, text, options=None, octets=None
    ) -> dict:
        """A case of ``text``, whose length is its code points, a lone surrogate counting one. Read
        from ``octets``, the text holds a lone surrogate for each maximal subpart of an ill-formed
        sequence, so that each counts one."""
        reads = NETWORK_PARSERS.get(fmt, fmt)
        t = lc.code_points(text)
        answer = scan(reads, t, options or {})
        other = independent(reads, t, options or {})
        value = answer[1] if answer[0] == "accepted" else None
        # Section 6.4's maxint is the library's 2^31 - 1, which Python's codec does not hold, and a
        # decoded surrogate is refused by the library's choice, where Python's codec gives one.
        chosen = reads == "punycode" and (
            answer[1:2] == ("OVERFLOW",)
            or (other is not None and any(0xD800 <= c <= 0xDFFF for c in other))
        )
        if chosen:
            self.chosen.append(f"{family}.{group}.{self.counters.get(f'{family}.{group}', 0) + 1}")
        elif (value is None) != (other is None) or (value is not None and value != other):
            raise SystemExit(
                f"{fmt} {text!r}: the scan answers {answer}, the independent {other!r}"
            )
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            assert builds(reads, options), (fmt, options)
            case["options"] = options
        case["input"] = lc.text(text)
        length = length_refusal(reads, options or {}, len(t))
        if length and family != "choice-length-limit":
            raise SystemExit(f"{fmt} {text!r}: of a length refused, in a family not of it")
        if length:
            case["refused"] = {"constraint": length, "count": counted(text, octets)}
        elif value is None:
            case["refused"] = {"reason": answer[1]}
            if answer[2] is not None:
                case["refused"]["index"] = answer[2]
        else:
            broken = constraint(fmt, options or {}, value)
            if broken:
                case["refused"] = {"constraint": broken}
                hold_rewrite(fmt, text, options or {}, value, broken)
            else:
                case["accepted"] = as_json(reads, value)
                if written(reads, value) is not None:
                    case["written"] = lc.text(written(reads, value))
                    held = write_under(fmt, value, options or {})
                    if held is not None and held != ("written", written(reads, value)):
                        raise SystemExit(
                            f"{fmt} {text!r}: read under {options}, its value written answers"
                            f" {held}"
                        )
        k = key(fmt, text, options)
        if k in DISPUTED:
            self.used.add(k)
            case["dispute"] = DISPUTED[k]
            self.disputed.setdefault(family, []).append(case)
        else:
            cases.append(case)
        return case

    def read_octets(self, cases, family: str, group: str, fmt: str, octets: bytes, options=None):
        """Octets that are no UTF-8. Each maximal subpart of an ill-formed sequence (Unicode section
        3.9), the octets one U+FFFD stands for, is read as one lone surrogate, which no format admits,
        and an index is turned into the octet it stands at."""
        text, starts = subparts(octets)
        case = self.read([], family, group, fmt, text, options, octets)
        assert "accepted" not in case, (fmt, octets)
        del case["input"]
        if "index" in case["refused"]:
            case["refused"]["index"] = starts[case["refused"]["index"]]
        case["octets"] = octets.hex()
        cases.append(case)

    def write_value(self, cases, family: str, group: str, fmt: str, value, options=None) -> None:
        """A value written under ``options``, or under none, by the rule of a write: a writer's
        reason first, then the read of the text it would write, which must give the value back,
        judged by the options as that read judges it."""
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            assert builds(NETWORK_PARSERS.get(fmt, fmt), options), (fmt, options)
            case["options"] = options
        case["value"] = as_json(NETWORK_PARSERS.get(fmt, fmt), value)
        answer = write_under(fmt, value, options or {})
        if answer is None:
            raise SystemExit(f"{fmt}: no rule of a write of {value!r} under {options}")
        if answer[0] == "written":
            case["written"] = lc.text(answer[1])
        elif answer[0] == "reason":
            case["refused"] = {"reason": answer[1]}
        else:
            case["refused"] = {"constraint": answer[1]}
            if answer[2] is not None:
                case["refused"]["count"] = answer[2]
        cases.append(case)

    def refuse_options(self, cases, family: str, group: str, fmt: str, options: dict) -> None:
        assert not builds(NETWORK_PARSERS.get(fmt, fmt), options), (fmt, options)
        cases.append(
            {
                "id": self.next_id(family, group),
                "format": fmt,
                "options": options,
                "refused": {"options": True},
            }
        )

    def expand(self, cases, family: str, group: str, template: str, variables: dict, stated=None):
        """A template, which the scan admits, expanded with ``variables``, each a string, a list of
        strings or a list of pairs; ``stated``, the source's answer: a string, or a list of strings
        one of which is the answer."""
        assert tp.scan_template(lc.code_points(template))[0] == "accepted", template
        answer = tp.expand(template, variables)
        other = tp.independent_expand(template, variables)
        if (answer[0] == "written") != (other is not None) or (
            other is not None and answer[1] != other
        ):
            raise SystemExit(
                f"{template!r}: the scan expands to {answer}, the independent {other!r}"
            )
        if stated is False:
            agree = answer[0] == "refused"
        elif stated is not None:
            agree = answer[0] == "written" and (
                answer[1] == stated if isinstance(stated, str) else answer[1] in stated
            )
            if not agree:
                raise SystemExit(
                    f"{template!r}: expanded to {answer}, its source states {stated!r}"
                )
        value = {
            "template": lc.text(template),
            "variables": {k: variable_json(v) for k, v in variables.items()},
        }
        case = {
            "id": self.next_id(family, group),
            "format": "uri-template-expansion",
            "value": value,
        }
        if answer[0] == "written":
            case["written"] = answer[1]
        else:
            case["refused"] = {"reason": answer[1]}
        cases.append(case)


# The octets that begin a character of two octets or more, C2 to F4, by the Unicode Standard's Table
# 3-7. A port that reads octets may misjudge one alone.


def leads() -> Iterator[tuple[int, int, int, int]]:
    """Each, the least and the greatest octet that may come second, and how many come after that."""
    for lead in range(0xC2, 0xF5):
        least = {0xE0: 0xA0, 0xF0: 0x90}.get(lead, 0x80)
        greatest = {0xED: 0x9F, 0xF4: 0x8F}.get(lead, 0xBF)
        yield lead, least, greatest, (lead >= 0xE0) + (lead >= 0xF0)


def lead_pairs(admits: Callable[[int], bool] = lambda c: True) -> Iterator[str]:
    """Of each, the first and the last character it begins that a format admits, where it has one."""
    for lead, least, greatest, after in leads():
        first = ord((bytes([lead, least]) + b"\x80" * after).decode())
        last = ord((bytes([lead, greatest]) + b"\xbf" * after).decode())
        low = next(filter(admits, range(first, last + 1)), None)
        high = next(filter(admits, range(last, first - 1, -1)), None)
        if low is not None and high is not None:
            yield chr(low) + chr(high)


def is_ucschar_or_iprivate(c: int) -> bool:
    return rf.is_ucschar(c) or rf.is_iprivate(c)


def lead_faults() -> Iterator[bytes]:
    """Each, and the octet just below and just above those that may come second: the two alone, and
    with the octets that would finish the character."""
    for lead, least, greatest, after in leads():
        for second in (least - 1, greatest + 1):
            yield bytes([lead, second])
            if after:
                yield bytes([lead, second]) + b"\x80" * after


# For each that begins a character a U-label holds, the one whose second octet is least and the one
# whose second octet is greatest, of those PVALID in every version of Unicode from 6.0 to 18.0.
# C2 begins U+00B7 alone, which is CONTEXTO. EE and F1 to F4 begin none.
LEAD_LETTERS = (
    "\u00b7\u00b7\u00e0\u00ff\u0101\u013e\u0142\u017e\u0180\u01bf\u01c0\u01ff\u0201\u023f\u0240\u027f"
    "\u0280\u02bf\u02c0\u02ee\u0300\u033f\u0342\u037d\u0390\u03bf\u03c0\u03fc\u0430\u043f\u0440\u047f"
    "\u0481\u04bf\u04c2\u04ff\u0501\u0527\u0559\u057f\u0580\u05bf\u05c1\u05f2\u0610\u063f\u0641\u067f"
    "\u0680\u06bf\u06c0\u06ff\u0710\u073f\u0740\u077f\u0780\u07b1\u07c0\u07f5\u0800\u0fc6\u1000\u1ff6"
    "\u214e\u2e2f\u3005\u3fff\u4000\u4fff\u5000\u5fff\u6000\u6fff\u7000\u7fff\u8000\u8fff\u9000\u9fcb"
    "\ua000\uafff\ub000\ubfff\uc000\ucfff\ud000\ud7a3\ufa0e\ufe73\U00010000\U0002b81d"
)


def lead_names() -> Iterator[str]:
    """A name for each pair of them, each in a label of its own, between two letters or, where it is
    right-to-left, before a digit."""
    for at in range(0, len(LEAD_LETTERS), 2):
        labels = []
        for c in LEAD_LETTERS[at : at + 2]:
            right_to_left = names.bidi(ord(c)) in ("R", "AL", "AN")
            labels.append(c + "1" if right_to_left else f"l{c}l")
        yield ".".join(labels)


def families() -> tuple[list[lc.Family], list[lc.Family]]:
    w = Writer()
    for make in [ipv4, ipv6, ipv6_written, choice_ipv6_mixed, address_options, cidr, cidr_written,
                 cidr_options, eui, choice_eui_colon, eui_written, host_name_ldh, host_name_idna, rfc3492,
                 punycode, choice_host_name, host, choice_host, mailbox, mailbox_options, choice_mailbox, rfc3986, rfc3987,
                 uri_characters, iri_characters, reference_structure, reference_options,
                 module_tables, sampled, rfc6570, uritemplate_test_family, uri_template, uri_template_options,
                 uri_template_expansion, host_port, choice_host_port, host_port_options,
                 choice_length_limit, host_patterns, octets, writing_options]:  # fmt: skip
        make(w)
    unused = set(DISPUTED) - w.used
    if unused:
        raise SystemExit(f"disputes for no case: {sorted(unused)}")
    if w.chosen != PUNYCODE_CHOICES:
        raise SystemExit(f"the cases resting on the Punycode choices are {w.chosen}")
    disputed = [
        lc.Family(
            name, f"The cases of {name} on which the Java module and the suite differ.", cases
        )
        for name, cases in w.disputed.items()
    ]
    return w.families, disputed


# What a host's own functions take


def host_patterns(w: Writer) -> None:
    f = "host-patterns"
    cases = w.family(
        f,
        "Texts that a host's own functions take, and the grammar does not, or refuse, and it does"
        " not: digits and letters of other scripts, a sign or an underscore in a number, a line's"
        " end, letters that fold to ASCII's, lone surrogates in a host, and many marks on a letter.",
    )
    plain = {
        "ipv4": "192.0.2.15", "ipv6": "2001:db8::7:192.0.2.1", "cidr4": "10.1.0.0/16", "cidr6": "2001:db8::/32",
        "eui48": "00-00-5E-00-53-01", "eui64": "02-00-5E-10-00-00-00-01", "host": "192.0.2.15",
        "host-port": "example.com:8080", "uri-reference": "a1://u@h4:80/%41?q#f", "iri-reference": "a1://u@h4:80/%41?q#f",
        "uri-template": "%41{+v1:23}", "mailbox": "a1@b2.example", "punycode": "egbpdaj6bu4bxfgehfvwxn",
        "host-name": "a1.example",
    }  # fmt: skip
    # An Arabic, a fullwidth and a superscript digit in the place of each digit.
    for fmt, text in plain.items():
        for i, c in enumerate(text):
            if c.isdigit():
                for d in "\u0661\uff11\u00b9":
                    w.read(cases, f, "digit", fmt, text[:i] + d + text[i + 1 :])
    for fmt, text in [("ipv6", "\uff21::1"), ("eui48", "00-00-5\uff25-00-53-01"), ("uri-reference", "%4\uff21"),
                      ("iri-reference", "%4\uff21"), ("uri-template", "%4\uff21"), ("uri-template", "{%4\uff21}")]:  # fmt: skip
        w.read(cases, f, "digit", fmt, text)
    # What a reading of a number takes beside its digits.
    for n in ["+1", "-1", " 1", "1 ", "1_0", "0x1", "1e1"]:
        for fmt, text in [("ipv4", f"10.{n}.0.1"), ("ipv6", f"2001:{n}::"), ("cidr4", f"10.0.0.0/{n}"), ("cidr6", f"::/{n}"),
                          ("host-port", f"example.com:{n}"), ("uri-reference", f"//h:{n}"), ("uri-template", f"{{v:{n}}}")]:  # fmt: skip
            w.read(cases, f, "number", fmt, text)
    for n in ["+1", "-1", " 1", "1 ", "1_", "0x"]:
        w.read(cases, f, "number", "eui48", f"00-{n}-5E-00-53-01")
        w.read(cases, f, "number", "uri-reference", f"%{n}")
        w.read(cases, f, "number", "uri-template", f"%{n}")
    # The forms of inet_aton, of an IPv4 address and of a host.
    for text in [
        "127.1",
        "127.0.1",
        "2130706433",
        "0177.0.0.1",
        "0x7f.0.0.1",
        "0x7f000001",
        "127.0.0.1.",
    ]:
        w.read(cases, f, "aton", "ipv4", text)
        w.read(cases, f, "aton", "host", text)
    for fmt, text in plain.items():
        for t in (text + "\n", text + "\r\n", "\n" + text, text + "\x00"):
            w.read(cases, f, "line-end", fmt, t)
    # A long s, a Kelvin sign and a dotted I, each an ASCII letter to a fold that goes beyond ASCII.
    for c in "\u017f\u212a\u0130":
        for fmt, text in [("host-name", f"{c}.example"), ("host", f"a{c}"), ("host-port", f"{c}:80"),
                          ("uri-reference", f"{c}:a"), ("iri-reference", f"{c}:a"), ("iri-reference", f"a{c}://h"),
                          ("uri-template", f"{{{c}}}"), ("mailbox", f"{c}@b"), ("mailbox", f"a@{c}"),
                          ("punycode", f"a-{c}")]:  # fmt: skip
            w.read(cases, f, "folded", fmt, text)
    for schemes, text in [(["\u017f"], "s:a"), (["\u212a"], "k:a"), (["k"], "K:a"), (["K"], "k:a"), (["http", "HTTP"], "http:a"),
                          (["http", "HTTP", "http"], "https:a")]:  # fmt: skip
        w.read(cases, f, "schemes", "uri-reference", text, {"schemes": schemes})
        w.read(cases, f, "schemes", "iri-reference", text, {"schemes": schemes})
    for fmt, network, text in [("ipv4", "10.0.0.0/8", "10.1.1.1"), ("ipv6", "::ffff:10.0.0.0/104", "::ffff:10.1.1.1"),
                               ("ipv6", "::/0", "::ffff:10.1.1.1"), ("ipv6", "::ffff:0:0/96", "::10.1.1.1")]:  # fmt: skip
        w.read(cases, f, "within", fmt, text, {"within": [network]})
        w.read(cases, f, "within", fmt, text, {"within": [network, network]})
        w.read(cases, f, "within", fmt, text, {"excluding": [network, network]})
    for text in ["\ud800", "a\ud800", "\udc00a", "a.\udfff", "\u00e9\udbff", "-\ud800", "\ud800-", "ab--\ud800",
                 "xn--a\ud800"]:  # fmt: skip
        w.read(cases, f, "surrogate", "host-name", text + ".example")
        w.read(cases, f, "surrogate", "host", text)
        w.read(cases, f, "surrogate", "host-port", text + ":80")
    # UAX #15's Stream-Safe form has 30 marks at most in a row, and NFC any number.
    for base in "x\u0915":
        for n in (29, 30, 31, 32, 52, 55, 56):
            w.read(cases, f, "marks", "host-name", base + "\u0301" * n + ".example")
        w.read(cases, f, "marks", "host-name", base + "\u0301" * 31 + "\u0323.example")
        w.read(
            cases,
            f,
            "marks",
            "host-name",
            "xn--" + names.punycode_encode([ord(base)] + [0x301] * 31) + ".example",
        )
    # Cherokee, whose capitals are what a case fold gives, where every other script's is a small letter.
    for text in ["\u13a0\u13a1.example", "\u10a0.example", "\u10d0.example"]:
        w.read(cases, f, "cherokee", "host-name", text)


def octets(w: Writer) -> None:
    f = "octets"
    cases = w.family(
        f,
        "Octets that are no UTF-8, read where a text's octets are: each maximal subpart of an"
        " ill-formed sequence is refused where a lone surrogate would be, the index counting octets.",
    )
    # An octet no character holds, one that only continues a character, one that begins a character
    # and is not continued, an overlong form, a surrogate, a value beyond U+10FFFF and a character cut.
    stray = [
        b"\xff",
        b"\x80",
        b"\xc3",
        b"\xc0\xaf",
        b"\xed\xa0\x80",
        b"\xf4\x90\x80\x80",
        b"\xe2\x82",
    ]
    places = {
        "ipv4": [("192.0", ".2.1"), ("", "192.0.2.1"), ("192.0.2.1", "")], "ipv6": [("2001:", "::1"), ("::1", "")],
        "cidr4": [("10.0.0", ".0/8"), ("10.0.0.0/", "8"), ("10.0.0.0/8", "")], "cidr6": [("2001", "::/32"), ("::/", "")],
        "eui48": [("00-00-5E-00-53-0", ""), ("00", "00-5E-00-53-01")], "eui64": [("02-00-5E-10-00-00-00-0", "")],
        "host-name": [("a", ".example"), ("", "a"), ("\u00e9.b", ""), ("ab--", ""), ("-", "a"), ("xn--a", ""),
                      ("\u4e2d\u6587", "")],
        "host": [("a", ".example"), ("[::1", "]"), ("1.2.3.4", "")],
        "host-port": [("\u00e9", ":80"), ("a:8", "0"), ("[::1]", ":80")],
        "mailbox": [("a", "@b.example"), ("a@b", ".example"), ("a@b.example", "")],
        "uri-reference": [("s://h/", "?q#f"), ("\u00e9", ""), ("%4", "1"), ("#", "")],
        "iri-reference": [("s://h/", "?q#f"), ("\u00e9", ""), ("%4", "1"), ("#\U00020000", ""), ("//\u00e9", ":1"), ("?", "\u00e9")],
    }  # fmt: skip
    for fmt, around in places.items():
        for before, after in around:
            for bad in stray:
                w.read_octets(cases, f, fmt, fmt, before.encode() + bad + after.encode())
    for opts in [
        {"allow_internationalized": True},
        {"allow_dot_atom_domain": True, "allow_internationalized": True},
    ]:
        for before, after in [("\u00e9", "@b.example"), ("a@\u00e9", ".example")]:
            for bad in stray:
                w.read_octets(
                    cases, f, "mailbox", "mailbox", before.encode() + bad + after.encode(), opts
                )
    # Each such octet is a character of the 59 that a label beyond ASCII may hold.
    for n in (59, 60):
        w.read_octets(cases, f, "label", "host-name", b"\x80" * n)
        w.read_octets(
            cases, f, "label", "host-name", ("\u00e9" * (n - 3)).encode() + b"\xed\xa0\x80"
        )
    # An octet of no character is a character of its own to NFC, whatever octet it is: a mark after
    # it is judged for itself. A lead octet of F0 to F7 is the one that a normalizer may take for the
    # first of four, and pass the mark after it.
    for lead in [0x80, 0xC2, 0xE0, 0xEF, *range(0xF0, 0xF8), 0xF8, 0xFF]:
        for fmt in ("host-name", "host"):
            w.read_octets(cases, f, f"{fmt}.nfc", fmt, b"de" + bytes([lead]) + "\u0340".encode())
    octets_in_place(w, cases)
    octets_in_labels(w, cases)
    # An octet that begins a character, and one that may not come second after it.
    for bad in lead_faults():
        w.read_octets(cases, f, "host-name.lead", "host-name", b"a" + bad)
        w.read_octets(cases, f, "iri-reference.lead", "iri-reference", b"a" + bad)
        international = {"allow_internationalized": True}
        w.read_octets(cases, f, "mailbox.lead", "mailbox", b"a" + bad + b"@b", international)
    # The reserved hyphens (RFC 5891 section 5.4, `--` at the third and fourth characters) are found by
    # characters, a maximal subpart of ill-formed octets being one: `E2 82` is the first character
    # of the first text, so its hyphens are the second and third and are no reserved ones; it is the
    # second character of the second, whose hyphens are the third and fourth.
    for bad in ("e2822d2dc3a9e0a080", "bfe2822d2dbfeda080"):
        w.read_octets(cases, f, "host-name.subpart", "host-name", bytes.fromhex(bad))


def octets_in_place(w: Writer, cases: list[dict]) -> None:
    """An octet that continues nothing before each octet of a text of each format and at its end, and
    beside a whole character beyond ASCII, whose octets an index counts."""
    f = "octets"
    texts = {
        "ipv4": "192.0.2.7", "ipv6": "1::a:1.2.3.4", "cidr4": "10.0.0.0/9", "cidr6": "a::/16",
        "cidr4-network": "10.0.0.0/8", "cidr6-network": "a::/16", "eui48": "00-00-5E-00-53-01",
        "eui64": "02-00-5E-10-00-00-00-01", "host-name": "b\u00fc.ex-a.de", "host": "b\u00fc.ex-a.de",
        "host-port": "b\u00fc.de:80", "mailbox": "a.b@ex-a.de", "uri-reference": "s://u@h:8/p%41?q#f",
        "iri-reference": "s://u@h:8/\u00e9%41?\ue000#\U0001f600",
    }  # fmt: skip
    wholes = [c.encode() for c in ("\u00e9", "\U0001f600")]
    # A text's octets one at a time, the stray one in front of each and last.
    for fmt, text in texts.items():
        t = text.encode()
        for at in range(len(t) + 1):
            w.read_octets(cases, f, f"{fmt}.added", fmt, t[:at] + b"\xbf" + t[at:])
        for bad in (b"\x80", b"\xbf" * 4, b"\xc3\xc3"):
            w.read_octets(cases, f, f"{fmt}.alone", fmt, bad)
        for bad in (b"\xc3", b"\xff", b"\xe2\x82", b"\xf0\x9f\x98"):
            w.read_octets(cases, f, f"{fmt}.end", fmt, t + bad)
        for whole in wholes:
            for octets in (whole + b"\xbf" + t, b"\xbf" + whole + t, t + whole + b"\xbf", t + b"\xbf" + whole,
                           t[:1] + whole + b"\xff" + t[1:]):  # fmt: skip
                w.read_octets(cases, f, f"{fmt}.whole", fmt, octets)
    # The bracketed and the bare address, a port beside an octet of none, and no text but one.
    for fmt in ("host", "host-port"):
        for octets in (b"[::1]\xbf", b"[\xbf::1]", b"\xbf[::1]", b"[::1\xbf", b"[\xbf]", b"::1\xbf", b"1.2.3.4\xbf",
                       b"1.2.3\xbf", b"a%\xbf", b"\xbf%", b"\xbf.", b"\xbf..a", b".\xbf", b"_\xbf", b"\xbf_", b"-\xbf",
                       b"\xbf-", b"xn--\xbf", b"a:\xbf", b":\xbf", b"a:80\xbf", b"a:99999\xbf", b"a\xbf:x"):  # fmt: skip
            w.read_octets(cases, f, f"{fmt}.order", fmt, octets)
    international = {"allow_internationalized": True}
    dot_atom = {"allow_dot_atom_domain": True}
    for options in (None, international, dot_atom, {**dot_atom, **international}):
        for octets in (b"\xbf@a", b"@\xbf", b"a@\xbf", b"a\xbf", b"a@b@\xbf", b"a@b\xbf@", b"a..\xbf@b", b"a.\xbf@b",
                       b"a@-\xbf", b"a" * 64 + b"\xbf@b", b"a" * 65 + b"@\xbf", b"\xbf" * 65 + b"@a",
                       "\u00e9@\u00e9".encode() + b"\xbf", "\u00e9".encode() * 32 + b"\xbf@b"):  # fmt: skip
            w.read_octets(cases, f, "mailbox.order", "mailbox", octets, options)
    for fmt in ("uri-reference", "iri-reference"):
        for octets in (b"s:\xbf", b"\xbf:", b"//\xbf", b"//h:\xbf", b"//h:8\xbf", b"//[::1\xbf]", b"//[::1]\xbf", b"//[v1.\xbf]",
                       b"//[\xbf", b"/%\xbf", b"/%4\xbf", b"/%4\xbf%", b"/%\xbf%", b"/<\xbf", b"/\xbf<", b"?\xbf", b"#\xbf",
                       b"#a#\xbf", "/\u00e9?\u00e9#\u00e9".encode() + b"\xbf"):  # fmt: skip
            w.read_octets(cases, f, f"{fmt}.order", fmt, octets)
    # The text is judged before an option of its value.
    for fmt, octets, options in [
        ("ipv4", b"192.0.2.1\xbf", {"within": ["10.0.0.0/8"]}), ("ipv6", b"::1\xbf", {"excluding": ["::/0"]}),
        ("cidr4-network", b"10.0.0.1/8\xbf", {"min_prefix": 9}), ("cidr6-network", b"a::1/16\xbf", {"max_prefix": 8}),
        ("host-name", "\u00fc".encode() + b"\xbf", {"refuse_idn": True}),
        ("uri-reference", b"a\xbf", {"refuse_relative": True}), ("iri-reference", b"s:a#\xbf", {"refuse_fragment": True}),
        ("host-port", b"a:80\xbf", {"max_port": 1}), ("host-port", b"a\xbf", {"refuse_no_port": True}),
    ]:  # fmt: skip
        w.read_octets(cases, f, f"{fmt}.options", fmt, octets, options)
    # A label beyond ASCII by an ill-formed octet alone, which is a character, under refuse_idn and
    # under no option.
    for options in [{"refuse_idn": True}, None]:
        w.read_octets(cases, f, "host-name.options", "host-name", b"a\xbf.b", options)


def octets_in_labels(w: Writer, cases: list[dict]) -> None:
    """Labels about the 59 characters that one beyond ASCII may hold, and the 63 of any: an octet of
    no character counts as one wherever it stands, and a whole character as one, of any size."""
    f = "octets"
    e_acute, grinning = "\u00e9".encode(), "\U0001f600".encode()
    labels = []
    for n in (59, 60):
        labels += [b"a" * (n - 1) + b"\xbf", b"\xbf" + b"a" * (n - 1), b"a" * 30 + b"\xbf" + b"a" * (n - 31),
                   b"a" * (n - 1) + b"\xff", b"a" * (n - 1) + b"\xc3", b"a" * (n - 2) + b"\xe2\x82",
                   b"a" * (n - 3) + b"\xf0\x9f\x98", b"a" * (n - 4) + b"\xf4\x90\x80\x80", b"a" * (n - 2) + e_acute + b"\xbf",
                   b"a" * (n - 2) + grinning + b"\xbf", e_acute * (n - 1) + b"\xbf", grinning * (n - 1) + b"\xbf",
                   b"\xff" * n, b"xn--" + b"a" * (n - 5) + b"\xbf"]  # fmt: skip
    labels += [b"a" * n + b"\xbf" for n in (61, 62, 63, 64)] + [
        b"a" * 63 + b".\xbf",
        b"a" * 64 + b".\xbf",
    ]
    for label in labels:
        w.read_octets(cases, f, "labels", "host-name", label)
        w.read_octets(cases, f, "labels", "host-name", "\u00fc.".encode() + label + b".de")
        w.read_octets(cases, f, "labels", "host-port", label + b":80")
        w.read_octets(
            cases, f, "labels", "mailbox", b"a@" + label, {"allow_internationalized": True}
        )
    # A name past 253 octets is refused for that after its labels, so never where one holds an octet
    # of no character.
    for count in (249, 250, 251, 252, 253, 260):
        name = (b"a" * 49 + b".") * (count // 50)
        name += b"a" * (count - len(name))
        w.read_octets(cases, f, "name", "host-name", name + b"\xbf")
        w.read_octets(cases, f, "name", "host-name", b"\xbf." + name)


# Addresses


def ipv4(w: Writer) -> None:
    f = "ipv4"
    cases = w.family(
        f,
        "IPv4 addresses (RFC 3986 section 3.2.2's IPv4address): each dec-octet's"
        " bounds, leading zeros, octet counts and every character in each place.",
    )
    for text in ["192.0.2.16", "0.0.0.0", "255.255.255.255", "127.0.0.1", "198.51.100.7", "203.0.113.255",
                 "10.0.0.1", "1.2.3.4"]:  # fmt: skip
        w.read(cases, f, "rfc", "ipv4", text)
    octets = ["0", "9", "10", "99", "100", "199", "200", "249", "250", "255", "256", "260", "300", "999",
              "1000", "2550", "00", "01", "001", "010", "0255", "", "a", "-1", "+1", " 1", "1 ", "0x1", "1e1",
              "\uff11", "\u0661", "\U0001d7cf"]  # fmt: skip
    for place in range(4):
        for octet in octets:
            parts = ["192", "0", "2", "1"]
            parts[place] = octet
            w.read(cases, f, f"octet{place}", "ipv4", ".".join(parts))
    for text in ["", ".", "1", "1.", "1.2", "1.2.3", "1.2.3.", "1.2.3.4.", "1.2.3.4.5", "1..2.3", ".1.2.3",
                 "1.2.3.4/32", "1.2.3.4:80", "1,2,3,4", "1.2.3.4 ", " 1.2.3.4", "01.02.03.04", "0.0.0.00",
                 "4294967295", "0x7f.0.0.1", "0177.0.0.1", "127.1", "1.2.3.4\n", "1\u30022.3.4",
                 "1.2.3.\U0001f600", "\U0001f600.1.2.3", "1.2.\u00e9.4"]:  # fmt: skip
        w.read(cases, f, "count", "ipv4", text)
    for c in MARKS + [chr(c) for c in BEYOND_ASCII]:
        if c.isdigit() and c.isascii():
            continue
        w.read(cases, f, "character", "ipv4", "19" + c + "2.0.2.1")


def ipv6(w: Writer) -> None:
    f = "ipv6"
    cases = w.family(
        f,
        "IPv6 addresses (RFC 4291 section 2.2): its own examples, RFC 5952's spellings of"
        " one address, groups and compression in every place, and embedded IPv4.",
    )
    for text in ["ABCD:EF01:2345:6789:ABCD:EF01:2345:6789", "2001:DB8:0:0:8:800:200C:417A",
                 "2001:DB8::8:800:200C:417A", "FF01:0:0:0:0:0:0:101", "FF01::101", "0:0:0:0:0:0:0:1", "::1",
                 "0:0:0:0:0:0:0:0", "::", "0:0:0:0:0:0:13.1.68.3", "0:0:0:0:0:FFFF:129.144.52.38", "::13.1.68.3",
                 "::FFFF:129.144.52.38"]:  # fmt: skip
        w.read(cases, f, "rfc4291", "ipv6", text)
    for text in ["2001:db8:0:0:1:0:0:1", "2001:0db8:0:0:1:0:0:1", "2001:db8::1:0:0:1", "2001:db8::0:1:0:0:1",
                 "2001:0db8::1:0:0:1", "2001:db8:0:0:1::1", "2001:db8:0000:0:1::1", "2001:DB8:0:0:1::1",
                 "2001:db8:aaaa:bbbb:cccc:dddd:eeee:0001", "2001:db8:aaaa:bbbb:cccc:dddd:eeee:001",
                 "2001:db8:aaaa:bbbb:cccc:dddd:eeee:01", "2001:db8:aaaa:bbbb:cccc:dddd:eeee:1",
                 "2001:db8:aaaa:bbbb:cccc:dddd::1", "2001:db8:aaaa:bbbb:cccc:dddd:0:1", "2001:db8:0:0:0::1",
                 "2001:db8:0:0::1", "2001:db8:0::1", "2001:db8::1", "2001:db8::aaaa:0:0:1", "2001:db8:0:0:aaaa::1",
                 "2001:db8::0:1", "2001:db8:0:1:1:1:1:1", "2001:0:0:1:0:0:0:1", "2001:db8:0:0:1:0:0:1",
                 "2001:DB8::1", "2001:db8::1", "::ffff:192.0.2.1", "0:0:0:0:0:ffff:192.0.2.1"]:  # fmt: skip
        w.read(cases, f, "rfc5952", "ipv6", text)
    groups = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
    for n in range(1, 10):
        w.read(cases, f, "count", "ipv6", ":".join(groups[:n]))
        for at in range(n + 1):
            w.read(
                cases,
                f,
                "compressed",
                "ipv6",
                ":".join(groups[:at]) + "::" + ":".join(groups[at:n]),
            )
    for text in [":", ":::", "::::", "1:::2", ":1:2:3:4:5:6:7:8", "1:2:3:4:5:6:7:8:", ":1::", "::1:", "1::2::3",
                 "::1::", "1:2:3:4:5:6:7::8", "1::2:3:4:5:6:7:8", "12345::", "::12345", "1:22:333:4444:55555::",
                 "0:0:0:0:0:0:0:0:0", "::0:0:0:0:0:0:0", "::0:0:0:0:0:0:0:0", "fe80::1%eth0", "fe80::1%25eth0",
                 "[::1]", "::1/128", "g::", "::g", "1:2:3:4:5:6:7:g", "1.2.3.4", "::1.2.3.4", "::1.2.3",
                 "::1.2.3.4.5", "::01.2.3.4", "::1.02.3.4", "::256.2.3.4", "::1.2.3.256", "::a.2.3.4",
                 "::1.2.3.a", "1:2:3:4:5:6:1.2.3.4", "1:2:3:4:5:6:7:1.2.3.4", "1:2:3:4:5:1.2.3.4",
                 "1::5:6:1.2.3.4", "1:2:3:4:5::1.2.3.4", "1:2:3:4:5:6::1.2.3.4", "::1.2.3.4:1", "::1.2.3.4::",
                 "::ffff:1.2.3.4", "::FFFF:1.2.3.4", "::ffff:0:1.2.3.4", "64:ff9b::192.0.2.33", "1.2.3.4::",
                 "::12345.1.1.1", "::1234.1.1.1", "::0.0.0.0", "::255.255.255.255", "ABCD::", "abcd::", "AbCd::",
                 "0000:0000:0000:0000:0000:0000:0000:0000", "00000::", "::\uff11", "\u00e9::", "::\U0001f600",
                 "1:\U0001f600::", " ::1", "::1 ", "::-1", "::+1"]:  # fmt: skip
        w.read(cases, f, "shape", "ipv6", text)
    # The cases that a review added, after the others, so that the id of each stays.
    for text in [
        "::01c.2.30.4",
        "::300a.1.1.1",
        "::01D.2.3.",
        "::00a.",
        "::256E.2.3.4",
        "::256c.2.3.4",
        "::01A2.3.4",
    ]:
        w.read(cases, f, "shape", "ipv6", text)
    for c in MARKS + ["g", "G", "x"] + [chr(c) for c in BEYOND_ASCII]:
        if c in "0123456789abcdefABCDEF":
            continue
        w.read(cases, f, "character", "ipv6", "2001:d" + c + "b8::1")


def ipv6_written(w: Writer) -> None:
    f = "ipv6-written"
    cases = w.family(
        f,
        "IPv6 addresses written in RFC 5952 section 4's text: the longest run of zero"
        " groups compressed, the first of two as long, one zero group never, lower case.",
    )
    for mask in range(0, 256, 3):
        # Each group zero or not, by the bits of mask, its value the place's.
        octets = b"".join(
            (0 if mask >> (7 - i) & 1 else 0x1000 * (i + 1) + 0xA).to_bytes(2, "big")
            for i in range(8)
        )
        w.write_value(cases, f, "zeros", "ipv6", octets)
    for octets in [bytes(16), bytes(15) + b"\x01", b"\xff" * 16, bytes.fromhex("20010db8000000000001000000000001"),
                   bytes.fromhex("00000000000000000000ffffc0000201"), bytes.fromhex("0000000000000000000000000000ffff"),
                   bytes.fromhex("000000000000000000000001c0000201"), bytes.fromhex("00000000000000000000fffec0000201")]:  # fmt: skip
        w.write_value(cases, f, "special", "ipv6", octets)
    for octets in [bytes(4), b"\xff" * 4, bytes([192, 0, 2, 1]), bytes([10, 0, 0, 255])]:
        w.write_value(cases, f, "ipv4", "ipv4", octets)


def choice_ipv6_mixed(w: Writer) -> None:
    f = "choice-ipv6-mixed"
    cases = w.family(
        f,
        "IPv6 addresses with an IPv4 address in their last 32 bits, written in mixed"
        " notation only under the IPv4-mapped prefix ::ffff:0:0/96.",
    )
    for text in ["::ffff:0:192.0.2.1", "::192.0.2.1", "64:ff9b::192.0.2.33", "::ffff:0:0:0", "::0.0.0.2",
                 "2001:db8::192.0.2.1", "::fffe:192.0.2.1"]:  # fmt: skip
        w.read(cases, f, "read", "ipv6", text)
    for hexed in [
        "0000000000000000ffff0000c0000201",
        "000000000000000000000000c0000201",
        "0064ff9b0000000000000000c0000221",
    ]:
        w.write_value(cases, f, "value", "ipv6", bytes.fromhex(hexed))


# An IPv6 network of no zero group holds a `:` and no `::`, as written and in its canonical text:
# given to an IPv4 format, it is of the other family as `2001:db8::/32` is, and a family told by a
# `::` takes it for IPv4's. Given to an IPv6 format, it is of the family, and judges as any other.
FULL6 = "2001:db8:1:2:3:4:5:6/128"
# A network of no zero group wider than one address, and of no host bits: its last group's top bit.
WIDE6 = "2001:db8:1:2:3:4:5:8000/113"
# An IPv6 network holding a dotted quad (RFC 4291 section 2.2) that does not start with `:`, under
# RFC 6052's well-known prefix, and one under the IPv4-mapped prefix: each holds an `IPv4address`
# and a `:`, and is IPv6's.
DOTTED6 = "64:ff9b::1.2.3.0/120"
MAPPED6 = "::ffff:10.0.0.0/104"


def written_in_full(fmt: str) -> list[dict]:
    """The options of an IPv4 format that name an IPv6 network of no `::`, one in each list."""
    return [{"within": [FULL6]}, {"excluding": [FULL6]}] if fmt in ("ipv4", "cidr4") else []


def dotted(fmt: str) -> list[dict]:
    """The options of an IPv4 format that name an IPv6 network holding a dotted quad: one not
    starting with `:` in each list, and for `ipv4` one under `::ffff:0:0/96` as well."""
    if fmt not in ("ipv4", "cidr4"):
        return []
    mapped = [{"within": [MAPPED6]}] if fmt == "ipv4" else []
    return [{"within": [DOTTED6]}, {"excluding": [DOTTED6]}, *mapped]


def beside(fmt: str) -> dict:
    """A network format's `within` of its own family beside an `excluding` of the other, each IPv6
    network of no `::`."""
    if fmt == "cidr4":
        return {"within": ["10.0.0.0/8"], "excluding": [FULL6]}
    return {"within": [WIDE6], "excluding": ["10.0.0.0/8"]}


def address_options(w: Writer) -> None:
    f = "address-options"
    cases = w.family(
        f,
        "The options within and excluding of an IPv4 and an IPv6 parser: at a network's"
        " edges and outside it, together, after a syntax refusal, and of the other family.",
    )
    v4 = ["10.0.0.0", "10.255.255.255", "9.255.255.255", "11.0.0.0", "10.1.2.3", "192.0.2.1", "0.0.0.0",
          "255.255.255.255", "10.255.0.0", "10.255.255.0"]  # fmt: skip
    for opts in [{"within": ["10.0.0.0/8"]}, {"excluding": ["10.0.0.0/8"]}, {"within": ["10.0.0.0/8"], "excluding": ["10.255.0.0/16"]},
                 {"within": ["0.0.0.0/0"]}, {"excluding": ["0.0.0.0/0"]}, {"within": ["10.1.2.3/32"]},
                 {"within": ["10.1.2.0/8"]}, {"within": ["192.0.2.0/24"], "excluding": ["10.0.0.0/8"]}]:  # fmt: skip
        for text in v4:
            w.read(cases, f, "ipv4", "ipv4", text, opts)
    v6 = ["2001:db8::", "2001:db8:ffff:ffff:ffff:ffff:ffff:ffff", "2001:db7:ffff:ffff:ffff:ffff:ffff:ffff",
          "2001:db9::", "::1", "fe80::1", "::ffff:10.0.0.1", "2001:db8:1::1"]  # fmt: skip
    for opts in [{"within": ["2001:db8::/32"]}, {"excluding": ["2001:db8::/32"]},
                 {"within": ["2001:db8::/32", "fe80::/10"]}, {"within": ["2001:db8::/32"], "excluding": ["2001:db8:1::/48"]},
                 {"within": ["::/0"]}, {"excluding": ["::1/128"]}, {"within": ["::ffff:0:0/96"]}]:  # fmt: skip
        for text in v6:
            w.read(cases, f, "ipv6", "ipv6", text, opts)
    for opts in [{"within": [FULL6]}, {"excluding": [FULL6]}]:
        for text in ["2001:db8:1:2:3:4:5:6", "2001:db8:1:2:3:4:5:7"]:
            w.read(cases, f, "ipv6", "ipv6", text, opts)
    for text in ["64:ff9b::1.2.3.4", "64:ff9b::1.2.4.4"]:
        w.read(cases, f, "ipv6", "ipv6", text, {"within": [DOTTED6]})
    for fmt, text in [("ipv4", "10.0.0.256"), ("ipv4", ""), ("ipv6", "2001:db8:::1"), ("ipv6", "fe80::1%1")]:  # fmt: skip
        net = "10.0.0.0/8" if fmt == "ipv4" else "2001:db8::/32"
        for name in ("within", "excluding"):
            w.read(cases, f, f"{fmt}.syntax-first", fmt, text, {name: [net]})
    for fmt, other in [("ipv4", "2001:db8::/32"), ("ipv6", "10.0.0.0/8")]:
        mine = "10.0.0.0/8" if fmt == "ipv4" else "2001:db8::/32"
        for opts in [{"within": [other]}, {"excluding": [other]}, {"within": [mine, other]},
                     {"within": [mine], "excluding": [other]}, *written_in_full(fmt), *dotted(fmt)]:  # fmt: skip
            w.refuse_options(cases, f, f"{fmt}.refused", fmt, opts)
    for fmt, mine, texts in [("ipv4", "10.0.0.0/8", ["10.0.0.1", "192.0.2.1"]), ("ipv6", "2001:db8::/32", ["2001:db8::1", "::1"])]:  # fmt: skip
        for opts in [{"within": []}, {"within": [], "excluding": [mine]}]:
            w.refuse_options(cases, f, f"{fmt}.empty", fmt, opts)
        for opts in [{"excluding": []}, {"within": [mine], "excluding": []}]:
            for text in texts:
                w.read(cases, f, f"{fmt}.empty", fmt, text, opts)


def cidr(w: Writer) -> None:
    f = "cidr"
    cases = w.family(
        f,
        "CIDR networks (RFC 4632, RFC 4291 section 2.3), their host bits unjudged: the"
        " RFCs' own, every prefix length, and each fault in the order judged.",
    )
    for text in ["172.16.0.0/16", "192.168.99.0/24", "0.0.0.0/0", "128.0.0.0/1", "192.0.0.0/2", "192.168.0.0/16",
                 "192.168.65.0/24", "172.25.0.0/16", "10.2.0.0/16", "10.0.0.0/8", "10.24.0.0/13", "10.24.0.0/21",
                 "10.24.16.0/20", "10.24.8.0/22", "10.24.12.0/22", "10.24.32.0/23", "10.32.0.0/20", "10.24.12.0/20"]:  # fmt: skip
        w.read(cases, f, "rfc4632", "cidr4", text)
    for text in ["2001:0DB8:0000:CD30:0000:0000:0000:0000/60", "2001:0DB8::CD30:0:0:0:0/60", "2001:0DB8:0:CD30::/60",
                 "2001:0DB8:0:CD3/60", "2001:0DB8::CD30/60", "2001:0DB8::CD3/60", "2001:0DB8:0:CD30:123:4567:89AB:CDEF/60",
                 "2001:0DB8:0:CD30::/64"]:  # fmt: skip
        w.read(cases, f, "rfc4291", "cidr6", text)
    for n in range(34):
        w.read(cases, f, "length4", "cidr4", f"192.0.2.0/{n}")
    for n in [0, 1, 7, 8, 9, 63, 64, 65, 127, 128, 129, 200, 999]:
        w.read(cases, f, "length6", "cidr6", f"2001:db8::/{n}")
    for fmt, addr in [("cidr4", "192.0.2.0"), ("cidr6", "2001:db8::")]:
        for prefix in ["", "00", "01", "024", "0024", "1000", "+8", "-8", " 8", "8 ", "8a", "a", "\uff18", "8/8",
                       "/8", "8.0", "0x8", "\u0668", "8\U0001f600"]:  # fmt: skip
            w.read(cases, f, f"{fmt}.prefix", fmt, f"{addr}/{prefix}")
        for text in [addr, "", "/", "//8", addr + "//8", "/8", addr + "/8/", addr + "\\8", addr + " /8",
                     "\U0001f600/8", "\U0001f600/" + ("33" if fmt == "cidr4" else "129"), "\u00e9" + addr + "/8"]:  # fmt: skip
            w.read(cases, f, f"{fmt}.slash", fmt, text)
    for text in ["192.0.2/24", "192.0.2.0.0/24", "192.0.2.256/24", "192.0.02.0/24", "192.0.2.256/33",
                 "192.0.2.256/024", "192.0.2.256/8/8", "1.2.3.4/32", "1.2.3.4/0", "255.255.255.255/32",
                 "255.255.255.255/31", "10.0.0.1/8"]:  # fmt: skip
        w.read(cases, f, "address4", "cidr4", text)
    for text in ["2001:db8:::/32", "2001:db8::g/32", "2001:db8::/1290", "1:2:3:4:5:6:7:8:9/64", "::/0",
                 "::1/128", "::1/127", "::ffff:192.0.2.0/120", "::ffff:192.0.2.0/96", "fe80::1%eth0/64",
                 "[2001:db8::]/32", "2001:DB8::/32"]:  # fmt: skip
        w.read(cases, f, "address6", "cidr6", text)


def cidr_written(w: Writer) -> None:
    f = "cidr-written"
    cases = w.family(
        f,
        "Networks written: the address as its format writes it, a slash, and the"
        " prefix length in decimal, host bits as given.",
    )
    for octets, n in [(bytes(4), 0), (bytes([192, 0, 2, 0]), 24), (bytes([192, 0, 2, 1]), 24), (b"\xff" * 4, 32),
                      (bytes([10, 0, 0, 0]), 8)]:  # fmt: skip
        w.write_value(cases, f, "v4", "cidr4", (octets, n))
    for hexed, n in [("00" * 16, 0), ("20010db8" + "00" * 12, 32), ("20010db8" + "00" * 11 + "01", 32),
                     ("00" * 10 + "ffff" + "c0000200", 120), ("ff" * 16, 128), ("20010db8000000010000000000000000", 48)]:  # fmt: skip
        w.write_value(cases, f, "v6", "cidr6", (bytes.fromhex(hexed), n))


def cidr_options(w: Writer) -> None:
    f = "cidr-options"
    cases = w.family(
        f,
        "A network parser's rule of zero host bits and its options, min_prefix, max_prefix,"
        " within and excluding, at their bounds, together and in the order judged, and refused.",
    )
    texts4 = ["10.0.0.0/8", "10.0.0.0/7", "10.0.0.0/9", "10.0.0.1/8", "10.255.0.0/16", "0.0.0.0/0", "11.0.0.0/8",
              "192.0.2.128/25"]  # fmt: skip
    # None is the network's own read beside the parser's, which judges no host bits.
    for opts in [{}, None, {"min_prefix": 8}, {"max_prefix": 16}, {"min_prefix": 8, "max_prefix": 8},
                 {"min_prefix": 0, "max_prefix": 32}, {"within": ["10.0.0.0/8"]}, {"excluding": ["10.0.0.0/8"]},
                 {"excluding": ["10.255.0.0/16"]},
                 {"within": ["10.0.0.0/8", "192.0.2.0/24"], "excluding": ["10.255.0.0/16"]},
                 {"min_prefix": 9, "within": ["11.0.0.0/8"]}, {"max_prefix": 7, "excluding": ["10.0.0.0/8"]}]:  # fmt: skip
        for text in texts4:
            w.read(cases, f, "v4", "cidr4" if opts is None else "cidr4-network", text, opts)
    texts6 = ["2001:db8::/32", "2001:db8::/31", "2001:db8::/33", "2001:db8:1::/48", "2001:db8::1/32", "::/0",
              "2001:db8::1/128", "fe80::/10"]  # fmt: skip
    for opts in [{}, {"min_prefix": 32, "max_prefix": 48}, {"within": ["2001:db8::/32"]},
                 {"excluding": ["2001:db8:1::/48"]}, {"min_prefix": 128}]:  # fmt: skip
        for text in texts6:
            w.read(cases, f, "v6", "cidr6-network", text, opts)
    for opts in [{"within": [WIDE6]}, {"excluding": [WIDE6]}]:
        for text in ["2001:db8:1:2:3:4:5:8000/120", "2001:db8:1:2:3:4:5:4/126"]:
            w.read(cases, f, "v6", "cidr6-network", text, opts)
    for fmt, text in [("cidr4", "10.0.0.0/33"), ("cidr4", "10.0.0/8"), ("cidr6", "2001:db8::/129")]:
        w.read(cases, f, "syntax-first", f"{fmt}-network", text, {"min_prefix": 0})
    for fmt, width, mine, other in [
        ("cidr4", 32, "10.0.0.0/8", "2001:db8::/32"),
        ("cidr6", 128, "2001:db8::/32", "10.0.0.0/8"),
    ]:
        for opts in [{"min_prefix": -1}, {"max_prefix": -1}, {"min_prefix": width + 1}, {"max_prefix": width + 1},
                     {"min_prefix": 9, "max_prefix": 8}, {"min_prefix": 9007199254740991}, {"within": [other]},
                     {"excluding": [other]}, {"within": [mine, other]}, *written_in_full(fmt), *dotted(fmt),
                     beside(fmt)]:  # fmt: skip
            w.refuse_options(cases, f, f"{fmt}.refused", f"{fmt}-network", opts)
        for opts in [
            {"min_prefix": 0},
            {"max_prefix": width},
            {"min_prefix": width, "max_prefix": width},
        ]:
            w.read(cases, f, f"{fmt}.bounds", f"{fmt}-network", mine, opts)
    for fmt, mine, outside in [("cidr4", "10.0.0.0/8", "192.0.2.0/24"), ("cidr6", "2001:db8::/32", "fe80::/10")]:  # fmt: skip
        for opts in [{"within": []}, {"within": [], "min_prefix": 8}]:
            w.refuse_options(cases, f, f"{fmt}.empty", f"{fmt}-network", opts)
        for opts in [{"excluding": []}, {"within": [mine], "excluding": []}]:
            for text in [mine, outside]:
                w.read(cases, f, f"{fmt}.empty", f"{fmt}-network", text, opts)
    # Each rule and option broken with the next one after it.
    for fmt, mine, other, bits in [("cidr4", "10.0.0.0/24", "192.0.2.0/24", "10.0.0.1/24"),
                                   ("cidr6", "2001:db8::/48", "fe80::/10", "2001:db8::1/48")]:  # fmt: skip
        for text, opts in [(bits, {"min_prefix": 99 if fmt == "cidr6" else 25}), (mine, {"max_prefix": 8, "within": [other]}),
                           (mine, {"min_prefix": 99 if fmt == "cidr6" else 25, "within": [other]}),
                           (mine, {"within": [other], "excluding": [mine]}),
                           (mine, {"max_prefix": 8, "excluding": [mine]})]:  # fmt: skip
            w.read(cases, f, f"{fmt}.order", f"{fmt}-network", text, opts)


def eui(w: Writer) -> None:
    f = "eui"
    cases = w.family(
        f,
        "EUI-48 and EUI-64 addresses in RFC 9542 section 1.1's notation: its examples,"
        " every character in each place, every length, and the separators.",
    )
    for text in ["00-00-5E-00-53-00", "00-00-5E-00-53-FF", "01-00-5E-90-10-00", "01-00-5E-90-10-FF", "00-00-5E-00-00-00",
                 "01-00-5E-7F-FF-FF", "00-00-5e-00-53-00", "FF-FF-FF-FF-FF-FF", "00-00-00-00-00-00"]:  # fmt: skip
        w.read(cases, f, "rfc9542.48", "eui48", text)
    for text in ["00-00-5E-EF-10-00-00-00", "00-00-5E-EF-10-00-00-FF", "02-00-5E-10-00-00-00-01",
                 "02-00-5E-FE-F0-00-00-00", "00-00-5E-FF-FE-00-53-00", "00-00-5e-ef-10-00-00-00"]:  # fmt: skip
        w.read(cases, f, "rfc9542.64", "eui64", text)
    for fmt, good in [("eui48", "00-00-5E-00-53-01"), ("eui64", "02-00-5E-10-00-00-00-01")]:
        for n in range(len(good) + 3):
            w.read(cases, f, f"{fmt}.length", fmt, (good + "-AB")[:n])
        for at in range(17 if fmt == "eui48" else 9):
            for c in ["g", ":", "-", " ", "\u00e9", "\U0001f600"]:
                if c == good[at]:
                    continue
                w.read(cases, f, f"{fmt}.place", fmt, good[:at] + c + good[at + 1 :])
        other = "00-00-5E-00-53-01" if fmt == "eui64" else "02-00-5E-10-00-00-00-01"
        for text in [other, good.replace("-", ""), good.replace("-", "."), good + "-", good + " ", " " + good,
                     good.lower(), good + "\U0001f600"]:  # fmt: skip
            w.read(cases, f, f"{fmt}.form", fmt, text)


def choice_eui_colon(w: Writer) -> None:
    f = "choice-eui-colon"
    cases = w.family(
        f,
        "EUI-48 and EUI-64 addresses separated by colons, which RFC 9542 does not"
        " write and the library reads in the hyphen's place, one separator throughout.",
    )
    for fmt, text in [("eui48", "00:00:5E:00:53:00"), ("eui48", "00:00:5e:00:53:00"), ("eui48", "ff:ff:ff:ff:ff:ff"),
                      ("eui64", "02:00:5E:10:00:00:00:01"), ("eui64", "00:00:5e:ef:10:00:00:00"),
                      ("eui48", "00:00-5E-00-53-00"), ("eui48", "00-00:5E-00-53-00"), ("eui48", "00:00:5E:00:53-00"),
                      ("eui64", "02:00:5E:10:00:00:00-01"), ("eui64", "02-00-5E-10-00-00-00:01"),
                      ("eui48", "0a:0b:0c:0d:0e:0f"), ("eui64", "0f:0e:0d:0c:0b:0a:09:08")]:  # fmt: skip
        w.read(cases, f, fmt, fmt, text)


def eui_written(w: Writer) -> None:
    f = "eui-written"
    cases = w.family(
        f,
        "EUI-48 and EUI-64 addresses written from their octets in RFC 9542 section 1.1's"
        " form: upper-case hexadecimal, two digits an octet, separated by hyphens.",
    )
    for hexed in ["00005e005300", "0a0b0c0d0e0f", "000000000000", "ffffffffffff", "01005e7fffff", "abcdef012345"]:  # fmt: skip
        w.write_value(cases, f, "eui48", "eui48", bytes.fromhex(hexed))
    for hexed in ["00005eef10000000", "0200 5e10 0000 0001".replace(" ", ""), "0000000000000000", "ffffffffffffffff",
                  "0f0e0d0c0b0a0908"]:  # fmt: skip
        w.write_value(cases, f, "eui64", "eui64", bytes.fromhex(hexed))
    for fmt, text in [("eui48", "0a-0b-0c-0d-0e-0f"), ("eui48", "ab-cd-ef-01-23-45"), ("eui64", "0f-0e-0d-0c-0b-0a-09-08")]:  # fmt: skip
        w.read(cases, f, fmt, fmt, text)


# Host names


def host_name_ldh(w: Writer) -> None:
    f = "host-name-ldh"
    cases = w.family(
        f,
        "Host names of ASCII labels (RFC 1123 section 2.1): letters, digits and hyphens,"
        " a label's length to 63 and a name's to 253, and each character in each place.",
    )
    for text in ["example.com", "a", "a.b", "3com.example", "localhost", "x-y.example", "a1.b2.c3", "EXAMPLE.COM",
                 "Api.Example.COM", "0.example", "123.example", "a.b.c.d.e.f.g.h.i.j", "www.ietf.org", "ftp.is.co.za",
                 "a-b-c.example", "xn-a.example", "xn--.example", "a--b.example", "ab--c.example", "ab-c.example"]:  # fmt: skip
        w.read(cases, f, "name", "host-name", text)
    for n in [1, 2, 62, 63, 64, 100]:
        w.read(cases, f, "label", "host-name", "a" * n + ".example")
        w.read(cases, f, "label-last", "host-name", "example." + "a" * n)
    for total in [252, 253, 254, 255]:
        labels, left = [], total
        while left > 0:
            n = min(63, left)
            if left - n == 1:
                n -= 1
            labels.append("a" * n)
            left -= n + 1
        name = ".".join(labels)
        w.read(cases, f, "name-length", "host-name", name[:total])
    for c in PRINTABLE:
        if c.isalnum() or c == "-":
            continue
        for template in ["a{}b.example", "{}ab.example", "example.ab{}"]:
            w.read(cases, f, "character", "host-name", template.format(c))
    for text in ["", ".", "..", "a..b", ".a", "a.", "-a.example", "a-.example", "a.-b", "a.b-", "-", "a.-",
                 "ab--cd.example", "xn--.example", "1.2.3.4", "a.1", "a.1b", "a.b1", "a.b-1", "192.0.2.1",
                 "a%41.b", "a.b%", "%", "a.b.", "a.b.%", "a..b.", "a_b.example.", "a b"]:  # fmt: skip
        w.read(cases, f, "shape", "host-name", text)


# Code points whose IDNA2008 answer is the same from Unicode 6.0 to 16.0, by what they test.
PERMITTED = [0x00E9, 0x00FC, 0x00DF, 0x03C2, 0x03B1, 0x044F, 0x0627, 0x05D0, 0x4E2D, 0x3042, 0x30AB, 0x0915,
             0x0E01, 0xAC00, 0x0101, 0x00F1, 0x0161, 0x1F00, 0x20000, 0x3007, 0x06FD]  # fmt: skip
NOT_PERMITTED = [0x00C9, 0x00DC, 0x03A3, 0x0410, 0xFF41, 0xFF45, 0x3002, 0xFF0E, 0x00A0, 0x2028, 0x00AD, 0x0640,
                 0x2163, 0xFB01, 0x00BD, 0x2122, 0x1F600, 0xFDD0, 0xFFFD, 0xE000, 0x034F, 0x200B, 0x0378,
                 0x2FFFD, 0x1100, 0x302E, 0x07FA, 0x0F0B + 1, 0x20DD, 0x1D165, 0x00B7, 0x0375, 0x30FB,
                 0x200C, 0x200D, 0x2010, 0x2212, 0x00E0 - 0x20, 0x0130, 0x1E9E]  # fmt: skip


def host_name_idna(w: Writer) -> None:
    f = "host-name-idna"
    cases = w.family(
        f,
        "Internationalized host names (RFC 5890 to 5893): U-labels and A-labels, each"
        " rule of RFC 5891 section 5.4, RFC 5892's properties and contexts, and the Bidi rule.",
    )
    for text in ["b\u00fccher.example", "xn--bcher-kva.example", "XN--BCHER-KVA.Example", "Xn--Bcher-Kva.example",
                 "\u0e15\u0e31\u0e27\u0e2d\u0e22\u0e48\u0e32\u0e07.\u0e44\u0e17\u0e22", "\u0645\u062b\u0627\u0644.example",
                 "\u4f8b\u3048.\u30c6\u30b9\u30c8", "\u043f\u0440\u0438\u043c\u0435\u0440.\u0438\u0441\u043f\u044b\u0442\u0430\u043d\u0438\u0435",
                 "\u0915\u094d\u200d\u0937.example", "\u0915\u094d\u200c\u0937.example", "col\u00b7lecci\u00f3.example",
                 "\u03b1\u0375\u03b2.example", "\u05d0\u05f3\u05d1.example", "\u05d0\u05f4\u05d1.example",
                 "\u30ab\u30fb\u30ab.example", "\u30fb\u4e2d.example", "\u0645\u0661.example", "\u0645\u06f1.example",
                 "\u0628\u200c\u0628.example", "\u0627\u200c\u0628.example", "\u0628\u064e\u200c\u0628.example",
                 "a\u00b7b.example", "l\u00b7a.example", "\u00b7l.example", "\u03b1\u0375a.example", "\u0375.example",
                 "a\u05f3.example", "a\u30fbb.example", "\u0645\u0661\u06f1.example", "a\u200db.example",
                 "a\u200cb.example", "\u200d.example", "b\u0075\u0308cher.example", "\u0308a.example",
                 "x.\u0308a", "ab--\u00e9.example", "\u00e9-.example", "-\u00e9.example", "\u00e9--a.example",
                 "a_\u00e9.example", "\u00e9 a.example", "\u00e9.\u00e9", "\u00e9." + "\u00e9" * 3,
                 "\u0661.example", "a.\u0661", "a.\u0967", "a.\uff11", "a.\u0e51\u0e01", "a.\u00b2",
                 "x.1abc.\u0645\u062b\u0627\u0644", "\u0645\u062b\u0627\u0644.1abc", "\u0645\u062b\u0627\u0644.abc1",
                 "\u0645\u062b\u0627\u06441.example", "\u05d0a.example", "a\u05d0.example", "\u05d01.example",
                 "\u05d0\u0661\u0031.example", "\u05d0\u0308.example", "\u05d0-\u05d1.example", "a.\u05d0", "\u0661\u05d0.example",
                 "abc.\u05d0", "1.\u05d0", "a1.\u05d0", "a-.\u05d0", "\u00e9.\u05d0", "\u05d0.\u00e9\u0308",
                 "xn--4dbrk0ce.example", "xn--abc.example", "xn--.example", "xn--a-.example", "xn--zz.example",
                 "xn--ls8h.example", "xn--example-.example", "xn--wca.example", "xn----9fa.example", "xn--a.example",
                 "xn--bcher-kva-.example", "xn--bcher--kva.example", "xn--bcher-kv.example", "xn--bcher-kvaa.example",
                 "xn--99999999999999.example", "xn--bcher-\u00e9.example", "xn--ab--c-zza.example"]:  # fmt: skip
        w.read(cases, f, "name", "host-name", text)
    # Last, RFC 5893 rule 2 alone, an L between two R, and rule 3 alone, an ON after an R.
    for text in ["\u05d0\u05f3.example", "\u05d0\u05f4.example", "\u05f3\u05d0.example", "\u06f0\u0660.example",
                 "\u0660\u06f0.example", "a\u06f0\u0660.example", "\u06f0\u06f1\u0660.example",
                 "\u05d0a\u05d0.example", "\u05d0\u02b9.example"]:  # fmt: skip
        w.read(cases, f, "name", "host-name", text)
    for cp in PERMITTED + NOT_PERMITTED:
        for template in ["{}.example", "a{}b.example", "example.a{}"]:
            w.read(cases, f, f"u{cp:04x}", "host-name", template.format(chr(cp)))
        # A middle dot after an `l` at a label's end, of the first label and of the last: RFC 5892
        # appendix A.3 asks for an `l` on both sides, and there is none after it.
        if cp == 0x00B7:
            for text in ["l\u00b7.example", "example.l\u00b7"]:
                w.read(cases, f, "u00b7", "host-name", text)
        if names.derived_property(cp) == "PVALID":
            label = names.punycode_encode([cp, 0x61])
            w.read(cases, f, f"u{cp:04x}.a-label", "host-name", f"xn--{label}.example")
    for n in [20, 30, 31, 40, 56, 57, 58, 59, 60, 63]:
        w.read(cases, f, "u-label-length", "host-name", "\u00e9" * n + ".example")
        w.read(cases, f, "u-label-length", "host-name", "a" * n + "\u00e9.example")
    for n in [60, 61, 62]:
        w.read(cases, f, "a-label-length", "host-name", "a" * n + "\U00020000.example")
    # The third and fourth characters, and not UTF-16 units, where the first is beyond U+FFFF.
    for text in ["\U00020bb7a--b", "\U00020bb7--a", "xn--a--b-zy06c", "xn----a-1m15b", "\U00020bb7---",
                 "\U00020bb7--", "\U00020bb7\U00020bb7--a", "\U00020bb7a\U00020bb7--"]:  # fmt: skip
        w.read(cases, f, "hyphens-wide", "host-name", text + ".example")
    # A U-label's checks in their order, each text breaking two.
    for text in ["e\u0301\u0378", "-\u0378", "-e\u0301", "ab--e\u0301", "\u0340a", "\u0301-",
                 "\u0301b--\u00e9", "\u0301\u0378", "\u00e9---", "-\u00e9--a"]:  # fmt: skip
        w.read(cases, f, "order", "host-name", text + ".example")
    # A `-` that is first and alone in the Punycode is a digit there, and none.
    for rest in ["-abc", "-a", "-", "--", "-bcher-kva", "-9999999"]:
        w.read(cases, f, "delimiter", "host-name", f"xn--{rest}.example")
    # A ZWNJ follows a Left_Joining or Dual_Joining letter and precedes a Right_Joining or
    # Dual_Joining one, transparent marks skipped (RFC 5892 appendix A.1): ALEF is R and BEH is D, so
    # a ZWNJ before ALEF is read, and HAMZA, which joins to neither, is refused. U+A872 is L. Last,
    # a ZWJ between two BEH, which A.2 refuses since no virama precedes it, whatever A.1 would say,
    # and a ZWNJ before U+A872, an L, which A.1 refuses on the right.
    for text in [
        "\u0628\u200c\u0627",
        "\u0628\u200c\u0628",
        "\u0628\u200c\u0621",
        "\u0627\u200c\u0627",
        "\ua872\u200c\u1820",
        "\u0628\u200c\u064b\u0627",
        "\u0628\u200d\u0628",
        "\ua872\u200c\ua872",
    ]:
        w.read(cases, f, "context-j-right", "host-name", text + ".example")
    # RFC 5893 rules 5 and 6: a left-to-right label of a name that holds a right-to-left one ends in
    # a letter or a number, and holds no Arabic number.
    for text in [
        "\u30a2.\u05d0",
        "\u30a2\u30fb.\u05d0",
        "\u30a2\u30fb\u30a2.\u05d0",
        "a\u0661b.\u05d0",
        "a\u0661b.example",
        "a\u0661.example",
        "\u0661a.example",
    ]:
        w.read(cases, f, "bidi-ltr", "host-name", text)
    # A label too long by its size is refused for that before its characters are judged, at 63
    # characters of ASCII and at 59 with one beyond it, whose A-label is past 63 octets.
    for text in ["$" * 63, "$" * 64, "-" * 63, "-" * 64, "ab--" + "a" * 59, "ab--" + "a" * 60,
                 "xn--" + "$" * 59, "xn--" + "$" * 60, "xn--" + "9" * 59, "xn--" + "9" * 60,
                 "\u4e2d" * 59, "\u4e2d" * 60, "\U0001f600" * 59, "\U0001f600" * 60, "-" * 58 + "\u00e9",
                 "-" * 59 + "\u00e9", "\u30fb" * 59, "\u30fb" * 60, "e\u0301" * 29, "e\u0301" * 30,
                 "$" * 58 + "\U00020bb7", "$" * 59 + "\U00020bb7"]:  # fmt: skip
        w.read(cases, f, "too-long-first", "host-name", text + ".example")
    for fmt, text in [("host-name", "\U00020bb7." + "\U0001f600" * 60), ("host", "\U00020bb7." + "$" * 64),
                      ("host-port", "\U00020bb7." + "\u4e2d" * 60 + ":80"), ("mailbox", "a@b." + "$" * 64)]:  # fmt: skip
        w.read(cases, f, f"too-long-first.{fmt}", fmt, text)
    # Each octet that begins a character, in a name, in one refused after it, and in a label of the
    # 59 characters whose size alone does not refuse it.
    for name in lead_names():
        w.read(cases, f, "lead", "host-name", name + ".example")
        w.read(cases, f, "lead", "host-name", name + ".a_b")
    for pair in lead_pairs(is_ucschar_or_iprivate):
        w.read(cases, f, "lead-counted", "host-name", "$" * 57 + pair + ".example")
    # The contextual rules over Unicode's Script and Joining_Type, of code points whose properties
    # the scan's tables once lacked: U+3007, U+309D, U+30FD and U+3400 beside U+30FB, U+0375 before
    # U+1D26 and before itself, and U+200C between U+0647 and U+0627. Each is assigned, of the
    # same Script and Joining_Type, from Unicode 6.0 to 18.0. Last, the text on which the hub's old
    # Script table parted from the ports: two U+30FB, held by a later U+3007, and a NUL.
    for text in ["\u3007\u30fb", "\u309d\u30fb", "\u30fd\u30fb", "\u30fb\u3400", "\u0375\u1d26", "\u0375\u0375",
                 "\u0647\u200c\u0627", "\u30fb\u30fb2\x00\u3007=1z"]:  # fmt: skip
        w.read(cases, f, "context-properties", "host-name", text + ".example")
    # An A-label whose integer passes what Python's codec holds, far past maxint.
    for text in ["xn--" + "9" * 26 + "a.example", "a.xn--a-" + "9" * 26 + "a"]:
        w.read(cases, f, "a-label-overflow", "host-name", text)


# RFC 3492 section 7.1's samples, the Punycode as the RFC writes it.
RFC3492 = {"a": "egbpdaj6bu4bxfgehfvwxn", "b": "ihqwcrb4cv8a8dqg056pqjye", "c": "ihqwctvzc91f659drss3x8bo0yb",
           "d": "Proprostnemluvesky-uyb24dma41a", "e": "4dbcagdahymbxekheh6e0a7fei0b",
           "f": "i1baa7eci9glrd9b2ae1bj0hfcgg6iyaf8o0a1dig0cd", "g": "n8jok5ay5dzabd5bym9f0cm5685rrjetr6pdxa",
           "h": "989aomsvi5e83db1d2a355cv1e0vak1dwrv93d5xbh15a0dt30a5jpsd879ccm6fea98c",
           "i": "b1abfaaepdrnnbgefbaDotcwatmq2g4l", "j": "PorqunopuedensimplementehablarenEspaol-fmd56a",
           "k": "TisaohkhngthchnitingVit-kjcr8268qyxafd2f1b9g", "l": "3B-ww4c5e180e575a65lsy2b",
           "m": "-with-SUPER-MONKEYS-pc58ag80a8qai00g7n9n", "n": "Hello-Another-Way--fc4qua05auwb3674vfr0b",
           "o": "2-u9tlzr9756bt3uc0v", "p": "MajiKoi5-783gue6qz075azm5e", "q": "de-jg4avhby1noc0d",
           "r": "d9juau41awczczp"}  # fmt: skip


def rfc3492(w: Writer) -> None:
    f = "rfc3492"
    cases = w.family(
        f,
        "RFC 3492 section 7.1's sample strings as the first label of a host name, as an"
        " A-label and as the U-label Python's codec decodes it to, each judged by IDNA2008.",
    )
    for sample, puny in RFC3492.items():
        u_label = puny.encode("ascii").decode("punycode")
        assert u_label.encode("punycode").decode("ascii").lower() == puny.lower(), sample
        w.read(cases, f, f"{sample}.a-label", "host-name", f"xn--{puny}.example")
        w.read(cases, f, f"{sample}.u-label", "host-name", f"{u_label}.example")
        if puny != puny.lower():
            w.read(cases, f, f"{sample}.lower", "host-name", f"{u_label.lower()}.example")


# Texts whose Punycode is of 256 octets and of 257: ASCII, which takes a `-` after it; one character
# repeated, which takes one digit each; the two together; and others beyond ASCII.
WRITTEN_LENGTHS = [
    (256, "a" * 255), (257, "a" * 256), (256, "\x80" * 256), (257, "\x80" * 257),
    (256, "a" * 252 + "\u00fc"), (257, "a" * 253 + "\u00fc"), (256, "\u00fc" + "\u4e00" * 249),
    (257, "\u00fc" + "\u4e00" * 250), (256, "\U0001f600" * 253), (257, "\U0001f600" * 254),
]  # fmt: skip

# A long text, and one each of whose characters an encoder would look for through all of it.
LONG = 10_000
LONG_TEXTS = ["a" * LONG, "\u00fc" * LONG, "".join(map(chr, range(0x4E00, 0x4E00 + LONG)))]


def punycode(w: Writer) -> None:
    f = "punycode"
    cases = w.family(
        f,
        "Punycode (RFC 3492, IDNA's parameters): section 7.1's samples read and written,"
        " the delimiter, digits and integers in each place, the overflow of section 6.4, and"
        " the 256 octets the library reads and writes.",
    )
    samples = {**RFC3492, "s": "-> $1.00 <--"}
    for sample, puny in samples.items():
        w.read(cases, f, f"rfc3492.{sample}", "punycode", puny)
    for sample, puny in samples.items():
        decoded = pc.decode([ord(c) for c in puny])[1]
        w.write_value(cases, f, f"rfc3492.{sample}.value", "punycode", decoded)
    for text in ["", "-", "--", "a", "a-", "-a", "a--", "abc", "abc-", "a-a", "a-b", "a-9", "a-z", "A-A", "ab-c-d",
                 "a-b-", "bcher-kva", "BCHER-KVA", "bcher-kva-", "xn--bcher-kva", "ls8h", "wca", "4dbrk0ce",
                 "\u00e9-a", "a\u00e9-a", "a-\u00e9", "a-a\U0001f600", "a b-a", "a-a b", "a-.", "a-_", "a-!",
                 "zz", "zzz", "9", "99", "a-99", "aaaaaaaa", "99999999999999", "zzzzzzzzzzzzzzzzzz",
                 "a-zzzzzzzzzzzzzzzz", "99999999", "9" * 26 + "a",
                 # Last, U+0080, the least code point that is not basic, before the delimiter.
                 "\u0080-a"]:  # fmt: skip
        w.read(cases, f, "text", "punycode", text)
    for cps in [[], [0x61], [0x80], [0xE9], [0x10FFFF], [0x1F600], [0x61, 0x10FFFF], [0xFFFD, 0x10000],
                [0x2D], [0x2D, 0xE9], [0x41, 0xE9, 0x42],
                # Two pairs whose bias a damp of 699 or 701 in place of 700 would write otherwise.
                [0x4A61, 0xA163], [0x9A78, 0x526D],
                # A lone surrogate, whose Punycode every read refuses; one past the count of code
                # points too, refused for the count first; and one within the count whose Punycode
                # would be too long, refused for the surrogate before the Punycode is made.
                [0xD800], [0x61, 0xDFFF], [0x61, 0xD800, 0x62], [0x61] * 256 + [0xD800],
                [0x4E00 + 37 * i for i in range(100)] + [0xD800]]:  # fmt: skip
        w.write_value(cases, f, "value", "punycode", cps)
    beyond = pc.encode([0x110000], None)
    surrogate = pc.encode([0xD800], None)
    for text in [beyond, surrogate, "a-" + surrogate, pc.encode([0x61, 0xDFFF], None)]:
        w.read(cases, f, "code-point", "punycode", text)
    # The last code point within the maxint, and the first past it.
    for last in [pc.MAXINT, pc.MAXINT + 1]:
        w.read(cases, f, "edge", "punycode", pc.encode([last], None))
    for text in ["a" * 255 + "-", "a" * 256 + "-", "a" * 256, "a" * 257, "a" * 253 + "-ab", "a" * 254 + "-ab",
                 "a-" + "!" * 254, "a-" + "!" * 255, "9" * 257, "\u00e9" * 128, "a" + "\u00e9" * 128,
                 "a" + "\u4e00" * 85, "aa" + "\u4e00" * 85, "\U0001f600" * 64, "a" + "\U0001f600" * 64,
                 [0x61] + [0xD800] * 85, [0x61, 0x61] + [0xD800] * 85, "a" * LONG, "a" * LONG + "-", "-" * LONG,
                 "9" * LONG, "\u00e9" * LONG, "\u00e9" * 256, "\u00e9" * 257, "\U0001f600" * 257,
                 [0xD800] * 256, [0xD800] * 257]:  # fmt: skip
        w.read(cases, f, "length", "punycode", text)
    for octets, text in WRITTEN_LENGTHS:
        cps = lc.code_points(text)
        assert len(pc.independent_encode(cps)) == octets, (octets, text)
        w.write_value(cases, f, "length.value", "punycode", cps)
    for text in LONG_TEXTS:
        w.write_value(cases, f, "length.value", "punycode", lc.code_points(text))
    # Each octet that begins a character of UTF-8, in a text written.
    for pair in lead_pairs():
        w.read(cases, f, "lead", "punycode", pc.encode(lc.code_points(f"a{pair}"), None))
    # The two pairs of the damp, read.
    for text in ["npp243s", "ier496o"]:
        w.read(cases, f, "damp", "punycode", text)


# The cases resting on the library's choices for Punycode: its integers held to 2^31 - 1, and a
# surrogate decoded refused.
PUNYCODE_CHOICES = ["punycode.text.39", "punycode.text.42", "punycode.text.43",
                    "punycode.code-point.2", "punycode.code-point.4", "punycode.edge.2"]  # fmt: skip


def choice_host_name(w: Writer) -> None:
    f = "choice-host-name"
    cases = w.family(
        f,
        "Host names the library refuses where a lookup might map or trim them: no UTS"
        " #46 mapping, no trailing dot, no percent-encoding, no last label beginning with a digit.",
    )
    for text in ["B\u00dcCHER.example", "b\u00dccher.example", "\u00c9cole.example", "\uff45xample.com",
                 "example\u3002com", "example\uff0ecom", "example\uff61com", "\u2163.example", "\ufb01le.example",
                 "stra\u00dfe.example", "\u03a3\u03b1.example", "\u0130.example", "b\u00fccher\u200b.example"]:  # fmt: skip
        w.read(cases, f, "mapping", "host-name", text)
    for text in ["example.com.", "localhost.", "a.", "b\u00fccher.example.", "xn--bcher-kva.example.", "a..",
                 "1.2.3.4."]:  # fmt: skip
        w.read(cases, f, "trailing-dot", "host-name", text)
    for text in ["b%C3%BCcher.example", "a%2eb", "example.com%", "%41.example", "a%00b.example", "a.b%2E"]:  # fmt: skip
        w.read(cases, f, "percent", "host-name", text)
    for text in ["example.123", "a.1example", "a.0", "a.9a", "1", "1a", "a.1-a", "example.\u0661\u0662",
                 "a.\u0966", "a.\uff11a"]:  # fmt: skip
        w.read(cases, f, "last-digit", "host-name", text)
    for text in ["a.b", "a.b", "example.com"]:
        for opts in [{"refuse_idn": True}, {"refuse_idn": False}]:
            w.read(cases, f, "options-ascii", "host-name", text, opts)
    for text in ["b\u00fccher.example", "xn--bcher-kva.example", "example.b\u00fccher", "a.b.xn--bcher-kva",
                 "B\u00dcCHER.example", "a..b", "xn--a.example"]:  # fmt: skip
        for opts in [{"refuse_idn": True}, {"refuse_idn": False}]:
            w.read(cases, f, "options", "host-name", text, opts)
    # The edges of refuse_idn: a later label's start, an A-label in any case, a label refused by
    # its size alone before the option and one too long only as an A-label after it, a label's own
    # fault after the option, a fault of the whole text or of an earlier label before it, and the
    # name's faults after; xn-- elsewhere in a label is no A-label. Each beside the option false.
    for text in ["a.b\u00fccher", "a.b.c.XN--BCHER-KVA", "Xn--bcher-kva.example", "a.xN--bcher-kva",
                 "\u00e9" * 60 + ".a", "a." + "\u00e9" * 60, "a" * 58 + "\u00e9.a", "xn--" + "a" * 60 + ".b",
                 "a" * 64 + ".b\u00fccher", "b\u00fc_cher.example", "xn--zz.example", "\u0301a.example",
                 "a.xn--.b", "a_b.b\u00fccher", "a..b\u00fccher", "b\u00fccher%41", "b\u00fccher.example.",
                 "b\u00fccher.a_b", "b\u00fccher.123", "a.b.c", "axn--b.example", "xn-a.example",
                 "a-xn--b.c", "\u00e9", "ab--c.example", "a.ab--c", "b\u00fccher..a", "a\ud800.b"]:  # fmt: skip
        for opts in [{"refuse_idn": True}, {"refuse_idn": False}]:
            w.read(cases, f, "options-edges", "host-name", text, opts)
    # An empty label is a label's check, judged in its place from the left, after an earlier
    # label's fault.
    w.read(cases, f, "empty-label", "host-name", "a_b..c")


def host(w: Writer) -> None:
    f = "host"
    cases = w.family(
        f,
        "Hosts: a host name, a dotted quad, or an IPv6 address, bracketed or bare, each"
        " written in its canonical text, and the refusal of each form.",
    )
    for text in ["example.com", "Example.COM", "b\u00fccher.example", "xn--bcher-kva.example", "192.0.2.1",
                 "0.0.0.0", "255.255.255.255", "::1", "[::1]", "2001:DB8::1", "[2001:db8:0:0:0:0:0:1]",
                 "::ffff:192.0.2.1", "[::ffff:c000:201]", "localhost", "a", "3com.example", "1.2.3.4.example",
                 "example.1a", "[::]", "::", "1::", "[1:2:3:4:5:6:7:8]"]:  # fmt: skip
        w.read(cases, f, "accepted", "host", text)
    for text in ["", "[", "]", "[]", "[::1", "::1]", "[::1]x", "[::1]]", "[[::1]]", "[::1]:80", "::1:80:",
                 "1::2::3", "[1::2::3]", "[v1.x]", "[192.0.2.1]", "192.0.2.1:80", "example.com:80", "a:b",
                 "256.0.0.1", "1.2.3", "1.2.3.4.", "01.2.3.4", "1.2.3.4.5", "1..2.3", ".", "...", "0", "4294967295",
                 "1.2.3.256", "[::1%eth0]", "fe80::1%eth0", "[fe80::1%25eth0]", "%", "a%b", "_bad.example",
                 "example.com.", "a..b", "\u00e9:", "[\u00e9]", "::\u00e9", "1.2.3.\u00e9", "\U0001f600.example",
                 "[::1\U0001f600]", "example.123", "-a.example", "[ ::1]", " ::1"]:  # fmt: skip
        w.read(cases, f, "refused", "host", text)
    for text in ["[v.ab]", "[v1.]"]:
        w.read(cases, f, "refused", "host", text)
    for name in lead_names():
        w.read(cases, f, "lead", "host", name)


def choice_host(w: Writer) -> None:
    f = "choice-host"
    cases = w.family(
        f,
        "A host's forms beyond RFC 3986 section 3.2.2's host: a bare IPv6 address read"
        " as a bracketed one, and a zone identifier (RFC 6874) refused in either.",
    )
    for text in ["2001:db8::1", "fe80::1", "::", "1:2:3:4:5:6:7:8", "fe80::1%eth0", "fe80::1%25eth0",
                 "[fe80::1%eth0]", "[fe80::1%25eth0]", "fe80::1%", "[fe80::1%]", "%eth0", "fe80::%1:1"]:  # fmt: skip
        w.read(cases, f, "form", "host", text)


# Mailboxes


MODES = [None, {"allow_dot_atom_domain": True}, {"allow_internationalized": True},
         {"allow_dot_atom_domain": True, "allow_internationalized": True}]  # fmt: skip


def mailbox(w: Writer) -> None:
    f = "mailbox"
    cases = w.family(
        f,
        "Mailboxes: a dot-atom-text local part of at most 64 octets, one @, and a host"
        " name, each ASCII character on each side, and the first fault from the left.",
    )
    for text in ["John.Doe@example.com", "mary@example.net", "jdoe@one.test", "boss@nil.test", "sysservices@example.net",
                 "pete@silly.example", "c@a.test", "joe@where.test", "jdoe@machine.example", "a@b", "a.b.c@d.e.f",
                 "!#$%&'*+-/=?^_`{|}~@example.com", "a@localhost", "ada@Example.COM", "a@xn--bcher-kva.example",
                 "a@3com.example"]:  # fmt: skip
        w.read(cases, f, "valid", "mailbox", text)
    for c in MARKS + [chr(c) for c in BEYOND_ASCII]:
        for template in ["a{}b@example.com", "ab@exa{}mple.com"]:
            w.read(cases, f, "character", "mailbox", template.format(c))
    for text in ["", "@", "a", "a@", "@a", "a@b@c", "a@@b", ".a@b", "a.@b", "a..b@c", "a@.b", "a@b.", "a@b..c",
                 "@@", "a@b@", ".@", "a.@", "@.", "a@.", ".", "a.b", "a b@c", "\u00e9@x@y", "a@x\u00e9@y",
                 "a\U0001f600@b", "a@b\U0001f600", "a@b.\U0001f600", "a.@@b", "a@b c@d", "a@b..c@d", "a@-b",
                 "a@b-", "a@b_c", "a@192.0.2.1", "a@b.1", "a@b%41", "a@ab--c", "a@xn--abc", "a@[192.0.2.1]"]:  # fmt: skip
        w.read(cases, f, "shape", "mailbox", text)
    for n in [63, 64, 65, 100]:
        w.read(cases, f, "local-length", "mailbox", "a" * n + "@example.com")
        w.read(cases, f, "local-length", "mailbox", "a" * n + "@ex ample.com")
    for n in [62, 63, 64]:
        w.read(cases, f, "label-length", "mailbox", "a@" + "b" * n + ".example")
    for total in [253, 254]:
        domain = ".".join(["b" * 63] * 3 + ["b" * (total - 3 * 64)])
        w.read(cases, f, "domain-length", "mailbox", "a@" + domain)


def mailbox_options(w: Writer) -> None:
    f = "mailbox-options"
    cases = w.family(
        f,
        "The options allow_dot_atom_domain and allow_internationalized, alone and together: a domain"
        " of any dot-atom-text and no lengths, and RFC 6531's UTF-8 in atext and U-labels.",
    )
    texts = ["a@example.com", "a@-example.com", "a@example-.com", "a@_dmarc.example.com", "a@ex!ample.com", "a@#.com",
             "a@192.0.2.1", "a@b..c", "a@b.", "a@b@c", "a@b c", "a" * 65 + "@example.com", "a@" + "b" * 64 + ".example",
             "a@" + ".".join(["b" * 63] * 4 + ["b"]), "j\u00f6rg@example.com", "\u7528\u6237@example.com",
             "a@b\u00fccher.example", "a@B\u00dcCHER.example", "\u00e9" * 32 + "@example.com",
             "\u00e9" * 33 + "@example.com", "a\u0080b@example.com", "a\u2028@example.com", "a@\u00e9-.example",
             "\U0001f600@example.com", "a@\U0001f600.example", "a@\u0645\u062b\u0627\u0644.1abc",
             "a@x.\u0661", "\u00e9@x@y", "a@\u00e9\u00e9", [0x61, 0xD800, 0x40, 0x62], [0x61, 0x40, 0xDC00]]  # fmt: skip
    for opts in MODES[1:]:
        for text in texts:
            w.read(cases, f, "mode", "mailbox", text, opts)
    for opts in MODES[1:]:
        for text in ["a@b.@c", "9@_.-+!9_.-+!9c-+.@+_c", "a.@b", "a@b.c.@d"]:
            w.read(cases, f, "mode", "mailbox", text, opts)
    # Each octet that begins a character, on either side, and in a mailbox refused after it.
    _, _, international, both = MODES
    for pair in lead_pairs():
        w.read(cases, f, "lead", "mailbox", f"{pair}@b.example", international)
        w.read(cases, f, "lead", "mailbox", f"{pair}@b_c", international)
        w.read(cases, f, "lead", "mailbox", f"{pair}@{pair}", both)
    for name in lead_names():
        w.read(cases, f, "lead-domain", "mailbox", f"a@{name}", international)


def choice_mailbox(w: Writer) -> None:
    f = "choice-mailbox"
    cases = w.family(
        f,
        "Mailboxes RFC 5321, RFC 5322 or RFC 6531 reads and the library refuses in every"
        " mode, by the owner's ruling: quoted local parts, comments, obsolete forms, address literals.",
    )
    for text in ["a@[192.0.2.1]", "a@[IPv6:2001:db8::1]", '"a b"@example.com', '"a\\"b"@example.com', '""@example.com',
                 "a(note)@example.com", "a@example.com (note)", "a@example.com ", " a@example.com", "a. b@example.com",
                 '"a".b@example.com', "a@example .com", "a@(c)example.com", "a@[example.com]",
                 '"j\u00f6rg"@example.com']:  # fmt: skip
        for opts in MODES:
            w.read(cases, f, "refused", "mailbox", text, opts)


# References


RFC3986_BASE = "http://a/b/c/d;p?q"
RFC3986_RELATIVE = ["g:h", "g", "./g", "g/", "/g", "//g", "?y", "g?y", "#s", "g#s", "g?y#s", ";x", "g;x", "g;x?y#s",
                    "", ".", "./", "..", "../", "../g", "../..", "../../", "../../g", "../../../g", "../../../../g",
                    "/./g", "/../g", "g.", ".g", "g..", "..g", "./../g", "./g/.", "g/./h", "g/../h", "g;x=1/./y",
                    "g;x=1/../y", "g?y/./x", "g?y/../x", "g#s/./x", "g#s/../x", "http:g"]  # fmt: skip


def rfc3986(w: Writer) -> None:
    f = "rfc3986"
    cases = w.family(
        f,
        "RFC 3986's own references, those of sections 1.1.2, 3 and 5.4, read as URI and"
        " IRI references into their components.",
    )
    texts = ["ftp://ftp.is.co.za/rfc/rfc1808.txt", "http://www.ietf.org/rfc/rfc2396.txt",
             "ldap://[2001:db8::7]/c=GB?objectClass?one", "mailto:John.Doe@example.com",
             "news:comp.infosystems.www.servers.unix", "tel:+1-816-555-1212", "telnet://192.0.2.16:80/",
             "urn:oasis:names:specification:docbook:dtd:xml:4.1.2", "foo://example.com:8042/over/there?name=ferret#nose",
             "urn:example:animal:ferret:nose", RFC3986_BASE, "http://www.example.com/", "file:///etc/hosts",
             "http://example.com:/", "http://example.com:80/", "HTTP://www.EXAMPLE.com/", "http://a/b/c/%7Bfoo%7D",
             "eXAMPLE://a/./b/../b/%63/%7bfoo%7d", "http://example.com/data", "http://example.com/data/",
             "mailto:fred@example.com", "foo://info.example.com?fred", "http://www.w3.org/Addressing/",
             "ftp://foo.example.com/rfc/", "http://www.ics.uci.edu/pub/ietf/uri/#Related", "//example.com/path",
             "http://[v7.host]/", "http://user:pass@host:1/"]  # fmt: skip
    for fmt in ("uri-reference", "iri-reference"):
        for text in texts:
            w.read(cases, f, f"{fmt}.examples", fmt, text)
        for text in RFC3986_RELATIVE:
            w.read(cases, f, f"{fmt}.relative", fmt, text)


def rfc3987(w: Writer) -> None:
    f = "rfc3987"
    cases = w.family(
        f,
        "IRIs from RFC 3987's sections 3.1 and 3.2, and others like them, read under each"
        " grammar: the URI grammar refuses the first character beyond ASCII.",
    )
    for text in ["http://r\u00e9sum\u00e9.example.org", "http://www.example.org/D\u00fcrst",
                 "http://www.example.org/D%C3%BCrst", "http://www.example.org/red%09ros\u00e9#red",
                 "http://www.example.org/r\u00e9sum\u00e9.html", "http://xn--99zt52a.example.org/%e2%80%ae",
                 "http://\u7d0d\u8c46.example.org/%E2%80%AE", "http://example.com/\U00010300\U00010301\U00010302",
                 "http://www.example.org/%F0%90%8C%80%F0%90%8C%81%F0%90%8C%82",
                 "http://\u0645\u062b\u0627\u0644.example/\u0645\u0633\u0627\u0631", "ftp://example.org/res%20sum%C3%A9.html",
                 "http://www.example.org/%C3%BCrst?q=\U000f0000", "http://www.example.org/\U000f0000",
                 "http://www.example.org/#\U000f0000", "http://www.example.org/?\U00100000",
                 "http://\u00e9@example.org:8080/\u00e9?\u00e9#\u00e9"]:  # fmt: skip
        for fmt in ("uri-reference", "iri-reference"):
            w.read(cases, f, fmt, fmt, text)


TEMPLATE = {"scheme": "s{}s://u@h:1/p?q#f", "userinfo": "s://u{}u@h:1/p?q#f", "host": "s://h{}h:1/p?q#f",
            "port": "s://h:1{}/p?q#f", "path": "s://h/p{}p?q#f", "relative": "p{}p/q?q#f", "query": "s://h/p?q{}q#f",
            "fragment": "s://h/p?q#f{}f"}  # fmt: skip


def uri_characters(w: Writer) -> None:
    f = "uri-characters"
    cases = w.family(
        f,
        "Every printable ASCII character in each component of a URI reference, read under"
        " the URI grammar, and refused where RFC 3986's ABNF has no place for it.",
    )
    for component in ("userinfo", "host", "port", "path", "relative", "query", "fragment"):
        for c in MARKS:
            w.read(cases, f, component, "uri-reference", TEMPLATE[component].format(c))
    for c in ["\t", "\n", "\r", "\x00", "\x7f"]:
        w.read(cases, f, "control", "uri-reference", TEMPLATE["path"].format(c))
    for c in MARKS:
        w.read(cases, f, "scheme", "uri-reference", TEMPLATE["scheme"].format(c))


IRI_CODE_POINTS = [0x7F, 0x80, 0x9F, 0xA0, 0xE9, 0xD7FF, 0xD800, 0xDC00, 0xE000, 0xF8FF, 0xF900, 0xFDCF, 0xFDD0,
                   0xFDEF, 0xFDF0, 0xFFEF, 0xFFF0, 0xFFFD, 0xFFFE, 0x10000, 0x1FFFD, 0x1FFFE, 0xDFFFD, 0xE0000,
                   0xE0FFF, 0xE1000, 0xEFFFD, 0xEFFFE, 0xF0000, 0xFFFFD, 0xFFFFE, 0x100000, 0x10FFFD, 0x10FFFF]  # fmt: skip


def iri_characters(w: Writer) -> None:
    f = "iri-characters"
    cases = w.family(
        f,
        "Characters beyond ASCII at each edge of RFC 3987's ucschar and iprivate ranges, a"
        " lone surrogate among them, in each component, read under either grammar.",
    )
    for cp in IRI_CODE_POINTS:
        for component in ("scheme", "userinfo", "host", "port", "path", "relative", "query", "fragment"):  # fmt: skip
            text = TEMPLATE[component].format(chr(cp))
            if 0xD800 <= cp <= 0xDFFF:
                text = [ord(c) if c != "\x00" else cp for c in TEMPLATE[component].format("\x00")]
            w.read(cases, f, f"iri.{component}", "iri-reference", text)
            if component == "path":
                w.read(cases, f, f"uri.{component}", "uri-reference", text)
    # Each octet that begins a character: a ucschar's in each component that holds one, an iprivate's
    # in the query, and either in a reference refused after it.
    for pair in lead_pairs(rf.is_ucschar):
        text = f"s://u{pair}@h{pair}:1/p{pair}?q{pair}#f{pair}"
        w.read(cases, f, "iri.lead", "iri-reference", text)
    for pair in lead_pairs(rf.is_iprivate):
        w.read(cases, f, "iri.lead", "iri-reference", f"s://h/p?q{pair}")
    for pair in lead_pairs(is_ucschar_or_iprivate):
        w.read(cases, f, "iri.lead", "iri-reference", f"s:p?{pair}<")


def reference_structure(w: Writer) -> None:
    f = "reference-structure"
    cases = w.family(
        f,
        "References of each shape RFC 3986 section 4.1 allows and of each fault of"
        " structure: authorities, IP literals, ports, paths and their first segment.",
    )
    texts = ["", "a", "/", "//", "///", "////", "?", "#", "?#", "#?", "a:", "a:/", "a://", "a:///", "a:?", "a:#",
             "a:b", "a+b-c.d:e", "A:b", "1a:b", "+a:b", "a_b:c", "a b:c", ":", ":a", "a:b:c", "./a:b", "a/b:c",
             "//a:b", "//a:", "//a:1:2", "//a:b1", "//a:1b", "//:1", "//@", "//@a", "//a@b@c", "//a@b:1",
             "//u:p@h", "//[", "//[]", "//[::1]", "//[::1]:", "//[::1]:80", "//[::1]a", "//[::1]]", "//[::1",
             "//[::1/]", "//a[::1]", "//[::1]@a", "//[v1.a]", "//[V1.a]", "//[v.a]", "//[v1.]", "//[v1]",
             "//[vg.a]", "//[v1.a/]", "//[v1.a b]", "//[v1.a:b]", "//[1.2.3.4]", "//[::1%25eth0]", "//[fe80::1%eth0]",
             "//1.2.3.4", "//1.2.3.256", "//01.2.3.4", "//1.2.3", "//1.2.3.4.5", "//1.2.3.4:5", "//a.b.c",
             "//%41", "//%4", "//%", "//%zz", "/%41", "/%4", "/%", "/%%41", "/a%2", "?%", "#%", "?%4g",
             "a%41:b", "//a/b?c#d", "//a?b", "//a#b", "a?b:c", "a#b:c", "?a:b", "#a:b", "/a:b", "a/:b",
             "s://h/a//b", "s:a//b", "s:/a", "s://h?", "s://h#", "s:#", "s:?#", "s://h:1?q#f#g", "s://h:1?q?r#f?g",
             "s://h/?#", "s:%41", "s://%41/", "s://a%20b/", "s://[::1]:1/p", "s://u@[::1]:1/p", "s://u@1.2.3.4:1/p"]  # fmt: skip
    for fmt in ("uri-reference", "iri-reference"):
        for text in texts:
            w.read(cases, f, fmt, fmt, text)
        w.read(cases, f, fmt, fmt, "//[v.ab]")


def reference_options(w: Writer) -> None:
    f = "reference-options"
    cases = w.family(
        f,
        "A reference parser's options: refuse_relative and refuse_fragment, which narrow the"
        " grammar and refuse as syntax, and schemes, judged after it; each alone and together.",
    )
    texts = ["https://example.com/a", "HTTPS://example.com/", "http://example.com/", "https://example.com/#",
             "https://example.com/#f", "//example.com/", "a", "", "#f", "mailto:a@b", "s\u017f:x", "ht tp://x"]  # fmt: skip
    for opts in [{"schemes": ["https"]}, {"schemes": ["https", "http"]}, {"schemes": ["HTTPS"]},
                 {"schemes": ["mailto"]}, {"refuse_relative": True}, {"refuse_relative": False},
                 {"refuse_fragment": True}, {"refuse_fragment": False},
                 {"schemes": ["https"], "refuse_relative": True}, {"schemes": ["https"], "refuse_fragment": True},
                 {"refuse_relative": True, "refuse_fragment": True},
                 {"schemes": ["https"], "refuse_relative": False, "refuse_fragment": True}]:  # fmt: skip
        for text in texts:
            w.read(cases, f, "uri", "uri-reference", text, opts)
    for text in ["https://\u00e9.example/#f", "\u00e9", "https://x/\u00e9", "s:\U000f0000", "ss:x"]:
        for opts in [{"schemes": ["https"]}, {"refuse_relative": True}, {"refuse_fragment": True}]:
            w.read(cases, f, "iri", "iri-reference", text, opts)
    # The edges of refuse_relative and refuse_fragment: a ':' after a '/', a scheme's place begun
    # by a digit or a sign, the empty text, '#', '?q#f', a '#' inside what would be a query, two
    # '#', a ':' after a '?' or a '#', and a fault before and after each place the option refuses;
    # both options, the scheme's absence first. Each beside the options false.
    edges = ["a/b:c", "1a:b", "+a:b", "", "#", "?q#f", "s?a:b", "s#a:b", "a\u00e9", "s:a\u00e9#f", "a<b",
             "s:", "a:", "s:?q#f", "s:?a#b", "s:a#b#c", "s:a<#f", "s:a?<#f", "s:a#<", "s:a#%zz",
             "s://h:x/#f", "s://[::1#f", "s:a?b", "a#", "a<#f", "//h/#f", "s:a#", "s:#\u00e9", "s:a#\u00e9"]  # fmt: skip
    for fmt in ("uri-reference", "iri-reference"):
        for text in edges:
            for opts in [{"refuse_relative": True}, {"refuse_fragment": True},
                         {"refuse_relative": True, "refuse_fragment": True},
                         {"refuse_relative": False, "refuse_fragment": False}]:  # fmt: skip
                w.read(cases, f, f"{fmt[:3]}.edges", fmt, text, opts)
    for fmt in ("uri-reference", "iri-reference"):
        for opts in [{"schemes": []}, {"schemes": [], "refuse_relative": False}]:
            w.refuse_options(cases, f, f"{fmt[:3]}.empty", fmt, opts)


def module_tables(w: Writer) -> None:
    f = "module-tables"
    cases = w.family(
        f,
        "The texts the Java module's own tests state a verdict, reason or index for,"
        " each answered here by the scan and the independent reading.",
    )
    for text in ["", "a%41.b", "example.com.", "a..b", ".a", "a.xn--example-.b", "ok.a_b", "ok.a b", "x.-a", "x.a-",
                 "x.\u00e9-", "x.xn----9fa", "x.ab--cd", "x.ab--\u00e9", "x.bu\u0308cher", "x.\u0308a", "x.ab\u00dc",
                 "x.xn--wca", "a\u200db.example", "a\u0378.example", "x." + "a" * 64, "a.1b", "192.0.2.1",
                 "x.1abc.\u0645\u062b\u0627\u0644", ("a" * 63 + ".") * 3 + "a" * 62, "Api.Example.COM",
                 "xn--bcher-kva.example", "XN--BCHER-KVA.Example", "\u0e15\u0e31\u0e27\u0e2d\u0e22\u0e48\u0e32\u0e07.\u0e44\u0e17\u0e22",
                 "BU\u0308CHER.example", "\uff45xample.com", "b%C3%BCcher.example", "_dmarc.example.com",
                 "example-.com", "ab--cd.example", "a" * 64 + ".example", "a" * 63 + ".example",
                 ("a" * 63 + ".") * 3 + "a" * 61, ("a" * 63 + ".") * 3 + "a" * 62, "xn--abc.example",
                 "\u0915\u094d\u200d\u0937.example", "3com.example", "localhost"]:  # fmt: skip
        w.read(cases, f, "host-name", "host-name", text)
    for text in ["fe80::1%eth0", "[fe80::1%25eth0]", "1::2::3", "[1::2::3]", "[::1", "[::1]x", "::1]", "256.0.0.1",
                 "1.2.3", "_bad.example"]:  # fmt: skip
        w.read(cases, f, "host", "host", text)


def sampled(w: Writer) -> None:
    f = "sampled"
    cases = w.family(
        f,
        "Texts drawn at random from each format's characters and a few others, seeded so"
        " that every run draws the same.",
    )
    rng = random.Random(3986)
    pools = {"ipv4": "0123456789...", "ipv6": "0123456789abcdefABCDEF:::::.", "cidr4": "0123456789.../",
             "cidr6": "0123456789abcdef::::/", "eui48": "0123456789abcdefABCDEF---::",
             "eui64": "0123456789abcdefABCDEF---::", "mailbox": "abcz09.@-+_!..@",
             "host-name": "abcxyz019-..\u00e9\u00fc\u05d0\u0645\u0661",
             "host": "abc0129:.[]%-", "uri-reference": "ab09:/?#@[]%._~!$'()*+,;= -",
             "iri-reference": "ab09:/?#@[]%.\u00e9\U000f0000\ufdd0"}  # fmt: skip
    lengths = {"ipv4": 15, "ipv6": 39, "cidr4": 18, "cidr6": 43, "eui48": 17, "eui64": 23, "mailbox": 20,
               "host-name": 20, "host": 20, "uri-reference": 30, "iri-reference": 30}  # fmt: skip
    for fmt, pool in pools.items():
        for _ in range(15):
            n = rng.randrange(0, lengths[fmt] + 3)
            w.read(cases, f, fmt, fmt, "".join(rng.choice(pool) for _ in range(n)))


# URI Templates


def variable_json(value):
    """A variable as a case writes it: a text, a list of texts, or a list of pairs of texts."""
    if isinstance(value, str):
        return lc.text(value)
    return [[lc.text(m[0]), lc.text(m[1])] if isinstance(m, tuple) else lc.text(m) for m in value]


def converted(value):
    """A value of uritemplate-test as the case format's: a number as its text (section 2.3), an
    object as its pairs in order, a null member left out."""
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return repr(value)
    if isinstance(value, list):
        return [converted(v) for v in value]
    return [(k, converted(v)) for k, v in value.items() if v is not None]


def used(template: str, variables: dict) -> dict:
    """The variables a template names that are defined: an undefined one is left out."""
    named = tp.scan_template(lc.code_points(template))[1]["variables"]
    return {k: converted(v) for k, v in variables.items() if k in named and v is not None}


def section(group: str) -> str:
    return "section-" + group.split(" ", maxsplit=1)[0].replace(".", "-")


# A template uritemplate-test reads that RFC 6570 section 2.1's literals refuse: "'" is %x27.
QUOTED = ["'{var}'", "'{count}'"]


def rfc6570(w: Writer) -> None:
    f = "rfc6570"
    cases = w.family(
        f,
        "RFC 6570's own examples, of sections 1.2, 2.4.1 and 3.2, each template read to its level"
        " and variables, and expanded with the section's variables, a map's pairs in the RFC's order.",
    )
    read: set[str] = set()

    def example(group: str, template: str, variables: dict, stated) -> None:
        if template not in read:
            read.add(template)
            w.read(cases, f, f"{group}.read", "uri-template", template)
        w.expand(cases, f, f"{group}.expansion", template, used(template, variables), stated)

    for group in uritemplate_test.UPSTREAM["spec-examples.json"].values():
        for template, stated in group["testcases"]:
            if template not in QUOTED:
                example("section-1-2", template, group["variables"], stated)
    for template, stated in [("{var}", "value"), ("{var:20}", "value"), ("{var:3}", "val"), ("{semi}", "%3B"),
                             ("{semi:2}", "%3B")]:  # fmt: skip
        example("section-2-4-1", template, {"var": "value", "semi": ";"}, stated)
    for name, group in uritemplate_test.UPSTREAM["spec-examples-by-section.json"].items():
        for template, stated in group["testcases"]:
            if template not in QUOTED:
                example(section(name), template, group["variables"], stated)


def uritemplate_test_family(w: Writer) -> None:
    f = "uritemplate-test"
    cases = w.family(
        f,
        "The cases of uritemplate-test beyond RFC 6570's examples: its extended expansions, and its"
        " invalid templates with the reason and index the suite states.",
    )
    for template in QUOTED:
        w.read(cases, f, "literal", "uri-template", template)
    read: set[str] = set()
    for group in uritemplate_test.UPSTREAM["extended-tests.json"].values():
        for template, stated in group["testcases"]:
            if template not in read:
                read.add(template)
                w.read(cases, f, "extended.read", "uri-template", template)
            w.expand(
                cases, f, "extended.expansion", template, used(template, group["variables"]), stated
            )
    for group in uritemplate_test.UPSTREAM["negative-tests.json"].values():
        for template, stated in group["testcases"]:
            assert stated is False, template
            case = w.read(cases, f, "negative", "uri-template", template)
            if "accepted" in case:
                w.expand(
                    cases,
                    f,
                    "negative.expansion",
                    template,
                    used(template, group["variables"]),
                    False,
                )


# Section 2.1's literals at the edges of ucschar and iprivate, and code points beyond them.
TEMPLATE_CODE_POINTS = [0x80, 0x9F, 0xA0, 0xE9, 0xD7FF, 0xD800, 0xDBFF, 0xDC00, 0xDFFF, 0xE000, 0xF8FF, 0xF900,
                        0xFDCF, 0xFDD0, 0xFDEF, 0xFDF0, 0xFFEF, 0xFFF0, 0xFFFD, 0xFFFE, 0xFFFF, 0x10000, 0x1D11E,
                        0x1FFFD, 0x1FFFE, 0x1FFFF, 0xE0000, 0xE0FFF, 0xE1000, 0xEFFFD, 0xEFFFE, 0xF0000, 0xFFFFD,
                        0xFFFFE, 0x100000, 0x10FFFD, 0x10FFFE, 0x10FFFF]  # fmt: skip


def uri_template(w: Writer) -> None:
    f = "uri-template"
    cases = w.family(
        f,
        "URI Templates (RFC 6570 section 2) read to their level and variables: every character as a"
        " literal, an operator and in a name, modifiers, percent-encoding, and each fault in order.",
    )
    for text in ["", "a", "http://example.com/", "{a}", "{a}{b}", "{a}{a}", "{a,b,a}", "x{a}y{b}z", "{+a}", "{#a}",
                 "{.a}", "{/a}", "{;a}", "{?a}", "{&a}", "{a,b}", "{+a,b}", "{#a,b}", "{a*}", "{a:1}", "{+a*}",
                 "{#a:1}", "{a,b*,c:2}", "{a_b}", "{A}", "{0}", "{_}", "{a.b}", "{a.b.c}", "{a.0}", "{_.a}",
                 "{%41}", "{%2f}", "{a%20b}", "{%41.%42}", "{a:9}", "{a:10}", "{a:99}", "{a:100}", "{a:999}",
                 "{a:1000}", "{a:9999}", "%41", "%2f", "a%20b{c}%7E", "[{a}]", "{a}?{b}#{c}", "{?a,b}{&c}{#d}",
                 "{.a}{/b}{;c}", "{a}%{b}"]:  # fmt: skip
        w.read(cases, f, "shape", "uri-template", text)
    # The names in the order of their first use, however many: 30 names, then the same 30 in the
    # reverse order and once more, so that a sort that does not keep equal names in order is found.
    first = [f"v{n:02d}" for n in range(30)]
    for text in [
        "".join("{" + n + "}" for n in first + first[::-1] + first),
        "".join("{" + n + "}" for n in first[::-1] + first + first[::-1]),
        "".join("{" + first[(n * 7) % 30] + "}" for n in range(90)),
    ]:
        w.read(cases, f, "first-use", "uri-template", text)
    for c in PRINTABLE:
        w.read(cases, f, "literal", "uri-template", "a" + c + "b")
    for c in PRINTABLE:
        w.read(cases, f, "operator", "uri-template", "{" + c + "a}")
    for c in PRINTABLE:
        w.read(cases, f, "name", "uri-template", "{a" + c + "b}")
    for c in TEMPLATE_CODE_POINTS:
        w.read(cases, f, "code-point", "uri-template", [0x61, c, 0x62])
    for c in [0x80, 0xE9, 0xE000, 0x1D11E, 0xD800]:
        w.read(cases, f, "code-point-name", "uri-template", [0x7B, 0x61, c, 0x7D])
    for text in ["%", "%4", "%4g", "%g4", "a%", "%%41", "%41%", "{%}", "{%4}", "{a%zz}", "{%2x}", "{a%2}", "%{a}",
                 "{a}%4"]:  # fmt: skip
        w.read(cases, f, "percent", "uri-template", text)
    for text in ["{", "{a", "{a,b", "a{b", "{a}{", "{+", "{a:1", "{a*", "{a b", "{a}{b", "}{a", "{{a}", "{a{b}",
                 "{a}}", "}", "{}", "{+}", "{a,}", "{,a}", "{a,,b}", "{=a}", "{!a}", "{@a}", "{|a}", "{$a}",
                 "{(a)}", "{..a}", "{+.a}", "{a.}", "{a..b}", "{a.b.}", "{.}", "{a:0}", "{a:01}", "{a:10000}",
                 "{a:}", "{a:x}", "{a:1x}", "{a:1*}", "{a*:1}", "{a**}", "{a*b}", "{a:-1}", "{a:+1}", "{a: 1}",
                 "{a:\uff11}", "{a,b:0}", "{a:1,b**}", "{ a}", "{a }", "{a, b}", "{a}{=b}", "x{a}y{b c}"]:  # fmt: skip
        w.read(cases, f, "fault", "uri-template", text)
    for pair in lead_pairs(is_ucschar_or_iprivate):
        w.read(cases, f, "lead", "uri-template", pair + "{a}")
        w.read(cases, f, "lead", "uri-template", pair + "{a")


def uri_template_options(w: Writer) -> None:
    f = "uri-template-options"
    cases = w.family(
        f,
        "A template parser's one option, max_level, against templates of each of RFC 6570 section"
        " 1.2's levels, after the grammar, and refused outside 1 to 4.",
    )
    texts = ["", "a", "{a}", "x{a}y", "{+a}", "{#a}", "{a,b}", "{+a,b}", "{.a}", "{/a}", "{;a}", "{?a}", "{&a}",
             "{a:1}", "{a*}", "{+a*}", "{a}{+b}", "{a}{.b}", "{a}{b*}", "{a", "{=a}", "{a:0}"]  # fmt: skip
    for level in range(1, 5):
        for text in texts:
            w.read(cases, f, f"max-level-{level}", "uri-template", text, {"max_level": level})
    for level in [-1, 0, 5, 9999]:
        w.refuse_options(cases, f, "refused", "uri-template", {"max_level": level})


OPERATORS = ["", "+", "#", ".", "/", ";", "?", "&"]
EXPANSION_VALUES = {
    "string": "value",
    "empty": "",
    "reserved": "a/b?c#d=e&f;g,h",
    "spaced": "Hello World!",
    "percent": "50%",
    "triplet": "%2F%2f",
    "not-triplet": "%zz%2",
    "unicode": "\u00e9\u20ac\U0001d11e",
    "private": "\ue000",
    "list": ["red", "green", "blue"],
    "list-one": ["one"],
    "list-empty-member": ["a", "", "b"],
    "list-reserved": ["a/b", "c,d"],
    "map": [("semi", ";"), ("dot", "."), ("comma", ",")],
    "map-empty-value": [("a", "1"), ("b", "")],
    "map-reserved-key": [("a b", "c/d"), ("e,f", "g")],
    "empty-list": [],
}


def uri_template_expansion(w: Writer) -> None:
    f = "uri-template-expansion"
    cases = w.family(
        f,
        "Templates expanded (RFC 6570 section 3): each operator over a string, an empty one, a list"
        " and a map, exploded and not, prefixes, percent-encoding, undefined variables and refusals.",
    )
    for op in OPERATORS:
        group = "op-" + {"": "none", "+": "plus", "#": "hash", ".": "dot", "/": "slash", ";": "semicolon",
                         "?": "query", "&": "ampersand"}[op]  # fmt: skip
        for value in EXPANSION_VALUES.values():
            for star in ["", "*"]:
                w.expand(cases, f, group, "{" + op + "v" + star + "}", {"v": value})
        w.expand(cases, f, group, "X{" + op + "u}Y", {})
        w.expand(cases, f, group, "{" + op + "x,u,y}", {"x": "1024", "y": "768"})
        w.expand(cases, f, group, "{" + op + "u,x}", {"x": "1024"})
        w.expand(cases, f, group, "{" + op + "x,e,y}", {"x": "1024", "e": "", "y": "768"})
        w.expand(cases, f, group, "{" + op + "l*,m*}", {"l": ["a", "b"], "m": [("k", "v")]})
    # A list of one empty member writes the name and `=`, as the ports answer it. RFC 6570 section
    # 3.2.7's example writes `;empty` for an empty string, and Appendix A's `ifemp` for `;` is
    # empty, which could be read as `;l` here too.
    w.expand(cases, f, "list-one-empty-member", "{;l}", {"l": [""]})
    for template, value in [("{v:1}", "value"), ("{v:5}", "value"), ("{v:6}", "value"), ("{v:9999}", "value"),
                            ("{v:1}", "\u00e9x"), ("{v:2}", "\u00e9x"), ("{v:1}", "\U0001d11ex"),
                            ("{v:2}", "\u20ac\U0001d11ex"), ("{v:1}", ""), ("{+v:2}", "a/b"), ("{#v:2}", "a/b"),
                            ("{+v:2}", "ab%2F"), ("{v:3}", "a b"), ("{;v:2}", "value"), ("{?v:2}", "value"),
                            ("{?v:2}", ""), ("{;v:2}", ""), ("{.v:2,v}", "value"), ("{/v:1,v:2,v:3}", "value"),
                            ("{+v:3}", "%2Fab"), ("{+v:2}", "%2Fab"), ("{+v:1}", "%2F"), ("{#v:4}", "a%2Fb"),
                            ("{+v:3}", "a%2F"), ("{v:3}", "%2Fab")]:  # fmt: skip
        w.expand(cases, f, "prefix", template, {"v": value})
    for template in [
        "{v:1}",
        "{+v:1}",
        "{#v:1}",
        "{.v:1}",
        "{/v:1}",
        "{;v:1}",
        "{?v:1}",
        "{&v:1}",
        "{x,v:2}",
    ]:
        for value in [["a", "b"], [("k", "v")]]:
            w.expand(cases, f, "prefix-of-composite", template, {"v": value, "x": "x"})
    for template in ["{v:1}", "{?v:1}", "{x,v:2}"]:
        w.expand(cases, f, "prefix-of-undefined", template, {"v": [], "x": "x"})
    for template, value in [("{v}", [0x61, 0xD800]), ("{+v}", [0xDC00]), ("{?v}", [0x61, 0xDFFF, 0x62]),
                            ("{x}{v}", [0xD800]), ("{v:1}", [0x61, 0xD800]), ("{v:2}", [0x61, 0xD800])]:  # fmt: skip
        w.expand(cases, f, "not-unicode", template, {"v": "".join(map(chr, value)), "x": "x"})
    for template in [
        "caf\u00e9{v}",
        "x%20y{v}%7e",
        "\ue000{v}",
        "\U0001d11e{v}",
        "[{v}]",
        "a{v}b{v}c",
        "{v}{v}",
    ]:
        w.expand(cases, f, "literal", template, {"v": "x y"})
    for template, variables in [("{Some%20Thing}", {"Some%20Thing": "a"}), ("{?Some%20Thing}", {"Some%20Thing": "a"}),
                                ("{?a.b}", {"a.b": "c"}), ("{A}{a}", {"A": "1", "a": "2"}),
                                ("{?a,a}", {"a": "1"})]:  # fmt: skip
        w.expand(cases, f, "name", template, variables)
    # Each octet that begins a character, in a template, in a value and in one cut after it.
    for literal, pair in zip(lead_pairs(is_ucschar_or_iprivate), lead_pairs(), strict=True):
        w.expand(cases, f, "lead", literal + "{v}{+v:1}", {"v": pair})


# Hosts and ports


def host_port(w: Writer) -> None:
    f = "host-port"
    cases = w.family(
        f,
        "A host and port (RFC 3986 sections 3.2.2 and 3.2.3): each form of host, with a port, an"
        " empty one and none, leading zeros, and each fault, the delimiters before the host and port.",
    )
    for text in ["example.com", "example.com:80", "Example.COM:8080", "b\u00fccher.example:443",
                 "xn--bcher-kva.example:443", "localhost:0", "localhost:65535", "a:1", "3com.example:21",
                 "192.0.2.1", "192.0.2.1:80", "0.0.0.0:0", "[::1]", "[::1]:443", "[::]:0",
                 "[2001:DB8:0:0:0:0:0:1]:8080", "[::ffff:192.0.2.1]:80", "[::ffff:c000:201]", "example.com:",
                 "[::1]:", "192.0.2.1:", "example.com:0080", "example.com:00000000000000000000080",
                 "example.com:065535", "example.com:00", "[1:2:3:4:5:6:7:8]:9"]:  # fmt: skip
        w.read(cases, f, "accepted", "host-port", text)
    for text in ["[", "[::1", "[::1:80", "[:80", "[]", "[]:80", "[::1]x", "[::1]]", "[::1] :80", "[::1]:80:90",
                 "[::1]:[80]", "]", "]:80", "example.com]:80", "a[::1]:80", "[::g]:80", "[1::2::3]:80",
                 "[192.0.2.1]:80", "[[::1]]:80", "::1", "::1:80", "::", "2001:db8::1", "2001:db8::1:443",
                 "fe80::1", "example.com:80:90", "a:b:c", "example.com::80", "user:pass@example.com:80",
                 "http://example.com", "user@example.com:80", "user@example.com", "example.com/path:80",
                 "example.com:80/", "example.com:80?", "example.com:8o", "example.com:+80", "example.com:-1",
                 "example.com: 80", "example.com:80 ", " example.com:80", "example.com:\uff18\uff10",
                 "example.com:0x50", "example.com:80\U0001f600", "192.0.2.256:80", "1.2.3:80", "01.2.3.4:80",
                 "1.2.3.4.5:80", "example.com.:80", "ex%41mple.com:80", "-a.example:80", "a..b:80",
                 "_a.example:80", "a b:80", "\U0001f600.example:80", "example.123:80", "\u00e9:x",
                 "B\u00dcCHER.example:80", "fe80::1%eth0", "example.com:99999x", "example.com:65536 "]:  # fmt: skip
        w.read(cases, f, "refused", "host-port", text)
    for total in [253, 254]:
        name = ".".join(["a" * 63] * 3 + ["a" * (total - 3 * 64)])
        for port in ["", ":80"]:
            w.read(cases, f, "name-length", "host-port", name + port)
    # An index past a character beyond U+FFFF.
    for text in ["\U00020bb7.example:8a", "\U00020bb7.example:65536", "\U00020bb7.example:80:90",
                 "\U00020bb7.ex_mple:80", "\U0001f600[::1]:80:"]:  # fmt: skip
        w.read(cases, f, "wide-index", "host-port", text)
    for name in lead_names():
        w.read(cases, f, "lead", "host-port", name + ":80")
        w.read(cases, f, "lead", "host-port", name + ":8a")


def choice_host_port(w: Writer) -> None:
    f = "choice-host-port"
    cases = w.family(
        f,
        "Hosts and ports RFC 3986 reads and the library refuses, by the owner's ruling: an empty"
        " host, an IPvFuture literal, a zone identifier, and a port above 65535.",
    )
    for text in ["", ":", ":80", ":0", "[v1.x]", "[v1.x]:80", "[V7.host]:443", "[v1.fe80::1]:80",
                 "[fe80::1%25eth0]:80", "[fe80::1%eth0]", "[fe80::1%]", "example.com:65536",
                 "example.com:99999", "example.com:065536", "example.com:4294967296", "example.com:4294967376",
                 "example.com:99999999999999999999", "[::1]:65536", "192.0.2.1:70000"]:  # fmt: skip
        w.read(cases, f, "refused", "host-port", text)


def host_port_options(w: Writer) -> None:
    f = "host-port-options"
    cases = w.family(
        f,
        "A host-and-port parser's options: refuse_idn and refuse_no_port, which narrow the grammar"
        " and refuse as syntax, and min_port and max_port, judged after it; alone and together, and"
        " the bounds refused outside 0 to 65535.",
    )
    texts = ["example.com", "example.com:", "example.com:0", "example.com:80", "example.com:1023",
             "example.com:1024", "example.com:8080", "example.com:65535", "b\u00fccher.example:8080",
             "xn--bcher-kva.example", "192.0.2.1:443", "[::1]", "[::1]:1024", "example.com:x", ":80"]  # fmt: skip
    for opts in [{"refuse_idn": True}, {"refuse_idn": False}, {"refuse_no_port": True}, {"refuse_no_port": False},
                 {"min_port": 1024}, {"max_port": 1023}, {"min_port": 1024, "max_port": 8080},
                 {"min_port": 80, "max_port": 80}, {"min_port": 0, "max_port": 65535},
                 {"refuse_idn": True, "min_port": 1024}, {"refuse_no_port": True, "min_port": 1024},
                 {"refuse_idn": True, "refuse_no_port": True, "max_port": 1023}]:  # fmt: skip
        for text in texts:
            w.read(cases, f, "options", "host-port", text, opts)
    # The edges of refuse_idn and refuse_no_port: a later label's start, an A-label in upper case,
    # the host before a port's characters and its absence, the delimiters before the host, a name
    # too long, an IP literal and an IPv4 address with and without a port, 'host:', an empty host,
    # and a port's characters and value after its absence. Each beside the options false.
    for text in ["a.b\u00fccher:80", "XN--BCHER-KVA.example:80", "b\u00fccher.example:x",
                 "b\u00fccher.example:99999", "b\u00fccher.example:", "b\u00fccher:a:b", "[\u00fc",
                 "a_b.b\u00fccher:80", "b\u00fccher." + ("a" * 63 + ".") * 4 + "a", "[::1]:", "[::1]:80",
                 "192.0.2.1", "192.0.2.1:", "192.0.2.1:80", "example.com:x", ":", "", "example.com:99999",
                 "a_b", "[::1]x", "a:b:c", "[v1.x]:80", "a.b:1", "ab--c.example:80", "a.xn--bcher-kva:80"]:  # fmt: skip
        for opts in [{"refuse_idn": True}, {"refuse_no_port": True}, {"refuse_idn": True, "refuse_no_port": True},
                     {"refuse_idn": False, "refuse_no_port": False}]:  # fmt: skip
            w.read(cases, f, "edges", "host-port", text, opts)
    for opts in [{"min_port": -1}, {"min_port": 65536}, {"max_port": -1}, {"max_port": 65536},
                 {"min_port": 8080, "max_port": 1024}, {"min_port": 1, "max_port": 0}]:  # fmt: skip
        w.refuse_options(cases, f, "refused", "host-port", opts)


# Values written under options

# The options of an address's parser, each beside the addresses it is asked at: each network's
# first and last address and the ones either side, every member of a list and the gaps between
# them, a list out of order and one naming a network twice, the two options together where each
# refuses and where both do, a network of host bits set, and an empty excluding.
ADDRESS_WRITES = {
    "ipv4": [
        ({"within": ["10.0.0.0/8"]}, ["9.255.255.255", "10.0.0.0", "10.255.255.255", "11.0.0.0"]),
        ({"excluding": ["10.0.0.0/8"]}, ["9.255.255.255", "10.0.0.0", "10.255.255.255", "11.0.0.0"]),
        ({"within": ["10.0.0.0/8", "192.0.2.0/24"]},
         ["9.255.255.255", "10.0.0.0", "10.255.255.255", "11.0.0.0", "172.16.0.1", "192.0.1.255", "192.0.2.0",
          "192.0.2.255", "192.0.3.0"]),
        ({"excluding": ["10.0.0.0/8", "192.0.2.0/24"]},
         ["9.255.255.255", "10.0.0.0", "10.255.255.255", "11.0.0.0", "172.16.0.1", "192.0.1.255", "192.0.2.0",
          "192.0.2.255", "192.0.3.0"]),
        ({"within": ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"]},
         ["10.0.0.0", "10.255.255.255", "11.0.0.0", "172.15.255.255", "172.16.0.0", "172.31.255.255", "172.32.0.0",
          "192.167.255.255", "192.168.0.0", "192.168.255.255", "192.169.0.0"]),
        ({"within": ["192.0.2.0/24", "10.0.0.0/8"]}, ["10.0.0.0", "11.0.0.0", "192.0.2.255", "192.0.3.0"]),
        ({"within": ["10.0.0.0/8", "10.0.0.0/8"]}, ["10.0.0.0", "10.255.255.255", "11.0.0.0"]),
        ({"excluding": ["10.0.0.0/8", "10.0.0.0/8"]}, ["10.0.0.0", "10.255.255.255", "11.0.0.0"]),
        ({"within": ["10.0.0.0/8"], "excluding": ["10.255.0.0/16"]},
         ["10.0.0.0", "10.254.255.255", "10.255.0.0", "10.255.255.255", "11.0.0.0"]),
        ({"within": ["10.0.0.0/8"], "excluding": ["0.0.0.0/0"]}, ["10.0.0.1", "11.0.0.0"]),
        ({"within": ["0.0.0.0/0"]}, ["0.0.0.0", "255.255.255.255"]),
        ({"excluding": ["0.0.0.0/0"]}, ["0.0.0.0", "255.255.255.255"]),
        ({"within": ["10.1.2.3/32"]}, ["10.1.2.2", "10.1.2.3", "10.1.2.4"]),
        ({"excluding": ["10.1.2.3/32"]}, ["10.1.2.2", "10.1.2.3", "10.1.2.4"]),
        ({"within": ["10.1.2.0/8"]}, ["9.255.255.255", "10.0.0.0", "10.255.255.255", "11.0.0.0"]),
        ({"excluding": []}, ["10.0.0.1"]),
        ({"within": ["10.0.0.0/8"], "excluding": []}, ["10.0.0.1", "11.0.0.0"]),
        ({"excluding": ["192.0.2.0/24", "10.0.0.0/8"]}, ["10.0.0.0", "11.0.0.0", "192.0.2.255", "192.0.3.0"]),
        ({"excluding": ["10.1.2.0/8"]}, ["9.255.255.255", "10.0.0.0", "10.255.255.255", "11.0.0.0"]),
    ],
    "ipv6": [
        ({"within": ["2001:db8::/32"]},
         ["2001:db7:ffff:ffff:ffff:ffff:ffff:ffff", "2001:db8::", "2001:db8:ffff:ffff:ffff:ffff:ffff:ffff",
          "2001:db9::"]),
        ({"excluding": ["2001:db8::/32"]},
         ["2001:db7:ffff:ffff:ffff:ffff:ffff:ffff", "2001:db8::", "2001:db8:ffff:ffff:ffff:ffff:ffff:ffff",
          "2001:db9::"]),
        ({"within": ["2001:db8::/32", "fe80::/10"]},
         ["2001:db7:ffff:ffff:ffff:ffff:ffff:ffff", "2001:db8::", "2001:db8:ffff:ffff:ffff:ffff:ffff:ffff",
          "2001:db9::", "::1", "fe7f:ffff:ffff:ffff:ffff:ffff:ffff:ffff", "fe80::",
          "febf:ffff:ffff:ffff:ffff:ffff:ffff:ffff", "fec0::"]),
        ({"excluding": ["2001:db8::/32", "fe80::/10"]},
         ["2001:db7:ffff:ffff:ffff:ffff:ffff:ffff", "2001:db8::", "2001:db8:ffff:ffff:ffff:ffff:ffff:ffff",
          "2001:db9::", "::1", "fe7f:ffff:ffff:ffff:ffff:ffff:ffff:ffff", "fe80::",
          "febf:ffff:ffff:ffff:ffff:ffff:ffff:ffff", "fec0::"]),
        ({"within": ["fe80::/10", "2001:db8::/32"]}, ["2001:db8::", "2001:db9::", "febf:ffff:ffff:ffff:ffff:ffff:ffff:ffff",
                                                     "fec0::"]),
        ({"within": ["2001:db8::/32", "2001:db8::/32"]}, ["2001:db8::", "2001:db9::"]),
        ({"excluding": ["2001:db8::/32", "2001:db8::/32"]}, ["2001:db8::", "2001:db9::"]),
        ({"within": ["2001:db8::/32"], "excluding": ["2001:db8:1::/48"]},
         ["2001:db8::", "2001:db8:0:ffff:ffff:ffff:ffff:ffff", "2001:db8:1::", "2001:db8:1:ffff:ffff:ffff:ffff:ffff",
          "2001:db8:2::", "2001:db9::"]),
        ({"within": ["2001:db8::/32"], "excluding": ["::/0"]}, ["2001:db8::1", "::1"]),
        ({"within": ["::/0"]}, ["::", "ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff"]),
        ({"excluding": ["::1/128"]}, ["::", "::1", "::2"]),
        ({"within": ["::ffff:0:0/96"]}, ["::fffe:ffff:ffff", "::ffff:0.0.0.0", "::ffff:255.255.255.255", "::1:0:0:0"]),
        ({"within": ["2001:db8::1/32"]}, ["2001:db8::", "2001:db9::"]),
        ({"excluding": []}, ["2001:db8::1"]),
        ({"within": ["2001:db8::/32"], "excluding": []}, ["2001:db8::1", "::1"]),
        ({"within": ["::1/128"]}, ["::", "::1", "::2"]),
        ({"excluding": ["fe80::/10", "2001:db8::/32"]}, ["2001:db8::", "2001:db9::", "febf:ffff:ffff:ffff:ffff:ffff:ffff:ffff",
                                                        "fec0::"]),
        ({"excluding": ["2001:db8::1/32"]}, ["2001:db8::", "2001:db9::"]),
    ],
}  # fmt: skip

# The options of a network's parser, each beside the networks it is asked at, of the same kinds as
# an address's, and the rule of zero host bits alone at the first and the last bit past a prefix.
NETWORK_WRITES = {
    "cidr4-network": [
        (None, ["10.0.0.0/8", "10.0.0.1/8", "10.128.0.0/8", "10.0.0.0/7", "11.0.0.0/7", "11.0.0.0/8",
                "192.0.2.128/25", "192.0.2.128/24", "192.0.2.1/31", "192.0.2.2/31", "192.0.2.1/32", "0.0.0.0/0",
                "0.0.0.1/0", "128.0.0.0/0", "128.0.0.0/1", "64.0.0.0/1", "255.255.255.255/32",
                "255.255.255.254/31", "255.255.255.255/31"]),
        ({"min_prefix": 8}, ["10.0.0.0/7", "10.0.0.0/8", "10.0.0.0/9", "10.0.0.0/32", "0.0.0.0/0"]),
        ({"max_prefix": 16}, ["10.0.0.0/15", "10.0.0.0/16", "10.0.0.0/17", "10.0.0.0/32", "0.0.0.0/0"]),
        ({"min_prefix": 8, "max_prefix": 8}, ["10.0.0.0/7", "10.0.0.0/8", "10.0.0.0/9"]),
        ({"min_prefix": 0, "max_prefix": 32}, ["0.0.0.0/0", "10.0.0.1/32"]),
        ({"min_prefix": 32}, ["10.0.0.0/31", "10.0.0.1/32"]),
        ({"max_prefix": 0}, ["0.0.0.0/0", "0.0.0.0/1"]),
        ({"within": ["10.0.0.0/8"]},
         ["10.0.0.0/8", "10.0.0.0/7", "10.0.0.0/9", "10.128.0.0/9", "10.255.255.255/32", "9.255.255.255/32",
          "11.0.0.0/32", "11.0.0.0/8", "0.0.0.0/0"]),
        ({"within": ["10.0.0.0/8", "192.0.2.0/24"]},
         ["10.1.0.0/16", "192.0.2.128/25", "192.0.2.0/24", "192.0.2.0/23", "172.16.0.0/12", "192.0.3.0/24",
          "10.0.0.0/7"]),
        ({"within": ["192.0.2.0/24", "10.0.0.0/8"]}, ["10.1.0.0/16", "192.0.2.0/24", "172.16.0.0/12"]),
        ({"within": ["10.0.0.0/8", "10.0.0.0/8"]}, ["10.0.0.0/8", "11.0.0.0/8"]),
        ({"excluding": ["10.255.0.0/16"]},
         ["10.0.0.0/8", "10.255.0.0/16", "10.255.128.0/17", "10.254.0.0/16", "10.0.0.0/9", "10.128.0.0/9",
          "11.0.0.0/8", "0.0.0.0/0", "10.255.255.255/32", "10.254.255.255/32", "11.0.0.0/32"]),
        ({"excluding": ["10.0.0.0/8", "192.0.2.0/24"]},
         ["172.16.0.0/12", "192.0.2.0/25", "10.0.0.0/32", "128.0.0.0/1", "0.0.0.0/1", "11.0.0.0/8",
          "192.0.3.0/24", "192.0.0.0/23", "192.0.0.0/22"]),
        ({"excluding": ["10.0.0.0/8", "10.0.0.0/8"]}, ["10.0.0.0/8", "11.0.0.0/8"]),
        ({"within": ["10.0.0.0/8", "192.0.2.0/24"], "excluding": ["10.255.0.0/16"]},
         ["10.255.1.0/24", "192.0.2.0/24", "11.0.0.0/8", "10.0.0.0/8", "10.0.0.0/9"]),
        ({"within": ["10.1.2.0/8"]}, ["10.0.0.0/8", "11.0.0.0/8"]),
        ({"excluding": ["10.1.2.3/8"]}, ["10.0.0.0/32", "11.0.0.0/8"]),
        ({"excluding": []}, ["10.0.0.0/8"]),
        ({"within": ["10.0.0.0/8"], "excluding": []}, ["10.0.0.0/8", "192.0.2.0/24"]),
        ({"min_prefix": 25}, ["10.0.0.1/24"]),
        ({"min_prefix": 25, "within": ["192.0.2.0/24"]}, ["10.0.0.0/24"]),
        ({"max_prefix": 8, "within": ["192.0.2.0/24"]}, ["10.0.0.0/24"]),
        ({"within": ["192.0.2.0/24"], "excluding": ["10.0.0.0/24"]}, ["10.0.0.0/24"]),
        ({"max_prefix": 8, "excluding": ["10.0.0.0/24"]}, ["10.0.0.0/24"]),
        ({"excluding": ["10.0.0.0/8"]}, ["10.0.0.1/24"]),
    ],
    "cidr6-network": [
        (None, ["2001:db8::/32", "2001:db8::1/32", "2001:db8:8000::/32", "2001:db8::/31", "2001:db9::/31",
                "2001:db8::1/128", "::/0", "::1/0", "8000::/1", "4000::/1",
                "ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff/128", "ffff:ffff:ffff:ffff:ffff:ffff:ffff:fffe/127",
                "ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff/127", "::ffff:192.0.2.0/120", "::ffff:192.0.2.1/120"]),
        ({"min_prefix": 32, "max_prefix": 48}, ["2001:db8::/31", "2001:db8::/32", "2001:db8::/48", "2001:db8::/49"]),
        ({"min_prefix": 128}, ["2001:db8::/127", "2001:db8::1/128"]),
        ({"max_prefix": 0}, ["::/0", "::/1"]),
        ({"within": ["2001:db8::/32"]},
         ["2001:db8::/32", "2001:db8::/31", "2001:db8:ffff::/48", "2001:db8:ffff:ffff:ffff:ffff:ffff:ffff/128",
          "2001:db7:ffff:ffff:ffff:ffff:ffff:ffff/128", "2001:db9::/128", "::/0"]),
        ({"within": ["2001:db8::/32", "fe80::/10"]},
         ["2001:db8::/48", "fe80::/10", "fe80::/64", "febf:ffff:ffff:ffff::/64", "fec0::/10", "fe80::/9",
          "::1/128"]),
        ({"within": ["fe80::/10", "2001:db8::/32"]}, ["2001:db8::/48", "fe80::/64", "fec0::/10"]),
        ({"within": ["2001:db8::/32", "2001:db8::/32"]}, ["2001:db8::/32", "2001:db9::/32"]),
        ({"excluding": ["2001:db8:1::/48"]},
         ["2001:db8::/32", "2001:db8:1::/64", "2001:db8:2::/48", "2001:db8::/48", "2001:db8::/47",
          "2001:db8:1:ffff::/64", "2001:db8:0:ffff::/64", "::/0"]),
        ({"excluding": ["2001:db8:1::/48", "fe80::/10"]},
         ["fe80::/64", "2001:db8:2::/48", "fec0::/10", "::1/128", "2001:db8:1::/48"]),
        ({"excluding": ["2001:db8:1::/48", "2001:db8:1::/48"]}, ["2001:db8:1::/48", "2001:db8:2::/48"]),
        ({"within": ["2001:db8::/32"], "excluding": ["2001:db8:1::/48"]},
         ["2001:db8:1::/64", "2001:db8:2::/48", "2001:db9::/48"]),
        ({"within": ["::ffff:0:0/96"]}, ["::ffff:192.0.2.0/120", "::ffff:0.0.0.0/96", "::/96"]),
        ({"within": ["2001:db8::1/32"]}, ["2001:db8::/32", "2001:db9::/32"]),
        ({"excluding": []}, ["2001:db8::/32"]),
        ({"within": ["2001:db8::/32"], "excluding": []}, ["2001:db8::/32", "fe80::/10"]),
        ({"min_prefix": 99}, ["2001:db8::1/48"]),
        ({"min_prefix": 99, "within": ["fe80::/10"]}, ["2001:db8::/48"]),
        ({"max_prefix": 8, "within": ["fe80::/10"]}, ["2001:db8::/48"]),
        ({"within": ["fe80::/10"], "excluding": ["2001:db8::/48"]}, ["2001:db8::/48"]),
        ({"max_prefix": 8, "excluding": ["2001:db8::/48"]}, ["2001:db8::/48"]),
        ({"excluding": ["2001:db8::/32"]}, ["2001:db8::1/48"]),
    ],
}  # fmt: skip


# Host names and hosts and ports written under each option, by the texts their values are read
# from: refuse_idn false and true over names of ASCII, of an A-label and of a U-label, in any label;
# refuse_no_port false and true over a host with a port and with none, port 0 among them; each port
# bound at it, one inside and one past, alone and as a pair, a bound of 0 and of 65535; every host
# kind; and refuse_idn with each other option, the one order a value shows: no value breaks both
# refuse_no_port and a bound, and none both bounds of a pair that builds.
HOST_WRITES = {
    "host-name": [
        ({"refuse_idn": False}, ["example.com", "xn--bcher-kva.example", "a.b\u00fccher"]),
        ({"refuse_idn": True}, ["example.com", "a", "a-b.c-d", "xn--bcher-kva.example", "a.b\u00fccher",
                                "\u4f8b\u3048.\u30c6\u30b9\u30c8", "b\u00fccher.a.b"]),
    ],
    "host-port": [
        ({"refuse_idn": False}, ["b\u00fccher.example:80", "b\u00fccher.example"]),
        ({"refuse_idn": True}, ["b\u00fccher.example:80", "b\u00fccher.example", "a.xn--bcher-kva:1",
                                "example.com:80", "example.com", "192.0.2.1:80", "[2001:db8::1]:443"]),
        ({"refuse_no_port": False}, ["example.com", "[2001:db8::1]"]),
        ({"refuse_no_port": True}, ["example.com", "example.com:0", "example.com:80", "192.0.2.1",
                                    "[2001:db8::1]", "[2001:db8::1]:0", "b\u00fccher.example"]),
        ({"min_port": 1024}, ["example.com:1023", "example.com:1024", "example.com:1025",
                              "example.com:65535", "example.com:0", "example.com"]),
        ({"max_port": 1023}, ["example.com:1022", "example.com:1023", "example.com:1024",
                              "example.com:0", "example.com:65535", "example.com"]),
        ({"min_port": 80, "max_port": 80}, ["example.com:79", "example.com:80", "example.com:81",
                                            "example.com"]),
        ({"min_port": 0}, ["example.com:0"]),
        ({"max_port": 65535}, ["example.com:65535"]),
        ({"min_port": 65535}, ["example.com:65534", "example.com:65535"]),
        ({"max_port": 0}, ["example.com:0", "example.com:1"]),
        ({"min_port": 0, "max_port": 65535}, ["example.com:0", "example.com:65535"]),
        ({"min_port": 1024, "max_port": 8080}, ["example.com:80", "example.com:1024", "example.com:8080",
                                                "example.com:9000", "192.0.2.1:1023", "192.0.2.1:8081",
                                                "[2001:db8::1]:1023", "[::ffff:192.0.2.1]:8080"]),
        ({"refuse_idn": True, "refuse_no_port": True}, ["b\u00fccher.example", "example.com",
                                                        "b\u00fccher.example:80"]),
        ({"refuse_idn": True, "min_port": 1024}, ["b\u00fccher.example:80", "example.com:80",
                                                  "b\u00fccher.example"]),
        ({"refuse_no_port": True, "max_port": 1023}, ["example.com", "example.com:1024", "example.com:1023"]),
        ({"refuse_idn": True, "refuse_no_port": True, "min_port": 1024, "max_port": 8080},
         ["b\u00fccher.example", "example.com", "example.com:80", "example.com:9000", "example.com:8080",
          "b\u00fccher.example:9000"]),
    ],
}  # fmt: skip


def writing_options(w: Writer) -> None:
    f = "writing-options"
    cases = w.family(
        f,
        "Values written under their format's options: addresses under within and excluding, and"
        " networks under the rule of zero host bits, min_prefix, max_prefix, within and excluding,"
        " each at its edges and either side, at every member of a list and between them, together"
        " and in the order judged; host names under refuse_idn; and hosts and ports under refuse_idn,"
        " refuse_no_port, min_port and max_port, each bound at it and either side, and refuse_idn"
        " judged first.",
    )
    for fmt, rows in ADDRESS_WRITES.items():
        for options, texts in rows:
            for text in texts:
                w.write_value(cases, f, fmt, fmt, ad.network(f"{text}/0")[0], options)
    for fmt, rows in NETWORK_WRITES.items():
        for options, texts in rows:
            for text in texts:
                w.write_value(cases, f, fmt, fmt, ad.network(text), options)
    for fmt, rows in HOST_WRITES.items():
        for options, texts in rows:
            for text in texts:
                read = scan(fmt, lc.code_points(text), {})
                assert read[0] == "accepted", (fmt, text, read)
                w.write_value(cases, f, fmt, fmt, read[1], options)


def choice_length_limit(w: Writer) -> None:
    f = "choice-length-limit"
    cases = w.family(
        f,
        "References, URI Templates and mailboxes of any dot-atom domain at the length limit and past"
        " it, by default, set lower, set higher and to its upper bound, and below and at a least"
        " length, of the format and not, in ASCII and beyond it, a length being code points, a lone"
        " surrogate one; and lengths that admit nothing.",
    )
    wide = ["\u00e9", "\u20ac", "\U0001f600", "\ud800", "\udc00"]
    # A text's beginning, the character that goes on, and one no text of the format holds.
    formats = {"uri-reference": ("s:/", "a", "<"), "iri-reference": ("s:/", "a", "<"),
               "uri-template": ("{a}", "b", "<"), "mailbox": ("a@", "b", "<")}  # fmt: skip
    for fmt, (n, greatest) in LIMITS.items():
        start, more, bad = formats[fmt]
        base = {"allow_dot_atom_domain": True} if fmt == "mailbox" else {}
        if fmt == "mailbox":
            wider = {**base, "allow_internationalized": True}

        def sized(length: int, character: str = "", count: int = 8, start=start, more=more) -> str:
            """A text of so many code points, its last characters ``count`` of ``character``."""
            end = character * count
            return start + more * (length - len(start) - len(end)) + end

        def add(group: str, text: str, options: dict, fmt: str = fmt) -> None:
            w.read(cases, f, f"{fmt}.{group}", fmt, text, options)

        for length in (n, n + 1):
            add("default", sized(length), base)
            for character in wide:
                add("default", sized(length, character, 200), base)
            # Not of the format as well, and refused for its length first.
            add("malformed", sized(length - 1) + bad, base)
            add("malformed", bad * length, base)
        for length in (greatest, greatest + 1):
            add("upper-bound", sized(length), {**base, "max_length": greatest})
            add("upper-bound", sized(length, "\u20ac"), {**base, "max_length": greatest})
        add("upper-bound", sized(n + 1), {**base, "max_length": n + 1})
        for length in (19, 20, 21):
            for character in ["", *wide]:
                options = {**base, "min_length": 20, "max_length": 20}
                add("set", sized(length, character, 3), options)
        for options, length in [({"min_length": 20}, 19), ({"min_length": 20}, 20), ({"max_length": 20}, 20),
                                ({"max_length": 20}, 21), ({"min_length": 20}, n + 1), ({"min_length": n}, n)]:  # fmt: skip
            add("set", sized(length), {**base, **options})
        for options, text in [({"min_length": 0}, ""), ({"min_length": 1}, ""), ({"max_length": 1}, ""),
                              ({"max_length": 2}, "abc"), ({"max_length": 3}, "a@b"), ({"max_length": 2}, "a@b")]:  # fmt: skip
            add("shortest", text, {**base, **options})
        if fmt == "mailbox":
            for length in (n, n + 1):
                for character in wide:
                    add("internationalized", sized(length, character, 200), wider)
            for length in (19, 20, 21):
                for character in wide:
                    add(
                        "internationalized",
                        sized(length, character, 3),
                        {**wider, "min_length": 20, "max_length": 20},
                    )
        else:
            for text, options in [("", {"max_length": 0}), ("a", {"max_length": 0}),
                                  ("", {"min_length": 0, "max_length": 0})]:  # fmt: skip
                add("shortest", text, options)
        for options in [{"min_length": -1}, {"max_length": -1}, {"max_length": greatest + 1},
                        {"min_length": 3, "max_length": 2}, {"min_length": n + 1},
                        {"min_length": greatest + 1, "max_length": greatest + 1}]:  # fmt: skip
            w.refuse_options(cases, f, f"{fmt}.refused", fmt, {**base, **options})
    for options in [{"max_length": 0}, {"min_length": 0, "max_length": 0}]:
        w.refuse_options(
            cases, f, "mailbox.refused", "mailbox", {"allow_dot_atom_domain": True, **options}
        )
    # A mailbox whose domain is a host name is bounded by its standards, and takes neither option.
    for options in [{"max_length": 100}, {"min_length": 1}, {"allow_dot_atom_domain": False, "max_length": 100},
                    {"allow_internationalized": True, "max_length": 1024}]:  # fmt: skip
        w.refuse_options(cases, f, "mailbox.standard", "mailbox", options)
    # The length is judged before the form, and the form before every other option.
    for text in ["s:/aaa#f", "s:/aaa#", "s:/a<", "a#f", "s:/aaaa#f"]:
        options = {"min_length": 5, "max_length": 8, "schemes": ["t"], "refuse_fragment": True}
        w.read(cases, f, "uri-reference.first", "uri-reference", text, options)
    for text in ["{+a}{a:1}", "{+a}{a:1", "{+a}a", "{+a}{a:10}"]:
        options = {"min_length": 8, "max_length": 9, "max_level": 1}
        w.read(cases, f, "uri-template.first", "uri-template", text, options)
    # Octets that are no UTF-8, each maximal subpart one of the length, whether or not it begins a
    # character.
    e_acute = "\u00e9".encode()
    for fmt, start in [("uri-reference", b"s:/"), ("iri-reference", b"s:/"), ("mailbox", b"a@")]:
        base = {"allow_dot_atom_domain": True} if fmt == "mailbox" else {}
        n = LIMITS[fmt][0]
        for count in (n, n + 1):
            for text in [start.ljust(count - 1, b"a") + b"\xbf", b"\xbf" * count]:
                w.read_octets(cases, f, f"{fmt}.octets", fmt, text, base)
        for count in (19, 20, 21):
            options = {**base, "min_length": 20, "max_length": 20}
            for text in [start.ljust(count - 1, b"a") + b"\xbf", start.ljust(count - 2, b"a") + e_acute + b"\xbf",
                         b"\xbf" * count, b"\xff" * count]:  # fmt: skip
                w.read_octets(cases, f, f"{fmt}.octets", fmt, text, options)
    # Each character counts one, whichever octet begins it.
    every = "".join(lead_pairs(is_ucschar_or_iprivate))
    for fmt, start, options in [("iri-reference", "?", {}), ("uri-template", "", {}), ("mailbox", "a@", MODES[3])]:  # fmt: skip
        n = len(start + every)
        for greatest in (n, n - 1):
            w.read(cases, f, f"{fmt}.lead", fmt, start + every, {**options, "max_length": greatest})


if __name__ == "__main__":
    lc.main_write(HERE, families)
