"""The address formats, each answered twice: a scan, written from the rules ``../cases/README.md``
states, giving the verdict, the value, the reason and the index; and an independent reading, by
Python's ``ipaddress`` and by regular expressions transcribed from the RFCs' ABNF, giving the
verdict and the value alone. ``write_cases.py`` writes a case only where the two agree.

A text is a list of code points. A scan answers ``("accepted", value)`` or
``("refused", reason, index)``.
"""

from __future__ import annotations

import ipaddress
import re

# RFC 3986 section 3.2.2's IPv4address and IPv6address, transcribed.
DEC_OCTET = r"(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])"
IPV4_ABNF = rf"{DEC_OCTET}\.{DEC_OCTET}\.{DEC_OCTET}\.{DEC_OCTET}"
H16 = r"[0-9A-Fa-f]{1,4}"
LS32 = rf"(?:{H16}:{H16}|{IPV4_ABNF})"
IPV6_ABNF = "(?:" + "|".join([
    rf"(?:{H16}:){{6}}{LS32}",
    rf"::(?:{H16}:){{5}}{LS32}",
    rf"(?:{H16})?::(?:{H16}:){{4}}{LS32}",
    rf"(?:(?:{H16}:){{0,1}}{H16})?::(?:{H16}:){{3}}{LS32}",
    rf"(?:(?:{H16}:){{0,2}}{H16})?::(?:{H16}:){{2}}{LS32}",
    rf"(?:(?:{H16}:){{0,3}}{H16})?::{H16}:{LS32}",
    rf"(?:(?:{H16}:){{0,4}}{H16})?::{LS32}",
    rf"(?:(?:{H16}:){{0,5}}{H16})?::{H16}",
    rf"(?:(?:{H16}:){{0,6}}{H16})?::",
]) + ")"  # fmt: skip
IPV4_RE = re.compile(IPV4_ABNF)
IPV6_RE = re.compile(IPV6_ABNF)
WIDTH = {"ipv4": 32, "ipv6": 128, "cidr4": 32, "cidr6": 128}


def digit(c: int) -> int:
    return c - 48 if 48 <= c <= 57 else -1


def hexdigit(c: int) -> int:
    if 48 <= c <= 57:
        return c - 48
    if 97 <= c <= 102:
        return c - 87
    if 65 <= c <= 70:
        return c - 55
    return -1


# The scans


def scan_ipv4(t: list[int], pos: int, to: int, octet: int = 0, out: list[int] | None = None):
    """The dec-octets from number ``octet`` to the fourth over ``t[pos:to]``; past the first,
    ``pos`` is at the ``.`` before the octet."""
    out = [] if out is None else out
    while octet < 4:
        if octet > 0:
            if pos == to:
                return ("refused", "UNEXPECTED_END", to)
            if t[pos] != ord("."):
                return ("refused", "UNEXPECTED_CHARACTER", pos)
            pos += 1
        if pos == to:
            return ("refused", "UNEXPECTED_END", to)
        value = digit(t[pos])
        if value < 0:
            return ("refused", "UNEXPECTED_CHARACTER", pos)
        pos += 1
        while pos < to and digit(t[pos]) >= 0:
            if value == 0:
                return ("refused", "LEADING_ZERO", pos)
            value = value * 10 + digit(t[pos])
            if value > 255:
                return ("refused", "OCTET_ABOVE_255", pos)
            pos += 1
        out.append(value)
        octet += 1
    if pos < to:
        return ("refused", "OCTET_COUNT" if t[pos] == ord(".") else "UNEXPECTED_CHARACTER", pos)
    return ("accepted", bytes(out))


def scan_ipv6(t: list[int], start: int, to: int):
    groups: list[int] = []  # each a 16-bit group; a dotted quad adds two
    compressed = -1
    pos = start
    if pos < to and t[pos] == ord(":"):
        if pos + 1 == to:
            return ("refused", "UNEXPECTED_END", to)
        if t[pos + 1] != ord(":"):
            return ("refused", "UNEXPECTED_CHARACTER", pos + 1)
        compressed = 0
        pos += 2
    while pos < to or compressed < 0:
        room = 8 if compressed < 0 else 7
        if pos == to:
            return ("refused", "UNEXPECTED_END", to)
        if len(groups) == room:
            return ("refused", "GROUP_COUNT", pos)
        first = pos
        if hexdigit(t[pos]) < 0:
            return ("refused", "UNEXPECTED_CHARACTER", pos)
        value = hexdigit(t[pos])
        pos += 1
        while pos < to and hexdigit(t[pos]) >= 0:
            if pos - first == 4:
                return ("refused", "GROUP_TOO_LONG", pos)
            value = value << 4 | hexdigit(t[pos])
            pos += 1
        if pos < to and t[pos] == ord("."):
            dot = pos
            if (len(groups) != 6) if compressed < 0 else (len(groups) > 5):
                return ("refused", "GROUP_COUNT", dot)
            if any(digit(c) < 0 for c in t[first:dot]):
                return ("refused", "UNEXPECTED_CHARACTER", dot)
            if dot - first > 1 and t[first] == ord("0"):
                return ("refused", "LEADING_ZERO", dot)
            first_octet = int("".join(map(chr, t[first:dot])))
            if first_octet > 255:
                return ("refused", "OCTET_ABOVE_255", dot)
            tail = scan_ipv4(t, dot, to, 1, [first_octet])
            if tail[0] == "refused":
                return tail
            quad = tail[1]
            groups += [quad[0] << 8 | quad[1], quad[2] << 8 | quad[3]]
            break
        groups.append(value)
        if pos == to:
            break
        if t[pos] != ord(":"):
            return ("refused", "UNEXPECTED_CHARACTER", pos)
        if pos + 1 < to and t[pos + 1] == ord(":"):
            if compressed >= 0:
                return ("refused", "SECOND_COMPRESSION", pos + 1)
            if len(groups) == 8:
                return ("refused", "GROUP_COUNT", pos)
            compressed = len(groups)
            pos += 2
        else:
            if len(groups) == room:
                return ("refused", "GROUP_COUNT", pos)
            pos += 1
            if pos == to:
                return ("refused", "UNEXPECTED_END", to)
    if compressed < 0 and len(groups) < 8:
        return ("refused", "UNEXPECTED_END", to)
    if compressed >= 0:
        groups = groups[:compressed] + [0] * (8 - len(groups)) + groups[compressed:]
    return ("accepted", b"".join(g.to_bytes(2, "big") for g in groups))


