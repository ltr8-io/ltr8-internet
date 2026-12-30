"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, and
that the suite and the disputed cases are as ``write_cases.py`` writes them. Exits 1 on any fault,
naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
import sys
import unicodedata
from pathlib import Path

# The newest Unicode version whose answers the checker's own data, Python's unicodedata, verifies:
# the README's ceiling, below which the checker refuses to run. It is judged before the tools are
# imported, so that an older Python is told what it lacks, not failing on what it cannot read.
CEILING = (15, 1)
PYTHON = (3, 13)
UNICODE = tuple(map(int, unicodedata.unidata_version.split(".")[:2]))
if sys.version_info < PYTHON or UNICODE < CEILING:
    sys.exit(
        f"check.py needs Python {PYTHON[0]}.{PYTHON[1]} or later, whose Unicode data is at least"
        f" {CEILING[0]}.{CEILING[1]}, the README's ceiling; this is Python"
        f" {sys.version_info[0]}.{sys.version_info[1]}, with Unicode {unicodedata.unidata_version}"
    )

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import addresses as ad  # noqa: E402
import ltr8cases as lc  # noqa: E402
import templates as tp  # noqa: E402
import write_cases  # noqa: E402


def a_network_list(v):
    """A list of networks' texts, each read as ``cidr4`` reads it, or ``cidr6`` where it holds a
    ``:``: an option's network that is none would make a case of the options refused for no reason
    the README states."""
    fault = lc.strings()(v)
    if fault:
        return fault
    for text in v:
        fmt = "cidr6" if ":" in text else "cidr4"
        if ad.scan_cidr(fmt, [ord(c) for c in text])[0] != "accepted":
            return f"{text!r}, no network"
    return None


def other_family(case: dict) -> list[str]:
    """``other_family_network``: an option's network of the other family than the format's."""
    fmt, options = case.get("format", ""), case.get("options", {})
    v6 = fmt.startswith(("ipv6", "cidr6"))
    nets = [n for k in ("within", "excluding") for n in options.get(k, []) if isinstance(n, str)]
    return ["other_family_network"] if any((":" in n) != v6 for n in nets) else []


NETWORKS = a_network_list
ADDRESS = ["UNEXPECTED_CHARACTER", "UNEXPECTED_END", "LEADING_ZERO", "OCTET_ABOVE_255",
           "OCTET_COUNT"]  # fmt: skip
IPV6 = [*ADDRESS, "GROUP_TOO_LONG", "GROUP_COUNT", "SECOND_COMPRESSION"]
HOST_NAME = {r: r != "NAME_TOO_LONG" for r in [
    "EMPTY", "PERCENT_ENCODED", "TRAILING_DOT", "EMPTY_LABEL", "INTERNATIONALIZED_LABEL",
    "NOT_AN_A_LABEL", "LABEL_CHARACTER", "LABEL_HYPHEN", "RESERVED_HYPHENS", "NOT_NFC",
    "LEADING_COMBINING_MARK", "CHARACTER_NOT_PERMITTED", "LABEL_TOO_LONG", "LAST_LABEL_DIGIT",
    "BIDI_RULE", "NAME_TOO_LONG"]}  # fmt: skip
# A host takes no option, so no host is refused for ``refuse_idn``'s reason.
HOST = {r: i for r, i in HOST_NAME.items() if r != "INTERNATIONALIZED_LABEL"}
REFERENCE = ["NON_ASCII", "CHARACTER", "PERCENT_ENCODING", "PRIVATE_USE", "NOT_UCSCHAR",
             "UNCLOSED_IP_LITERAL", "AFTER_IP_LITERAL", "IPV6_ADDRESS", "IP_FUTURE", "PORT",
             "COLON_IN_FIRST_SEGMENT", "MISSING_SCHEME", "FRAGMENT"]  # fmt: skip
