"""URI and IRI references, and mailboxes: the scan ``../cases/README.md``'s rules give, and an
independent reading by regular expressions transcribed from RFC 3986 Appendix A, RFC 3987 section
2.2 and this library's README's mailbox ABNF, with RFC 3986 Appendix B's expression splitting a
reference into its components.
"""

from __future__ import annotations

import re

import addresses
import names

SUB_DELIMS = "!$&'()*+,;="
ALPHA = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = "0123456789"
HEX = DIGITS + "abcdefABCDEF"
UNRESERVED = ALPHA + DIGITS + "-._~"
ATEXT = ALPHA + DIGITS + "!#$%&'*+-/=?^_`{|}~"


def is_ucschar(c: int) -> bool:
    if 0xA0 <= c <= 0xD7FF or 0xF900 <= c <= 0xFDCF or 0xFDF0 <= c <= 0xFFEF:
        return True
    plane = c >> 16
    return 1 <= plane <= 14 and c & 0xFFFF <= 0xFFFD and (plane != 14 or c >= 0xE1000)


def is_iprivate(c: int) -> bool:
    return 0xE000 <= c <= 0xF8FF or (c >= 0xF0000 and c & 0xFFFF <= 0xFFFD)


class Refused(Exception):
    def __init__(self, reason: str, index: int):
        self.reason, self.index = reason, index


def scan_reference(fmt: str, t: list[int], options: dict | None = None):
    """``("accepted", components)`` or ``("refused", reason, index)``. Under ``refuse_relative`` a
    reference with no scheme is ``MISSING_SCHEME`` at 0, once the delimiters are found, after
    ``NON_ASCII`` and before every component; under ``refuse_fragment`` one with a fragment is
    ``FRAGMENT`` at its ``#``, after the query and before the fragment's characters."""
    try:
        return ("accepted", reference(fmt == "iri-reference", t, options or {}))
    except Refused as r:
        return ("refused", r.reason, r.index)


def find(t: list[int], ch: str, start: int = 0) -> int:
    c = ord(ch)
    for i in range(start, len(t)):
        if t[i] == c:
            return i
    return -1


def reference(iri: bool, t: list[int], options: dict | None = None) -> dict:
    options = options or {}
    if not iri:
        for i, c in enumerate(t):
            if c > 0x7F:
                raise Refused("NON_ASCII", i)
    s = "".join(map(chr, t))
    end = len(t)
    fragment_at = find(t, "#")
    after_query = end if fragment_at < 0 else fragment_at
    query_at = find(t, "?")
    if query_at > after_query:
        query_at = -1
    hier_end = query_at if query_at >= 0 else after_query
    out: dict = {}
    scheme_end = -1
    if hier_end > 0 and chr(t[0]) in ALPHA:
        i = 1
        while i < hier_end and t[i] < 0x80 and chr(t[i]) in ALPHA + DIGITS + "+-.":
            i += 1
        if i < hier_end and t[i] == ord(":"):
            scheme_end = i
    if scheme_end < 0 and options.get("refuse_relative") is True:
        raise Refused("MISSING_SCHEME", 0)
    at = 0
    if scheme_end >= 0:
        out["scheme"] = s[:scheme_end]
        at = scheme_end + 1
    if s.startswith("//", at):
        authority_end = find(t, "/", at + 2)
        if authority_end < 0 or authority_end > hier_end:
            authority_end = hier_end
        authority(iri, t, s, at + 2, authority_end, out)
        at = authority_end
    if "scheme" not in out and "host" not in out:
        first_end = find(t, "/", at)
        if first_end < 0 or first_end > hier_end:
            first_end = hier_end
        colon = find(t, ":", at)
        if 0 <= colon < first_end:
            raise Refused("COLON_IN_FIRST_SEGMENT", colon)
    characters(iri, t, at, hier_end, ":@/", False)
    out["path"] = s[at:hier_end]
    if query_at >= 0:
        characters(iri, t, query_at + 1, after_query, ":@/?", True)
        out["query"] = s[query_at + 1 : after_query]
    if fragment_at >= 0 and options.get("refuse_fragment") is True:
        raise Refused("FRAGMENT", fragment_at)
    if fragment_at >= 0:
        characters(iri, t, fragment_at + 1, end, ":@/?", False)
        out["fragment"] = s[fragment_at + 1 :]
    out["relative"] = "scheme" not in out
    return out


