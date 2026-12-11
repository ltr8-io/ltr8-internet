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
    "EMPTY", "PERCENT_ENCODED", "TRAILING_DOT", "EMPTY_LABEL", "NOT_AN_A_LABEL", "LABEL_CHARACTER",
    "LABEL_HYPHEN", "RESERVED_HYPHENS", "NOT_NFC", "LEADING_COMBINING_MARK",
    "CHARACTER_NOT_PERMITTED", "LABEL_TOO_LONG", "LAST_LABEL_DIGIT", "BIDI_RULE",
    "NAME_TOO_LONG"]}  # fmt: skip
REFERENCE = ["NON_ASCII", "CHARACTER", "PERCENT_ENCODING", "PRIVATE_USE", "NOT_UCSCHAR",
             "UNCLOSED_IP_LITERAL", "AFTER_IP_LITERAL", "IPV6_ADDRESS", "IP_FUTURE", "PORT",
             "COLON_IN_FIRST_SEGMENT"]  # fmt: skip
MAILBOX = {r: r not in ("LOCAL_PART_TOO_LONG", "DOMAIN_TOO_LONG") for r in [
    "MISSING_AT", "SECOND_AT", "EMPTY_LOCAL_PART", "EMPTY_DOMAIN", "EMPTY_ATOM", "CHARACTER",
    "LOCAL_PART_TOO_LONG", "DOMAIN", "DOMAIN_TOO_LONG"]}  # fmt: skip
PUNYCODE = ["NOT_BASIC", "DIGIT", "TRUNCATED", "OVERFLOW", "CODE_POINT"]
TEXT = lc.a_string()


def address(name: str, octets: int, reasons: list[str]) -> lc.Format:
    return lc.Format(
        name,
        writes=True,
        written=True,
        options={"within": NETWORKS, "excluding": NETWORKS},
        reasons=dict.fromkeys(reasons, True),
        constraints=frozenset({"within", "excluding"}),
        value=lc.a_string(f"[0-9a-f]{{{2 * octets}}}"),
        options_refused=True,
    )


def network(name: str, octets: int, parser: bool) -> lc.Format:
    """A network's text; or, by its ``parser``, a network held to its rule, ``zero_host_bits``, and
    to its options."""
    options = {"min_prefix": lc.an_int(-lc.LARGEST), "max_prefix": lc.an_int(-lc.LARGEST),
               "within": NETWORKS, "excluding": NETWORKS} if parser else {}  # fmt: skip
    return lc.Format(
        name,
        writes=not parser,
        written=True,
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
    )


def eui(name: str, octets: int) -> lc.Format:
    return lc.Format(
        name,
        writes=True,
        written=True,
        reasons=dict.fromkeys(["DIGIT", "SEPARATOR", "LENGTH"], True),
        value=lc.a_string(f"[0-9a-f]{{{2 * octets}}}"),
    )


def reference(name: str) -> lc.Format:
    options = {"schemes": lc.strings(), "allow_relative": lc.a_bool, "allow_fragment": lc.a_bool}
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
        options=options,
        reasons=dict.fromkeys(REFERENCE, True),
        constraints=frozenset(options),
        value=lc.an_object(fields, frozenset(fields) - {"path", "relative"}),
        options_refused=True,
    )


NAME_VALUE = {"ascii": TEXT, "unicode": TEXT}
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
            written=True,
            options={"allow_idn": lc.a_bool},
            reasons=HOST_NAME,
            constraints=frozenset({"allow_idn"}),
            value=lc.an_object(NAME_VALUE),
        ),
        "host": lc.Format(
            "host",
            written=True,
            reasons={**HOST_NAME, "ZONE_IDENTIFIER": True, "NOT_IPV6": True, "NOT_IPV4": True},
            value=lc.an_object(
                {**NAME_VALUE, "kind": lc.a_string("name|ipv4|ipv6"), "octets": lc.an_octet_string},
                frozenset({"ascii", "unicode", "octets"}),
            ),
        ),
        "mailbox": lc.Format(
            "mailbox",
            reasons=MAILBOX,
            options={"allow_dot_atom_domain": lc.a_bool, "allow_internationalized": lc.a_bool},
            value=lc.an_object({"domain": TEXT, "local_part": TEXT}),
        ),
        "uri-reference": reference("uri-reference"),
        "iri-reference": reference("iri-reference"),
        "punycode": lc.Format(
            "punycode",
            writes=True,
            written=True,
            reasons=dict.fromkeys(PUNYCODE, True),
            value=TEXT,
        ),
    },
    marks=other_family,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