MAILBOX = {r: r not in ("LOCAL_PART_TOO_LONG", "DOMAIN_TOO_LONG") for r in [
    "MISSING_AT", "SECOND_AT", "EMPTY_LOCAL_PART", "EMPTY_DOMAIN", "EMPTY_ATOM", "CHARACTER",
    "LOCAL_PART_TOO_LONG", "DOMAIN", "DOMAIN_TOO_LONG"]}  # fmt: skip
PUNYCODE = ["TOO_LONG", "NOT_BASIC", "DIGIT", "TRUNCATED", "OVERFLOW", "CODE_POINT"]
TEMPLATE = ["LITERAL", "NOT_UCSCHAR", "PERCENT_ENCODING", "UNCLOSED_EXPRESSION",
            "RESERVED_OPERATOR", "VARIABLE_NAME", "MODIFIER"]  # fmt: skip
HOST_PORT = {r: r != "HOST_TOO_LONG" for r in [
    "UNCLOSED_IP_LITERAL", "AFTER_IP_LITERAL", "UNBRACKETED_IPV6", "HOST", "HOST_TOO_LONG",
    "MISSING_PORT", "PORT", "PORT_RANGE"]}  # fmt: skip
TEXT = lc.a_string()
LENGTHS = dict.fromkeys(write_cases.LENGTHS, lc.an_int(-lc.LARGEST))
LIMIT = frozenset({"max_length"})


def a_text(v):
    """A text value: a string, or exactly where it holds a lone surrogate, its code points."""
    return lc.text_fault(v)


def a_variable(v):
    """A variable's value: a text, a list of texts, or a list of pairs of texts, a map's."""
    if isinstance(v, str) or lc.is_code_points(v):
        return a_text(v)
    if not isinstance(v, list):
        return "no text, list or map"
    pairs = [m for m in v if isinstance(m, list) and not lc.is_code_points(m)]
    if pairs and len(pairs) != len(v):
        return "a list of texts and pairs at once"
    for m in v:
        if m in pairs:
            if len(m) != 2:
                return "a pair of other than two texts"
            fault = a_text(m[0]) or a_text(m[1])
        else:
            fault = a_text(m)
        if fault:
            return fault
    return None


def an_expansion(v):
    """A template and its variables: the template one ``uri-template`` reads, so that no case of
    an expansion is refused for its template's syntax."""
    fault = lc.an_object({"template": a_text, "variables": lambda x: None})(v)
    if fault:
        return fault
    if tp.scan_template(lc.code_points(v["template"]))[0] != "accepted":
        return "a template uri-template refuses"
    if not isinstance(v["variables"], dict):
        return "variables: no object"
    for name, value in v["variables"].items():
        fault = a_variable(value)
        if fault:
            return f"variables.{name}: {fault}"
    return None


# The checker's own means of a write, written from the README and sharing nothing with
# write_cases.py: an address's text by RFC 5952 section 4 over its groups, a network's bits held to
# its rule and its options by masks of integers, an EUI's octets in their pairs, and Punycode by
# Python's codec. Each returns for every value and every options, and raises nothing: a value of no
# shape of the format answers NO_VALUE, and options that make no parser NO_PARSER, which no case
# states, so that a case holding either is reported.

NO_PARSER = ("constraint", "options", None)
NO_VALUE = ("reason", "NO_VALUE")
DEC_OCTET = "(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])"
DOTTED_QUAD = re.compile(rf"{DEC_OCTET}(?:\.{DEC_OCTET}){{3}}")
PREFIX = re.compile(r"0|[1-9][0-9]{0,2}")


def octets_of(value, size: int) -> int | None:
    """The integer of a value's lower-case base16 octets, where it holds ``size`` of them."""
    if not isinstance(value, str) or not re.fullmatch(f"[0-9a-f]{{{2 * size}}}", value):
        return None
    return int(value, 16)


def quad(bits: int) -> str:
    return ".".join(str(bits >> shift & 0xFF) for shift in (24, 16, 8, 0))