def authority(iri: bool, t: list[int], s: str, start: int, to: int, out: dict) -> None:
    host_from = start
    at = find(t, "@", start)
    if 0 <= at < to:
        characters(iri, t, start, at, ":", False)
        out["userinfo"] = s[start:at]
        host_from = at + 1
    if host_from < to and t[host_from] == ord("["):
        close = find(t, "]", host_from)
        if close < 0 or close >= to:
            raise Refused("UNCLOSED_IP_LITERAL", host_from)
        literal = s[host_from + 1 : close]
        if literal[:1] in ("v", "V"):
            dot = literal.find(".")
            ok = dot > 1 and all(c in HEX for c in literal[1:dot])
            ok = ok and dot + 1 < len(literal)
            ok = ok and all(c in UNRESERVED + SUB_DELIMS + ":" for c in literal[dot + 1 :])
            if not ok:
                raise Refused("IP_FUTURE", host_from + 1)
            out["host_kind"] = "ip-future"
        else:
            if addresses.scan_ipv6([ord(c) for c in literal], 0, len(literal))[0] != "accepted":
                raise Refused("IPV6_ADDRESS", host_from + 1)
            out["host_kind"] = "ipv6"
        out["host"] = literal
        host_to = close + 1
        if host_to < to and t[host_to] != ord(":"):
            raise Refused("AFTER_IP_LITERAL", host_to)
    else:
        colon = find(t, ":", host_from)
        host_to = colon if 0 <= colon < to else to
        if addresses.scan_ipv4(t, host_from, host_to)[0] == "accepted":
            out["host_kind"] = "ipv4"
        else:
            characters(iri, t, host_from, host_to, "", False)
            out["host_kind"] = "reg-name"
        out["host"] = s[host_from:host_to]
    if host_to < to:
        for i in range(host_to + 1, to):
            if not 48 <= t[i] <= 57:
                raise Refused("PORT", i)
        out["port"] = s[host_to + 1 : to]


def characters(iri: bool, t: list[int], start: int, to: int, extra: str, private: bool) -> None:
    i = start
    while i < to:
        c = t[i]
        if c == ord("%"):
            if i + 2 >= to or chr(t[i + 1]) not in HEX or chr(t[i + 2]) not in HEX:
                raise Refused("PERCENT_ENCODING", i)
            i += 3
            continue
        if c < 0x80:
            if chr(c) not in UNRESERVED + SUB_DELIMS + extra:
                raise Refused("CHARACTER", i)
        elif not is_ucschar(c) and not (private and is_iprivate(c)):
            raise Refused("PRIVATE_USE" if is_iprivate(c) else "NOT_UCSCHAR", i)
        i += 1


# The independent reading


def abnf(iri: bool) -> re.Pattern:
    ucs = (r"\u00a0-\ud7ff\uf900-\ufdcf\ufdf0-\uffef"
           + "".join(f"\\U{p:04x}0000-\\U{p:04x}fffd" for p in range(1, 14))
           + r"\U000e1000-\U000efffd") if iri else ""  # fmt: skip
    private = r"\ue000-\uf8ff\U000f0000-\U000ffffd\U00100000-\U0010fffd" if iri else ""
    unreserved = rf"[A-Za-z0-9\-._~{ucs}]"
    pct = "%[0-9A-Fa-f]{2}"
    sub = r"[!$&'()*+,;=]"
    pchar = rf"(?:{unreserved}|{pct}|{sub}|[:@])"
    segment = f"{pchar}*"
    segment_nz = f"{pchar}+"
    segment_nz_nc = rf"(?:{unreserved}|{pct}|{sub}|@)+"
    path_abempty = f"(?:/{segment})*"
    path_absolute = f"/(?:{segment_nz}(?:/{segment})*)?"
    path_noscheme = f"{segment_nz_nc}(?:/{segment})*"
    path_rootless = f"{segment_nz}(?:/{segment})*"
    query = rf"(?:{pchar}|[/?]|[{private}])*" if iri else rf"(?:{pchar}|[/?])*"
    fragment = rf"(?:{pchar}|[/?])*"
    userinfo = rf"(?:{unreserved}|{pct}|{sub}|:)*"
    ip_future = rf"[vV][0-9A-Fa-f]+\.(?:[A-Za-z0-9\-._~]|{sub}|:)+"
    ip_literal = rf"\[(?:{addresses.IPV6_ABNF}|{ip_future})\]"
    reg_name = rf"(?:{unreserved}|{pct}|{sub})*"
    host = f"(?:{ip_literal}|{addresses.IPV4_ABNF}|{reg_name})"
    auth = f"(?:{userinfo}@)?{host}(?::[0-9]*)?"
    scheme = r"[A-Za-z][A-Za-z0-9+\-.]*"
    hier = f"(?://{auth}{path_abempty}|{path_absolute}|{path_rootless}|)"
    relative = f"(?://{auth}{path_abempty}|{path_absolute}|{path_noscheme}|)"
    tail = rf"(?:\?{query})?(?:#{fragment})?"
    return re.compile(f"(?:{scheme}:{hier}{tail}|{relative}{tail})")


ABNF = {"uri-reference": abnf(False), "iri-reference": abnf(True)}
APPENDIX_B = re.compile(r"(([^:/?#]+):)?(//([^/?#]*))?([^?#]*)(\?([^#]*))?(#(.*))?", re.DOTALL)
AUTHORITY = re.compile(r"(?:([^@]*)@)?(\[[^\]]*\]|[^:]*)(?::(.*))?", re.DOTALL)