def scan_address(fmt: str, t: list[int], start: int = 0, to: int | None = None):
    to = len(t) if to is None else to
    return scan_ipv4(t, start, to) if fmt in ("ipv4", "cidr4") else scan_ipv6(t, start, to)


def scan_cidr(fmt: str, t: list[int]):
    """A network: exactly one ``/``, then its prefix length, then the address before it."""
    slashes = [i for i, c in enumerate(t) if c == ord("/")]
    if not slashes:
        return ("refused", "SLASH", len(t))
    if len(slashes) > 1:
        return ("refused", "SLASH", slashes[1])
    slash = slashes[0]
    start = slash + 1
    if start == len(t):
        return ("refused", "PREFIX_LENGTH", len(t))
    length = 0
    for i in range(start, len(t)):
        d = digit(t[i])
        if d < 0 or i - start == 3 or (i > start and length == 0):
            return ("refused", "PREFIX_LENGTH", i)
        length = length * 10 + d
    if length > WIDTH[fmt]:
        return ("refused", "PREFIX_ABOVE_WIDTH", start)
    address = scan_address(fmt, t, 0, slash)
    if address[0] == "refused":
        return ("refused", "ADDRESS", address[2])
    return ("accepted", (address[1], length))


def scan_eui(fmt: str, t: list[int]):
    length = 17 if fmt == "eui48" else 23
    separator = None
    for i in range(min(len(t), length)):
        c = t[i]
        if i % 3 == 2:
            if (c not in (ord(":"), ord("-"))) if i == 2 else c != separator:
                return ("refused", "SEPARATOR", i)
            separator = c
        elif hexdigit(c) < 0:
            return ("refused", "DIGIT", i)
    if len(t) != length:
        return ("refused", "LENGTH", min(len(t), length))
    return ("accepted", bytes(int(chr(t[i]) + chr(t[i + 1]), 16) for i in range(0, length, 3)))


# The independent readings: the verdict and the value, or None


def ascii_text(t: list[int]) -> str | None:
    return "".join(map(chr, t)) if all(c < 0x80 for c in t) else None


def independent_address(fmt: str, t: list[int]) -> bytes | None:
    text = ascii_text(t)
    if text is None or "%" in text:  # ipaddress reads an IPv6 zone identifier; RFC 4291 has none
        return None
    if fmt in ("ipv4", "cidr4"):
        if not IPV4_RE.fullmatch(text):
            return None
        return ipaddress.IPv4Address(text).packed
    if not IPV6_RE.fullmatch(text):
        try:
            ipaddress.IPv6Address(text)
        except ValueError:
            return None
        raise SystemExit(f"{text!r}: ipaddress reads it and RFC 3986's IPv6address does not")
    return ipaddress.IPv6Address(text).packed


def independent_cidr(fmt: str, t: list[int]):
    text = ascii_text(t)
    if text is None:
        return None
    m = re.fullmatch(r"([^/]*)/(0|[1-9][0-9]{0,2})", text)
    if not m or int(m.group(2)) > WIDTH[fmt]:
        return None
    address = independent_address(fmt, [ord(c) for c in m.group(1)])
    return None if address is None else (address, int(m.group(2)))


def independent_eui(fmt: str, t: list[int]):
    text = ascii_text(t)
    count = 6 if fmt == "eui48" else 8
    pattern = rf"[0-9A-Fa-f]{{2}}([:-])[0-9A-Fa-f]{{2}}(?:\1[0-9A-Fa-f]{{2}}){{{count - 2}}}"
    if text is None or not re.fullmatch(pattern, text):
        return None
    return bytes.fromhex(re.sub("[:-]", "", text))


# Writing


def written_address(octets: bytes) -> str:
    """RFC 5952's text, by Python's ``ipaddress``, and a dotted quad."""
    if len(octets) == 4:
        return str(ipaddress.IPv4Address(octets))
    return ipaddress.IPv6Address(octets).compressed


def host_bits_zero(octets: bytes, length: int) -> bool:
    return int.from_bytes(octets, "big") & ((1 << (len(octets) * 8 - length)) - 1) == 0


def network(text: str):
    """The octets and prefix length of a network's text, read by ``ipaddress``, host bits kept."""
    address, length = text.split("/")
    return ipaddress.ip_address(address).packed, int(length)


def contains(net, octets: bytes, length: int | None = None) -> bool:
    """Whether the network ``net`` holds the address ``octets`` or, given ``length``, the network
    of that prefix length: a subnet's prefix is at least as long and agrees on the shorter one."""
    prefix, plen = net
    if len(prefix) != len(octets) or (length is not None and length < plen):
        return False
    width = len(octets) * 8
    mask = ((1 << plen) - 1) << (width - plen)
    return int.from_bytes(prefix, "big") & mask == int.from_bytes(octets, "big") & mask
