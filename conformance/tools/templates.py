"""URI Templates (RFC 6570), each answered twice. The scan, written from the rules
``../cases/README.md`` states, reads a template from the left to its verdict, its level, its
variables, and a refusal's reason and index; and it expands a template by Appendix A's table, with
section 3.2.1's rules where the two part. The independent reading gives the verdict, the level and
the variables by section 2's ABNF as regular expressions, one for each of section 1.2's levels, and
expands a template by each operator's own section, 3.2.2 to 3.2.9, over the UTF-8 octets of a
value. ``write_cases.py`` writes a case only where the two agree.

A template is a list of code points. A read answers ``("accepted", value)`` or
``("refused", reason, index)``; an expansion ``("written", text)`` or ``("refused", reason)``.
A variable's value is a string, a list of strings, or a list of ``(name, value)`` pairs; a name
absent from the variables is undefined.
"""

from __future__ import annotations

import re

import references

# Section 2.1's literals among US-ASCII, a "%" apart.
LITERAL = frozenset(
    "!#$&()*+,-./0123456789:;=?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]_abcdefghijklmnopqrstuvwxyz~"
)
VARCHAR = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_")
HEX = frozenset("0123456789abcdefABCDEF")
LEVEL2 = "+#"
LEVEL3 = "./;?&"
RESERVED_OPERATORS = "=,!@|"
UNRESERVED = frozenset(references.UNRESERVED)
RESERVED = UNRESERVED | frozenset(":/?#[]@" + references.SUB_DELIMS)


def is_pct(t: list[int], i: int, to: int) -> bool:
    return i + 2 < to and chr(t[i + 1]) in HEX and chr(t[i + 2]) in HEX


def scan_template(t: list[int]):
    """The template read from the left. An expression runs from its ``{`` to the first ``}`` after
    it, found before its content is judged."""
    level, names, i, n = 1, [], 0, len(t)
    while i < n:
        c = t[i]
        if c == ord("{"):
            close = next((j for j in range(i + 1, n) if t[j] == ord("}")), -1)
            if close < 0:
                return ("refused", "UNCLOSED_EXPRESSION", i)
            judged = expression(t, i + 1, close)
            if judged[0] == "refused":
                return judged
            level = max(level, judged[1])
            names.extend(v for v in judged[2] if v not in names)
            i = close + 1
        elif c == ord("%"):
            if not is_pct(t, i, n):
                return ("refused", "PERCENT_ENCODING", i)
            i += 3
        elif c < 0x80:
            if chr(c) not in LITERAL:
                return ("refused", "LITERAL", i)
            i += 1
        else:
            if not references.is_ucschar(c) and not references.is_iprivate(c):
                return ("refused", "NOT_UCSCHAR", i)
            i += 1
    return ("accepted", {"level": level, "variables": names})


def expression(t: list[int], i: int, to: int):
    """The expression over ``[i, to)``: ``("expression", level, names)``, or the refusal."""
    level, names = 1, []
    first = chr(t[i]) if i < to else "}"
    if first in LEVEL2:
        level, i = 2, i + 1
    elif first in LEVEL3:
        level, i = 3, i + 1
    elif first in RESERVED_OPERATORS:
        return ("refused", "RESERVED_OPERATOR", i)
    while True:
        start, dot, needs = i, -1, True
        while i < to:
            c = chr(t[i])
            if c == "%":
                if not is_pct(t, i, to):
                    return ("refused", "PERCENT_ENCODING", i)
                i += 3
            elif c in VARCHAR:
                i += 1
            elif c == ".":
                if needs:
                    return ("refused", "VARIABLE_NAME", i)
                dot, i, needs = i, i + 1, True
                continue
            else:
                break
            needs = False
        if i == start:
            return ("refused", "VARIABLE_NAME", i)
        if needs:
            return ("refused", "VARIABLE_NAME", dot)
        names.append("".join(map(chr, t[start:i])))
        modified = False
        if i < to and t[i] == ord(":"):
            modified, i = True, i + 1
            if i == to or not ord("1") <= t[i] <= ord("9"):
                return ("refused", "MODIFIER", i)
            i, more = i + 1, 0
            while i < to and more < 3 and ord("0") <= t[i] <= ord("9"):
                i, more = i + 1, more + 1
        elif i < to and t[i] == ord("*"):
            modified, i = True, i + 1
        if modified:
            level = 4
        if i == to:
            return ("expression", max(level, 3) if len(names) > 1 else level, names)
        if t[i] != ord(","):
            return ("refused", "MODIFIER" if modified else "VARIABLE_NAME", i)
        i += 1