def independent_reference(fmt: str, t: list[int], options: dict | None = None) -> dict | None:
    options = options or {}
    s = "".join(map(chr, t))
    if not ABNF[fmt].fullmatch(s):
        return None
    m = APPENDIX_B.fullmatch(s)
    out: dict = {}
    if m.group(1):
        out["scheme"] = m.group(2)
    if m.group(3):
        a = AUTHORITY.fullmatch(m.group(4))
        if a.group(1) is not None:
            out["userinfo"] = a.group(1)
        host = a.group(2)
        if host.startswith("["):
            out["host"] = host[1:-1]
            out["host_kind"] = "ip-future" if host[1] in "vV" else "ipv6"
        else:
            out["host"] = host
            ipv4 = re.fullmatch(addresses.IPV4_ABNF, host)
            out["host_kind"] = "ipv4" if ipv4 else "reg-name"
        if a.group(3) is not None:
            out["port"] = a.group(3)
    out["path"] = m.group(5)
    if m.group(6):
        out["query"] = m.group(7)
    if m.group(8):
        out["fragment"] = m.group(9)
    out["relative"] = "scheme" not in out
    if options.get("refuse_relative") is True and out["relative"]:
        return None
    if options.get("refuse_fragment") is True and "fragment" in out:
        return None
    return out


def iri_constraint(options: dict, value: dict) -> str | None:
    schemes = options.get("schemes")
    if schemes:
        folded = [s.translate(str.maketrans(ALPHA[26:], ALPHA[:26])) for s in schemes]
        scheme = value.get("scheme", "").translate(str.maketrans(ALPHA[26:], ALPHA[:26]))
        if value["relative"] or scheme not in folded:
            return "schemes"
    return None


# Mailboxes


def is_atext(c: int, intl: bool) -> bool:
    if c < 0x80:
        return chr(c) in ATEXT
    return intl and not 0xD800 <= c <= 0xDFFF


def scan_mailbox(t: list[int], options: dict | None = None):
    """A mailbox under the options ``allow_dot_atom_domain`` and ``allow_internationalized``."""
    options = options or {}
    intl = options.get("allow_internationalized", False)
    dot_atom = options.get("allow_dot_atom_domain", False)
    at = -1
    in_atom = False
    for i, c in enumerate(t):
        if is_atext(c, intl):
            in_atom = True
        elif c == ord("."):
            if not in_atom:
                return ("refused", "EMPTY_ATOM", i)
            in_atom = False
        elif c == ord("@"):
            if at >= 0:
                return ("refused", "SECOND_AT", i)
            if i == 0:
                return ("refused", "EMPTY_LOCAL_PART", i)
            if not in_atom:
                return ("refused", "EMPTY_ATOM", i)
            at = i
            in_atom = False
            if not dot_atom:
                break
        else:
            return ("refused", "CHARACTER", i)
    if at < 0:
        return ("refused", "MISSING_AT", len(t))
    s = "".join(map(chr, t))
    local, domain = s[:at], s[at + 1 :]
    if not dot_atom and len(local.encode("utf-8")) > 64:
        return ("refused", "LOCAL_PART_TOO_LONG", None)
    if at == len(t) - 1:
        return ("refused", "EMPTY_DOMAIN", len(t))
    if dot_atom:
        if not in_atom:
            return ("refused", "EMPTY_ATOM", len(t))
        return ("accepted", {"domain": domain, "local_part": local})
    if ord("@") in t[at + 1 :]:
        return ("refused", "SECOND_AT", t.index(ord("@"), at + 1))
    if not intl:
        for i in range(at + 1, len(t)):
            if t[i] >= 0x80:
                return ("refused", "CHARACTER", i)
    name = names.scan_host_name(t[at + 1 :])
    if name[0] == "refused":
        if name[2] is None:
            return ("refused", "DOMAIN_TOO_LONG", None)
        return ("refused", "DOMAIN", at + 1 + name[2])
    return ("accepted", {"domain": domain, "local_part": local})


ATEXT_RE = r"[A-Za-z0-9!#$%&'*+\-/=?^_`{|}~]"
ATEXT_INTL_RE = r"[A-Za-z0-9!#$%&'*+\-/=?^_`{|}~\u0080-\ud7ff\ue000-\U0010ffff]"


def independent_mailbox(t: list[int], options: dict | None = None) -> dict | None:
    """By the README's ABNF: a dot-atom-text, an @, and the domain as a dot-atom-text or, by
    ``names``' independent reading, a host name; with RFC 5321's 64-octet local part."""
    options = options or {}
    atext = ATEXT_INTL_RE if options.get("allow_internationalized") else ATEXT_RE
    dot_atom = f"{atext}+(?:\\.{atext}+)*"
    s = "".join(map(chr, t))
    if options.get("allow_dot_atom_domain"):
        m = re.fullmatch(f"({dot_atom})@({dot_atom})", s)
        return {"domain": m.group(2), "local_part": m.group(1)} if m else None
    m = re.fullmatch(f"({dot_atom})@(.+)", s, re.DOTALL)
    if not m or len(m.group(1).encode("utf-8")) > 64:
        return None
    domain = m.group(2)
    if not options.get("allow_internationalized") and not domain.isascii():
        return None
    if names.independent_host_name([ord(c) for c in domain]) is None:
        return None
    return {"domain": domain, "local_part": m.group(1)}