def address_text(bits: int, width: int) -> str:
    """RFC 5952 section 4's text of an IPv6 address, or the dotted quad of an IPv4 one: each group
    in lower case with no leading zero, the longest run of two or more zero groups compressed, the
    first of two as long, and the last 32 bits a dotted quad under ``::ffff:0:0/96`` alone."""
    if width == 32:
        return quad(bits)
    groups = [bits >> (112 - 16 * i) & 0xFFFF for i in range(8)]
    tail = [quad(bits & 0xFFFFFFFF)] if bits >> 32 == 0xFFFF else []
    if tail:
        groups = groups[:6]
    best, at = (0, -1), 0
    while at < len(groups):
        end = at
        while end < len(groups) and groups[end] == 0:
            end += 1
        if end - at >= 2 and end - at > best[0]:
            best = (end - at, at)
        at = max(end, at + 1)
    words = [f"{g:x}" for g in groups] + tail
    if best[1] < 0:
        return ":".join(words)
    head, rest = words[: best[1]], words[best[1] + best[0] :]
    return ":".join(head) + "::" + ":".join(rest)


def a_network(text, width: int) -> tuple[int, int] | None:
    """The bits and prefix length of a network's text in an option, host bits kept, where it is a
    network of the family of ``width``, or None."""
    if not isinstance(text, str) or text.count("/") != 1:
        return None
    address, length = text.split("/")
    if not PREFIX.fullmatch(length) or int(length) > width:
        return None
    if width == 32:
        if not DOTTED_QUAD.fullmatch(address):
            return None
        return int.from_bytes(bytes(map(int, address.split("."))), "big"), int(length)
    if not address.isascii() or "%" in address or ":" not in address:
        return None
    try:
        return int(ipaddress.IPv6Address(address)), int(length)
    except ValueError:
        return None


def mask(length: int, width: int) -> int:
    return ((1 << length) - 1) << (width - length)


def networks_of(options: dict, name: str, width: int) -> list | bool | None:
    """The networks an option of ``name`` lists, None where it is unset, or False where it is no
    list of networks of the family."""
    if name not in options:
        return None
    texts = options[name]
    if not isinstance(texts, list):
        return False
    found = [a_network(t, width) for t in texts]
    return False if None in found else found


def address_write(octets: int):
    width = 8 * octets

    def write(value, options) -> tuple:
        bits = octets_of(value, octets)
        if bits is None:
            return NO_VALUE
        if not isinstance(options, dict) or set(options) - {"within", "excluding"}:
            return NO_PARSER
        within, excluding = (networks_of(options, n, width) for n in ("within", "excluding"))
        if within is False or excluding is False or within == []:
            return NO_PARSER
        if within is not None and not any(
            bits & mask(n, width) == net & mask(n, width) for net, n in within
        ):
            return ("constraint", "within", None)
        if any(bits & mask(n, width) == net & mask(n, width) for net, n in excluding or []):
            return ("constraint", "excluding", None)
        return ("written", address_text(bits, width))

    return write


def network_write(octets: int, parser: bool):
    """A network's text, its host bits as given; or, by its ``parser``, a network held to its rule,
    zero host bits, then ``min_prefix``, ``max_prefix``, ``within`` and ``excluding`` in that order:
    a subnet of a listed network, and one overlapping none."""
    width = 8 * octets
    names = {"min_prefix", "max_prefix", "within", "excluding"} if parser else set()

    def write(value, options) -> tuple:
        if not isinstance(value, dict) or set(value) != {"address", "prefix_length"}:
            return NO_VALUE
        bits, length = octets_of(value["address"], octets), value["prefix_length"]
        if bits is None or type(length) is not int or not 0 <= length <= width:
            return NO_VALUE
        if not isinstance(options, dict) or set(options) - names:
            return NO_PARSER
        lo, hi = options.get("min_prefix", 0), options.get("max_prefix", width)
        if any(type(b) is not int or not 0 <= b <= width for b in (lo, hi)) or lo > hi:
            return NO_PARSER
        within, excluding = (networks_of(options, n, width) for n in ("within", "excluding"))
        if within is False or excluding is False or within == []:
            return NO_PARSER
        text = f"{address_text(bits, width)}/{length}"
        if not parser:
            return ("written", text)
        if bits & ~mask(length, width) & ((1 << width) - 1):
            return ("constraint", "zero_host_bits", None)
        if length < lo:
            return ("constraint", "min_prefix", None)
        if length > hi:
            return ("constraint", "max_prefix", None)
        if within is not None and not any(
            length >= n and bits & mask(n, width) == net & mask(n, width) for net, n in within
        ):
            return ("constraint", "within", None)
        for net, n in excluding or []:
            shorter = mask(min(n, length), width)
            if bits & shorter == net & shorter:
                return ("constraint", "excluding", None)
        return ("written", text)

    return write