# Expansion by Appendix A's table: first, sep, named, ifemp, and whether reserved characters pass.
TABLE = {
    "": ("", ",", False, "", False),
    "+": ("", ",", False, "", True),
    ".": (".", ".", False, "", False),
    "/": ("/", "/", False, "", False),
    ";": (";", ";", True, "", False),
    "?": ("?", "&", True, "=", False),
    "&": ("&", "&", True, "=", False),
    "#": ("#", ",", False, "", True),
}


class Refused(Exception):
    def __init__(self, reason: str):
        self.reason = reason


def encode(value: str, reserved: bool) -> str:
    """The value with each character the operator does not pass percent-encoded as its UTF-8, and,
    where reserved characters pass, a ``%`` and two hexadecimal digits passed whole."""
    out, i = [], 0
    allowed = RESERVED if reserved else UNRESERVED
    while i < len(value):
        c = value[i]
        if c in allowed:
            out.append(c)
        elif (
            reserved
            and c == "%"
            and i + 2 < len(value)
            and value[i + 1] in HEX
            and value[i + 2] in HEX
        ):
            out.append(value[i : i + 3])
            i += 3
            continue
        elif 0xD800 <= ord(c) <= 0xDFFF:
            raise Refused("NOT_UNICODE")
        else:
            out.append("".join(f"%{b:02X}" for b in c.encode("utf-8")))
        i += 1
    return "".join(out)


def varspecs(body: str) -> tuple[str, list[tuple[str, int, bool]]]:
    op = body[0] if body[0] in LEVEL2 + LEVEL3 else ""
    specs = []
    for spec in body[len(op) :].split(","):
        if ":" in spec:
            name, length = spec.split(":")
            specs.append((name, int(length), False))
        else:
            specs.append((spec.rstrip("*"), 0, spec.endswith("*")))
    return op, specs


def expand(template: str, variables: dict):
    """The template, which ``scan_template`` admits, expanded with ``variables``."""
    out, i = [], 0
    try:
        while i < len(template):
            if template[i] == "{":
                close = template.index("}", i)
                out.append(expand_expression(template[i + 1 : close], variables))
                i = close + 1
            elif ord(template[i]) < 0x80:
                out.append(template[i])
                i += 1
            else:
                out.append(encode(template[i], False))
                i += 1
    except Refused as refused:
        return ("refused", refused.reason)
    return ("written", "".join(out))


def expand_expression(body: str, variables: dict) -> str:
    op, specs = varspecs(body)
    first, sep, named, ifemp, reserved = TABLE[op]
    out, defined = [], False
    for name, prefix, explode in specs:
        value = variables.get(name)
        if value is None or value == []:
            continue
        if prefix and not isinstance(value, str):
            raise Refused("PREFIX_OF_COMPOSITE")
        out.append(sep if defined else first)
        defined = True
        if isinstance(value, str):
            if named:
                out.append(name)
                if not value:
                    out.append(ifemp)
                    continue
                out.append("=")
            out.append(encode(value[:prefix] if prefix else value, reserved))
            continue
        pairs = isinstance(value[0], tuple)
        if not explode:
            if named:
                out.append(name + "=")
            members = [m for pair in value for m in pair] if pairs else value
            out.append(",".join(encode(m, reserved) for m in members))
            continue
        items = []
        for member in value:
            key, item = member if pairs else (name, member)
            if named or pairs:
                # Section 3.2.1: a pair's name is encoded as its value is, and an empty value is
                # the name alone but in form-style parameters.
                text = encode(key, reserved) if pairs else key
                if not item:
                    items.append(text + ("=" if op in ("?", "&") else ""))
                else:
                    items.append(text + "=" + encode(item, reserved))
            else:
                items.append(encode(item, reserved))
        out.append(sep.join(items))
    return "".join(out)


# The independent reading


def abnf_levels() -> list[re.Pattern]:
    """Section 2's URI-Template, as section 1.2 limits it at each level, as regular expressions."""
    pct = "%[0-9A-Fa-f]{2}"
    ucs = (r"\u00a0-\ud7ff\uf900-\ufdcf\ufdf0-\uffef"
           + "".join(f"\\U{p:04x}0000-\\U{p:04x}fffd" for p in range(1, 14))
           + r"\U000e1000-\U000efffd")  # fmt: skip
    private = r"\ue000-\uf8ff\U000f0000-\U000ffffd\U00100000-\U0010fffd"
    literals = (
        rf"(?:[\x21\x23-\x24\x26\x28-\x3b\x3d\x3f-\x5b\x5d\x5f\x61-\x7a\x7e{ucs}{private}]|{pct})"
    )
    varchar = rf"(?:[A-Za-z0-9_]|{pct})"
    varname = rf"{varchar}(?:\.?{varchar})*"
    varspec = rf"{varname}(?::[1-9][0-9]{{0,3}}|\*)?"
    expressions = [
        rf"\{{{varname}\}}",
        rf"\{{[+#]?{varname}\}}",
        rf"\{{[+#./;?&]?{varname}(?:,{varname})*\}}",
        rf"\{{[+#./;?&]?{varspec}(?:,{varspec})*\}}",
    ]
    return [re.compile(rf"(?:{literals}|{e})*", re.DOTALL) for e in expressions]


LEVELS = abnf_levels()


def independent_template(t: list[int]) -> dict | None:
    text = "".join(map(chr, t))
    level = next((n + 1 for n, p in enumerate(LEVELS) if p.fullmatch(text)), None)
    if level is None:
        return None
    names: list[str] = []
    for body in re.findall(r"\{([^}]*)\}", text):
        for spec in re.sub(r"^[+#./;?&]", "", body).split(","):
            name = re.sub(r"(:[0-9]+|\*)$", "", spec)
            if name not in names:
                names.append(name)
    return {"level": level, "variables": names}


NAMED = {";": "", "?": "=", "&": "="}
LEADS = {"+": "", "#": "#", ".": ".", "/": "/", ";": ";", "?": "?", "&": "&"}
JOINS = {".": ".", "/": "/", ";": ";", "?": "&", "&": "&"}


def octets(text: str, passes_reserved: bool) -> str:
    """Section 3.2.1's encoding over the UTF-8 octets of ``text``: an octet of an unreserved
    character passes, and of a reserved one or a percent-encoded triplet where the operator lets
    it."""
    raw = text.encode("utf-8")
    keep = b"-._~" + bytes(range(0x30, 0x3A)) + bytes(range(0x41, 0x5B)) + bytes(range(0x61, 0x7B))
    if passes_reserved:
        keep += b":/?#[]@!$&'()*+,;="
    out, i = [], 0
    while i < len(raw):
        b = raw[i]
        if b in keep:
            out.append(chr(b))
        elif passes_reserved and re.fullmatch(rb"%[0-9A-Fa-f]{2}", raw[i : i + 3]):
            out.append(raw[i : i + 3].decode("ascii"))
            i += 3
            continue
        else:
            out.append(f"%{b:02X}")
        i += 1
    return "".join(out)


def independent_expand(template: str, variables: dict) -> str | None:
    """The expansion by sections 3.1 and 3.2.2 to 3.2.9, or None where it is refused: a prefix of
    a composite value, or a value no UTF-8 encodes."""
    try:
        return by_sections(template, variables)
    except UnicodeEncodeError:
        return None


def by_sections(template: str, variables: dict) -> str | None:
    pieces = re.split(r"(\{[^}]*\})", template)
    out = []
    for piece in pieces:
        if not piece.startswith("{"):
            out.append("".join(c if ord(c) < 0x80 else octets(c, False) for c in piece))
            continue
        body = piece[1:-1]
        op = body[0] if body[0] in LEADS else ""
        reserved = op in ("+", "#")
        found = []
        for spec in body[len(op) :].split(","):
            m = re.fullmatch(r"(.+?)(?::([0-9]+)|(\*))?", spec)
            name, length, star = m.group(1), m.group(2), m.group(3)
            value = variables.get(name)
            if value is None or value == []:
                continue
            if length is not None and not isinstance(value, str):
                return None
            if isinstance(value, str):
                cut = value[: int(length)] if length else value
                if op in NAMED:
                    found.append(name + (NAMED[op] if cut == "" else "=" + octets(cut, False)))
                else:
                    found.append(octets(cut, reserved))
            elif isinstance(value[0], tuple):
                if star and op in NAMED:
                    found.append(JOINS[op].join(
                        octets(k, False) + (NAMED[op] if v == "" else "=" + octets(v, False))
                        for k, v in value))  # fmt: skip
                elif star:
                    found.append(JOINS.get(op, ",").join(
                        octets(k, reserved) + ("" if v == "" else "=" + octets(v, reserved))
                        for k, v in value))  # fmt: skip
                else:
                    flat = ",".join(
                        octets(k, reserved) + "," + octets(v, reserved) for k, v in value
                    )
                    found.append((name + "=" if op in NAMED else "") + flat)
            elif star and op in NAMED:
                found.append(
                    JOINS[op].join(
                        name + (NAMED[op] if v == "" else "=" + octets(v, False)) for v in value
                    )
                )
            elif star:
                found.append(JOINS.get(op, ",").join(octets(v, reserved) for v in value))
            else:
                flat = ",".join(octets(v, reserved) for v in value)
                found.append((name + "=" if op in NAMED else "") + flat)
        if found:
            out.append(LEADS.get(op, "") + JOINS.get(op, ",").join(found))
    return "".join(out)