def eui_write(octets: int):
    def write(value, options) -> tuple:
        bits = octets_of(value, octets)
        if bits is None:
            return NO_VALUE
        if options != {}:
            return NO_PARSER
        return ("written", "-".join(value[i : i + 2].upper() for i in range(0, 2 * octets, 2)))

    return write


def punycode_write(value, options) -> tuple:
    """RFC 3492's Punycode of a text by Python's codec, in the manager's order: refused past 256
    code points, as a text of more than 256 is before any of it is encoded; then for a lone
    surrogate, whose Punycode every read refuses, before it is encoded; then past 256 code points
    of the Punycode made."""
    if lc.text_fault(value) or options != {}:
        return NO_VALUE if lc.text_fault(value) else NO_PARSER
    points = lc.code_points(value)
    if len(points) > 256:
        return ("reason", "TOO_LONG")
    if any(0xD800 <= p <= 0xDFFF for p in points):
        return ("reason", "CODE_POINT")
    try:
        text = "".join(map(chr, points)).encode("punycode").decode("ascii")
    except (UnicodeError, ValueError):
        return NO_VALUE
    if len(text) > 256:
        return ("reason", "TOO_LONG")
    return ("written", text)


LDH = re.compile(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?")


def name_text(value, options) -> tuple:
    """A host name's ``unicode``, where the value is one name in two forms: each label of
    ``ascii`` lower-case letters, digits and hyphens, the same in ``unicode``, or an A-label whose
    U-label there holds a character beyond ASCII and is what Python's codec encodes to its rest.
    Refused for ``INTERNATIONALIZED_LABEL`` under ``refuse_idn`` where a label is an A-label, whose
    U-label the write's text holds. Nothing of IDNA2008 is judged: a value is what a read made, and
    the writer reads each text back."""
    if not isinstance(value, dict) or set(value) != {"ascii", "unicode"}:
        return NO_VALUE
    ascii_, unicode_ = value["ascii"], value["unicode"]
    if not isinstance(ascii_, str) or not isinstance(unicode_, str):
        return NO_VALUE
    pairs = list(zip(ascii_.split("."), unicode_.split("."), strict=False))
    if ascii_.count(".") != unicode_.count(".") or not ascii_.isascii():
        return NO_VALUE
    for a, u in pairs:
        if not LDH.fullmatch(a):
            return NO_VALUE
        if not a.startswith("xn--"):
            if u != a:
                return NO_VALUE
            continue
        try:
            if u.isascii() or u.encode("punycode").decode("ascii") != a[4:]:
                return NO_VALUE
        except (UnicodeError, ValueError):
            return NO_VALUE
    if not isinstance(options, dict) or set(options) - {"refuse_idn"}:
        return NO_PARSER
    if type(options.get("refuse_idn", False)) is not bool:
        return NO_PARSER
    if options.get("refuse_idn") is True and any(a.startswith("xn--") for a, _ in pairs):
        return ("reason", "INTERNATIONALIZED_LABEL")
    return ("written", unicode_)


def host_text(value) -> str | None:
    """A host's text: a name's ``unicode``, the dotted quad, or RFC 5952's text with no brackets;
    None where the value is no host."""
    if not isinstance(value, dict) or value.get("kind") not in ("name", "ipv4", "ipv6"):
        return None
    kind = value["kind"]
    if kind == "name":
        name = {k: v for k, v in value.items() if k != "kind"}
        got = name_text(name, {})
        return got[1] if got[0] == "written" else None
    if set(value) != {"kind", "octets"}:
        return None
    width = 4 if kind == "ipv4" else 16
    bits = octets_of(value["octets"], width)
    return None if bits is None else address_text(bits, 8 * width)


def host_write(value, options) -> tuple:
    text = host_text(value)
    if text is None:
        return NO_VALUE
    return ("written", text) if options == {} else NO_PARSER


PORT_OPTIONS = {"refuse_idn", "refuse_no_port", "min_port", "max_port"}


def host_port_write(value, options) -> tuple:
    """A host's text, an IPv6 address in brackets, then ``:`` and the port where there is one;
    refused as the read of that text is: for ``HOST`` under ``refuse_idn`` where the host is a name
    with an A-label, then ``MISSING_PORT`` under ``refuse_no_port``, each a reason of the read, then
    for ``min_port`` and ``max_port``."""
    if not isinstance(value, dict) or not {"host"} <= set(value) <= {"host", "port"}:
        return NO_VALUE
    text, port = host_text(value["host"]), value.get("port")
    if text is None or ("port" in value and (type(port) is not int or not 0 <= port <= 65535)):
        return NO_VALUE
    if not isinstance(options, dict) or set(options) - PORT_OPTIONS:
        return NO_PARSER
    if any(type(options.get(n, False)) is not bool for n in ("refuse_idn", "refuse_no_port")):
        return NO_PARSER
    lo, hi = options.get("min_port", 0), options.get("max_port", 65535)
    if any(type(b) is not int or not 0 <= b <= 65535 for b in (lo, hi)) or lo > hi:
        return NO_PARSER
    host = value["host"]
    if host["kind"] == "ipv6":
        text = f"[{text}]"
    idn = host["kind"] == "name" and any(a.startswith("xn--") for a in host["ascii"].split("."))
    if options.get("refuse_idn") is True and idn:
        return ("reason", "HOST")
    if port is None:
        if options.get("refuse_no_port") is True:
            return ("reason", "MISSING_PORT")
        return ("written", text)
    if port < lo:
        return ("constraint", "min_port", None)
    if port > hi:
        return ("constraint", "max_port", None)
    return ("written", f"{text}:{port}")


# The formats whose write again of a value refused for a constraint this file judges, by its own
# reading of the value: the writer holds the others' (``write_cases.py``'s ``hold_rewrite``).
WRITTEN_AGAIN = {"ipv4", "ipv6", "cidr4-network", "cidr6-network"}


def value_of(fmt: str, text) -> object | None:
    """The value of a text of an address or a network, refused for a constraint on it, as the
    hub's ``write`` takes one: read with no option, host bits kept. None where it is none."""
    width = 32 if fmt in ("ipv4", "cidr4-network") else 128
    if not isinstance(text, str):
        return None
    if fmt in ("ipv4", "ipv6"):
        net = a_network(f"{text}/{width}", width)
        return None if net is None else f"{net[0]:0{width // 4}x}"
    net = a_network(text, width)
    if net is None:
        return None
    return {"address": f"{net[0]:0{width // 4}x}", "prefix_length": net[1]}


def write_faults(cases_dir: Path) -> list[str]:
    """What the shared checker cannot see of a write, held to the hub's ``write`` of each format
    that has one: an accepted case's ``written`` is the write of the value read under the case's
    options, and the value of a text refused for a constraint on it, written again under all the
    case's options, is refused for that constraint. A file that is no family's JSON is the shared
    checker's to report, and is passed over."""
    faults: list[str] = []
    for path in lc.family_files(cases_dir):
        try:
            cases = json.loads(path.read_text(encoding="ascii"))["cases"]
        except (ValueError, KeyError, TypeError, UnicodeDecodeError):
            continue
        for case in cases if isinstance(cases, list) else []:
            if not isinstance(case, dict) or "input" not in case:
                continue
            fmt = SPEC.formats.get(case.get("format"))
            if fmt is None or fmt.write is None or not fmt.writes:
                continue
            where = f"{path.stem}: case {case.get('id', '?')}"
            options = case.get("options", {})
            if "written" in case and "accepted" in case:
                got = fmt.write(case["accepted"], options)
                if got != ("written", case["written"]):
                    faults.append(f"{where}: written {case['written']!r}, where the hub's write"
                                  f" of the value read answers {got}")  # fmt: skip
            refused = case.get("refused")
            if fmt.name not in WRITTEN_AGAIN:
                continue
            if isinstance(refused, dict) and refused.get("constraint") in fmt.constraints:
                value = value_of(fmt.name, case["input"])
                got = fmt.write(value, options) if value is not None else NO_VALUE
                if got != ("constraint", refused["constraint"], None):
                    faults.append(f"{where}: refused for {refused['constraint']}, where the hub's"
                                  f" write of its value again answers {got}")  # fmt: skip
    return faults


# The four options that narrow a read, held by rules of their own, sharing no code with the scans: a
# text is its code points, or its octets where a case states octets, so that an index counts what
# the case counts and an octet past ASCII stands for a character beyond it.
REFUSES = ("refuse_idn", "refuse_no_port", "refuse_relative", "refuse_fragment")
SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:")


def units(case: dict) -> list[int] | None:
    given = case.get("input")
    if isinstance(given, str):
        return [ord(c) for c in given]
    if isinstance(given, list):
        return given
    return list(bytes.fromhex(case["octets"])) if isinstance(case.get("octets"), str) else None


def first_idn_label(t: list[int]) -> int | None:
    """The start of the first label beginning ``xn--`` in any case or holding a unit past ASCII."""
    start = 0
    for i in range(len(t) + 1):
        if i == len(t) or t[i] == ord("."):
            label = t[start:i]
            lead = bytes(c | 0x20 if 0x41 <= c <= 0x5A else c for c in label[:4] if c < 0x80)
            if any(c > 0x7F for c in label) or (len(label) >= 4 and lead == b"xn--"):
                return start
            start = i + 1
    return None


def refuse_faults(cases_dir: Path) -> list[str]:
    """Each refusal for one of the four reasons is at its place, and a text a read under the option
    accepts holds nothing the option refuses."""
    faults: list[str] = []
    for path in lc.family_files(cases_dir):
        try:
            cases = json.loads(path.read_text(encoding="ascii"))["cases"]
        except (ValueError, KeyError, TypeError, UnicodeDecodeError):
            continue
        for case in cases if isinstance(cases, list) else []:
            options = case.get("options") if isinstance(case, dict) else None
            t = units(case) if isinstance(options, dict) else None
            if t is None or not any(options.get(n) is True for n in REFUSES):
                continue
            refused = case.get("refused") if isinstance(case.get("refused"), dict) else {}
            reason, index = refused.get("reason"), refused.get("index")
            text = "".join(chr(c) if c < 0x80 else "\ufffd" for c in t)
            colon = -1 if text.startswith("[") else text.find(":")
            host = (
                text[: text.find("]") + 1]
                if text.startswith("[")
                else text[: len(text) if colon < 0 else colon]
            )
            port = text[len(host) + 1 :] if len(host) < len(text) else ""
            ends = [text.find(c) for c in "?#" if c in text]
            scheme = SCHEME.match(text[: min(ends, default=len(text))]) is not None
            idn = first_idn_label(
                [ord(c) if c < "\x80" else 0x80 for c in host]
                if case["format"] == "host-port"
                else t
            )
            if case["format"] == "host-port" and (
                host.startswith("[") or set(host) <= set("0123456789.")
            ):
                idn = None
            want = {
                "FRAGMENT": ("refuse_fragment", t.index(ord("#")) if ord("#") in t else None),
                "MISSING_SCHEME": ("refuse_relative", None if scheme else 0),
                "MISSING_PORT": ("refuse_no_port", len(t) if not port else None),
                "INTERNATIONALIZED_LABEL": ("refuse_idn", idn),
            }.get(reason)
            where = f"{path.stem}: case {case.get('id', '?')}"
            if want is not None and (options.get(want[0]) is not True or index != want[1]):
                faults.append(f"{where}: {reason} at {index}, where {want[0]} gives {want[1]}")
            if (
                reason == "HOST"
                and options.get("refuse_idn") is True
                and idn is not None
                and index > idn
            ):
                faults.append(
                    f"{where}: HOST at {index}, past the internationalized label at {idn}"
                )
            if "accepted" in case:
                held = {"refuse_fragment": "#" not in text, "refuse_relative": scheme,
                        "refuse_no_port": bool(port), "refuse_idn": idn is None}  # fmt: skip
                for name in (n for n in REFUSES if options.get(n) is True and not held[n]):
                    faults.append(f"{where}: accepted, where {name} refuses the text")
    return faults


def address(name: str, octets: int, reasons: list[str]) -> lc.Format:
    return lc.Format(
        name,
        writes=True,
        written=True,
        options={"within": NETWORKS, "excluding": NETWORKS},
        reasons=dict.fromkeys(reasons, True),
        octets=True,
        constraints=frozenset({"within", "excluding"}),
        value=lc.a_string(f"[0-9a-f]{{{2 * octets}}}"),
        options_refused=True,
        write=address_write(octets),
    )


def network(name: str, octets: int, parser: bool) -> lc.Format:
    """A network's text; or, by its ``parser``, a network held to its rule, ``zero_host_bits``, and
    to its options."""
    options = {"min_prefix": lc.an_int(-lc.LARGEST), "max_prefix": lc.an_int(-lc.LARGEST),
               "within": NETWORKS, "excluding": NETWORKS} if parser else {}  # fmt: skip
    return lc.Format(
        name,
        writes=True,
        written=True,
        octets=True,
        options=options,
        reasons=dict.fromkeys(["SLASH", "PREFIX_LENGTH", "PREFIX_ABOVE_WIDTH", "ADDRESS"], True),
        constraints=frozenset(options) | {"zero_host_bits"} if parser else frozenset(),
        value=lc.an_object(
            {
                "address": lc.a_string(f"[0-9a-f]{{{2 * octets}}}"),
                "prefix_length": lc.an_int(0, 8 * octets),
            }
        ),
        options_refused=parser,
        write=network_write(octets, parser),
    )


def eui(name: str, octets: int) -> lc.Format:
    return lc.Format(
        name,
        writes=True,
        written=True,
        octets=True,
        reasons=dict.fromkeys(["DIGIT", "SEPARATOR", "LENGTH"], True),
        value=lc.a_string(f"[0-9a-f]{{{2 * octets}}}"),
        write=eui_write(octets),
    )


def reference(name: str) -> lc.Format:
    options = LENGTHS | {
        "schemes": lc.strings(),
        "refuse_relative": lc.a_bool,
        "refuse_fragment": lc.a_bool,
    }
    fields = {
        "scheme": TEXT,
        "userinfo": TEXT,
        "host": TEXT,
        "host_kind": lc.a_string("reg-name|ipv4|ipv6|ip-future"),
        "port": lc.a_string("[0-9]*"),
        "path": TEXT,
        "query": TEXT,
        "fragment": TEXT,
        "relative": lc.a_bool,
    }
    return lc.Format(
        name,
        octets=True,
        options=options,
        reasons=dict.fromkeys(REFERENCE, True),
        constraints=frozenset(LENGTHS) | {"schemes"},
        defaults=LIMIT,
        value=lc.an_object(fields, frozenset(fields) - {"path", "relative"}),
        options_refused=True,
    )


NAME_VALUE = {"ascii": TEXT, "unicode": TEXT}
HOST_VALUE = lc.an_object(
    {**NAME_VALUE, "kind": lc.a_string("name|ipv4|ipv6"), "octets": lc.an_octet_string},
    frozenset({"ascii", "unicode", "octets"}),
)
PORT_BOUND = lc.an_int(-lc.LARGEST)
HOST_PORT_OPTIONS = {"refuse_idn": lc.a_bool, "refuse_no_port": lc.a_bool, "min_port": PORT_BOUND,
                     "max_port": PORT_BOUND}  # fmt: skip
SPEC = lc.Spec(
    {
        "ipv4": address("ipv4", 4, ADDRESS),
        "ipv6": address("ipv6", 16, IPV6),
        "cidr4": network("cidr4", 4, parser=False),
        "cidr6": network("cidr6", 16, parser=False),
        "cidr4-network": network("cidr4-network", 4, parser=True),
        "cidr6-network": network("cidr6-network", 16, parser=True),
        "eui48": eui("eui48", 6),
        "eui64": eui("eui64", 8),
        "host-name": lc.Format(
            "host-name",
            octets=True,
            written=True,
            options={"refuse_idn": lc.a_bool},
            reasons=HOST_NAME,
            value=lc.an_object(NAME_VALUE),
            writes=True,
            write=name_text,
        ),
        "host": lc.Format(
            "host",
            octets=True,
            written=True,
            reasons={**HOST, "ZONE_IDENTIFIER": True, "NOT_IPV6": True, "NOT_IPV4": True},
            value=HOST_VALUE,
            writes=True,
            write=host_write,
        ),
        "mailbox": lc.Format(
            "mailbox",
            octets=True,
            reasons=MAILBOX,
            options=LENGTHS
            | {"allow_dot_atom_domain": lc.a_bool, "allow_internationalized": lc.a_bool},
            constraints=frozenset(LENGTHS),
            defaults=LIMIT,
            options_refused=True,
            value=lc.an_object({"domain": TEXT, "local_part": TEXT}),
        ),
        "uri-reference": reference("uri-reference"),
        "iri-reference": reference("iri-reference"),
        "punycode": lc.Format(
            "punycode",
            writes=True,
            written=True,
            reasons=dict.fromkeys(PUNYCODE, True),
            write_reasons=frozenset({"TOO_LONG", "CODE_POINT"}),
            value=a_text,
            write=punycode_write,
        ),
        "uri-template": lc.Format(
            "uri-template",
            options=LENGTHS | {"max_level": lc.an_int(-lc.LARGEST)},
            reasons=dict.fromkeys(TEMPLATE, True),
            constraints=frozenset(LENGTHS) | {"max_level"},
            defaults=LIMIT,
            value=lc.an_object({"level": lc.an_int(1, 4), "variables": lc.strings()}),
            options_refused=True,
        ),
        "uri-template-expansion": lc.Format(
            "uri-template-expansion",
            reads=False,
            writes=True,
            write_reasons=frozenset({"PREFIX_OF_COMPOSITE", "NOT_UNICODE"}),
            value=an_expansion,
        ),
        "host-port": lc.Format(
            "host-port",
            octets=True,
            written=True,
            options=HOST_PORT_OPTIONS,
            reasons=HOST_PORT,
            constraints=frozenset({"min_port", "max_port"}),
            value=lc.an_object(
                {"host": HOST_VALUE, "port": lc.an_int(0, 65535)}, frozenset({"port"})
            ),
            options_refused=True,
            writes=True,
            write=host_port_write,
        ),
    },
    marks=other_family,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    faults = write_faults(cases) + refuse_faults(cases)
    for fault in faults:
        print(fault)
    # The shared check runs whatever the hub's found, so that each fault of either is named.
    # Given the hub's faults, its last line counts them with its own.
    try:
        lc.main_check(SPEC, cases, None if args.cases else write_cases.families, faults)
    except SystemExit as e:
        status = e.code
    else:
        status = 0
    sys.exit(1 if faults or status else 0)


if __name__ == "__main__":
    main()
