"""Host names and hosts: the scan ``../cases/README.md``'s rules give, and what can be read
independently of it.

The scan judges a label by IDNA2008 as RFC 5891 section 5.4 asks: RFC 5892's derived property,
computed here by section 3's algorithm over Python's ``unicodedata``, with the properties that
module lacks: Default_Ignorable_Code_Point and Hangul_Syllable_Type below, and Script and
Joining_Type from ``ucd.py``'s tables, read of a code point only where ``unicodedata`` assigns it;
RFC 5892 Appendix A's contextual rules; and RFC 5893's Bidi rule. ``write_cases.py`` asks only of
characters whose answer is the same in every Unicode version from the README's floor to its
ceiling, and names the version where an answer turns on one (an unassigned code point).

The independent reading is Python's Punycode codec, ``encodings.punycode``, for the conversion
between a U-label and an A-label, and RFC 1123's LDH syntax as a regular expression, for a name of
ASCII labels. IDNA2008's own verdict over a character beyond ASCII has no second derivation here.
"""

from __future__ import annotations

import bisect
import re
import unicodedata

import addresses
import ucd

HOST_UNICODE = tuple(map(int, unicodedata.unidata_version.split(".")[:2]))
UCD_UNICODE = tuple(map(int, ucd.VERSION.split(".")[:2]))
if HOST_UNICODE > UCD_UNICODE:
    raise SystemExit(
        f"names.py: Python's unicodedata is Unicode {unicodedata.unidata_version}, newer than the"
        f" {ucd.VERSION} of ucd.py's Script and Joining_Type: write them again from that version's"
        " UCD with ucd.py --write"
    )

# RFC 5892 section 2.6.
EXCEPTIONS = {
    **dict.fromkeys([0x00DF, 0x03C2, 0x06FD, 0x06FE, 0x0F0B, 0x3007], "PVALID"),
    **dict.fromkeys([0x00B7, 0x0375, 0x05F3, 0x05F4, 0x30FB, *range(0x0660, 0x066A),
                     *range(0x06F0, 0x06FA)], "CONTEXTO"),
    **dict.fromkeys([0x0640, 0x07FA, 0x302E, 0x302F, *range(0x3031, 0x3036), 0x303B],
                    "DISALLOWED"),
}  # fmt: skip
# Unicode's DerivedCoreProperties Default_Ignorable_Code_Point, which unicodedata lacks.
DEFAULT_IGNORABLE = [(0x00AD, 0x00AD), (0x034F, 0x034F), (0x061C, 0x061C), (0x115F, 0x1160),
                     (0x17B4, 0x17B5), (0x180B, 0x180F), (0x200B, 0x200F), (0x202A, 0x202E),
                     (0x2060, 0x206F), (0x3164, 0x3164), (0xFE00, 0xFE0F), (0xFEFF, 0xFEFF),
                     (0xFFA0, 0xFFA0), (0xFFF0, 0xFFF8), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A),
                     (0xE0000, 0xE0FFF)]  # fmt: skip
# RFC 5892 section 2.4's blocks, and section 2.9's conjoining jamo (Hangul_Syllable_Type L, V, T).
IGNORABLE_BLOCKS = [(0x20D0, 0x20FF), (0x1D100, 0x1D1FF), (0x1D200, 0x1D24F)]
OLD_HANGUL_JAMO = [(0x1100, 0x11FF), (0xA960, 0xA97C), (0xD7B0, 0xD7C6), (0xD7CB, 0xD7FB)]
# Script and Joining_Type, ``ucd.py``'s, as runs sorted by their first code point.
SCRIPT_RUNS = sorted((lo, hi, name) for name, runs in ucd.SCRIPTS.items() for lo, hi in runs)
JOINING_RUNS = sorted((lo, hi, kind) for kind, runs in ucd.JOINING.items() for lo, hi in runs)
LDH_LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"


def within(cp: int, ranges) -> bool:
    return any(lo <= cp <= hi for lo, hi in ranges)


def is_assigned(cp: int) -> bool:
    return unicodedata.category(chr(cp)) != "Cn"


def run_of(runs: list[tuple[int, int, str]], cp: int) -> str | None:
    at = bisect.bisect_right(runs, (cp, 0x110000, "")) - 1
    return runs[at][2] if at >= 0 and runs[at][0] <= cp <= runs[at][1] else None


def script(cp: int) -> str | None:
    """The code point's Script, where it is one of RFC 5892 Appendix A's five and the host's
    ``unicodedata`` assigns it; otherwise None."""
    return run_of(SCRIPT_RUNS, cp) if is_assigned(cp) else None


def joining_type(cp: int) -> str:
    """The code point's Joining_Type: ``ArabicShaping.txt``'s where it lists it, otherwise T for a
    nonspacing or enclosing mark or a format character and U for any other, as that file's header
    says; U where the host's ``unicodedata`` does not assign it."""
    if not is_assigned(cp):
        return "U"
    found = run_of(JOINING_RUNS, cp)
    if found is not None:
        return found
    return "T" if unicodedata.category(chr(cp)) in ("Mn", "Me", "Cf") else "U"


def is_noncharacter(cp: int) -> bool:
    return 0xFDD0 <= cp <= 0xFDEF or cp & 0xFFFE == 0xFFFE


def derived_property(cp: int) -> str:
    """RFC 5892 section 3's algorithm, its steps in its order."""
    if cp in EXCEPTIONS:
        return EXCEPTIONS[cp]
    if 0xD800 <= cp <= 0xDFFF:
        return "DISALLOWED"
    c = chr(cp)
    category = unicodedata.category(c)
    if category == "Cn" and not is_noncharacter(cp):
        return "UNASSIGNED"
    if chr(cp) in "abcdefghijklmnopqrstuvwxyz0123456789-":
        return "PVALID"
    if cp in (0x200C, 0x200D):
        return "CONTEXTJ"
    nfkc = unicodedata.normalize
    if nfkc("NFKC", nfkc("NFKC", c).casefold()) != c:
        return "DISALLOWED"
    if within(cp, DEFAULT_IGNORABLE) or c.isspace() or is_noncharacter(cp):
        return "DISALLOWED"
    if within(cp, IGNORABLE_BLOCKS) or within(cp, OLD_HANGUL_JAMO):
        return "DISALLOWED"
    if category in ("Ll", "Lu", "Lo", "Nd", "Lm", "Mn", "Mc"):
        return "PVALID"
    return "DISALLOWED"


def is_virama(cp: int) -> bool:
    return unicodedata.combining(chr(cp)) == 9


def context_holds(label: list[int], i: int) -> bool:
    """RFC 5892 Appendix A's rule for the CONTEXTJ or CONTEXTO code point at ``i``."""
    cp = label[i]
    before = label[i - 1] if i > 0 else None
    after = label[i + 1] if i + 1 < len(label) else None
    if cp in (0x200C, 0x200D):
        if before is not None and is_virama(before):
            return True
        if cp == 0x200D:
            return False
        j = i - 1
        while j >= 0 and joining_type(label[j]) == "T":
            j -= 1
        if j < 0 or joining_type(label[j]) not in ("L", "D"):
            return False
        j = i + 1
        while j < len(label) and joining_type(label[j]) == "T":
            j += 1
        return j < len(label) and joining_type(label[j]) in ("R", "D")
    if cp == 0x00B7:
        return before == 0x6C and after == 0x6C
    if cp == 0x0375:
        return after is not None and script(after) == "Greek"
    if cp in (0x05F3, 0x05F4):
        return before is not None and script(before) == "Hebrew"
    if cp == 0x30FB:
        return any(script(c) in ("Hiragana", "Katakana", "Han") for c in label)
    if 0x0660 <= cp <= 0x0669:
        return not any(0x06F0 <= c <= 0x06F9 for c in label)
    if 0x06F0 <= cp <= 0x06F9:
        return not any(0x0660 <= c <= 0x0669 for c in label)
    raise SystemExit(f"no contextual rule for U+{cp:04X}")


def character_violation(label: list[int]) -> int | None:
    for i, cp in enumerate(label):
        prop = derived_property(cp)
        if prop in ("DISALLOWED", "UNASSIGNED"):
            return i
        if prop in ("CONTEXTJ", "CONTEXTO") and not context_holds(label, i):
            return i
    return None


def bidi(cp: int) -> str:
    return unicodedata.bidirectional(chr(cp))


def has_right_to_left(label: list[int]) -> bool:
    return any(bidi(c) in ("R", "AL", "AN") for c in label)


def breaks_bidi_rule(label: list[int]) -> bool:
    """RFC 5893 section 2's six conditions."""
    classes = [bidi(c) for c in label]
    if not classes or classes[0] not in ("L", "R", "AL"):
        return True
    end = len(classes)
    while end > 0 and classes[end - 1] == "NSM":
        end -= 1
    if classes[0] in ("R", "AL"):
        allowed = {"R", "AL", "AN", "EN", "ES", "CS", "ET", "ON", "BN", "NSM"}
        if any(c not in allowed for c in classes):
            return True
        if end == 0 or classes[end - 1] not in ("R", "AL", "EN", "AN"):
            return True
        return "EN" in classes and "AN" in classes
    allowed = {"L", "EN", "ES", "CS", "ET", "ON", "BN", "NSM"}
    if any(c not in allowed for c in classes):
        return True
    return end == 0 or classes[end - 1] not in ("L", "EN")


def punycode_encode(label: list[int]) -> str:
    return "".join(map(chr, label)).encode("punycode").decode("ascii")


def punycode_decode(rest: str) -> list[int] | None:
    # RFC 3492 section 6.2 consumes the delimiter only after a basic code point, so a `-` that is
    # first and alone is read as a digit, which it is not. Python's codec consumes it.
    if rest.rfind("-") == 0:
        return None
    try:
        decoded = rest.encode("ascii").decode("punycode")
    except (UnicodeError, OverflowError):
        # The codec raises OverflowError where a digit run's integer passes what a C ssize_t holds,
        # far past maxint: the label is no A-label, as where any integer passes maxint.
        return None
    cps = [ord(c) for c in decoded]
    return None if any(0xD800 <= c <= 0xDFFF for c in cps) else cps


def fold(label: list[int]) -> list[int]:
    return [c + 32 if 65 <= c <= 90 else c for c in label]


def u_label_problem(label: list[int]):
    """RFC 5891 section 5.4's checks over a folded label: ``(reason, offset)`` or None."""
    if [ord(c) for c in unicodedata.normalize("NFC", "".join(map(chr, label)))] != label:
        return ("NOT_NFC", 0)
    if len(label) >= 4 and label[2] == label[3] == ord("-"):
        return ("RESERVED_HYPHENS", 2)
    if label[0] == ord("-") or label[-1] == ord("-"):
        return ("LABEL_HYPHEN", 0 if label[0] == ord("-") else len(label) - 1)
    if unicodedata.category(chr(label[0])).startswith("M"):
        return ("LEADING_COMBINING_MARK", 0)
    violation = character_violation(label)
    return None if violation is None else ("CHARACTER_NOT_PERMITTED", violation)


def ldh_problem(label: list[int]):
    for i, c in enumerate(label):
        if not (97 <= c <= 122 or 48 <= c <= 57 or c == 45):
            return ("LABEL_CHARACTER", i)
    if label[0] == 45 or label[-1] == 45:
        return ("LABEL_HYPHEN", 0 if label[0] == 45 else len(label) - 1)
    if len(label) >= 4 and label[2] == label[3] == 45:
        return ("RESERVED_HYPHENS", 2)
    return None


def too_long_unread(label: list[int]) -> bool:
    """Whether a label's size alone puts its A-label past 63 octets: ``xn--`` and, for each
    character of a U-label, one at least. The label is refused for it before its characters are
    judged, whose rules and Punycode take time square in its length."""
    return len(label) > (63 if all(c < 0x80 for c in label) else 59)


def is_internationalized(label: list[int]) -> bool:
    """Whether a label, folded, begins ``xn--``, as ``NOT_AN_A_LABEL`` reads one, or holds a
    character beyond ASCII: a label ``refuse_idn`` refuses."""
    return any(c >= 0x80 for c in label) or label[:4] == [ord(c) for c in "xn--"]


def scan_host_name(t: list[int], refuse_idn: bool = False):
    """``("accepted", {"ascii": .., "unicode": ..})`` or ``("refused", reason, index)``, the
    index None for NAME_TOO_LONG. Under ``refuse_idn`` a label that is internationalized is
    refused for ``INTERNATIONALIZED_LABEL`` at its start, first of its checks after
    ``LABEL_TOO_LONG`` where its size alone tells."""
    if not t:
        return ("refused", "EMPTY", 0)
    if ord("%") in t:
        return ("refused", "PERCENT_ENCODED", t.index(ord("%")))
    if t[-1] == ord("."):
        return ("refused", "TRAILING_DOT", len(t) - 1)
    unicode_labels, ascii_labels, starts, idn = [], [], [], False
    start = 0
    while True:
        dot = t.index(ord("."), start) if ord(".") in t[start:] else len(t)
        written = t[start:dot]
        starts.append(start)
        if not written:
            return ("refused", "EMPTY_LABEL", start)
        label = fold(written)
        if too_long_unread(label):
            return ("refused", "LABEL_TOO_LONG", start)
        if refuse_idn and is_internationalized(label):
            return ("refused", "INTERNATIONALIZED_LABEL", start)
        if all(c < 0x80 for c in label):
            text = "".join(map(chr, label))
            if text.startswith("xn--"):
                u_label = punycode_decode(text[4:])
                if u_label is None or all(c < 0x80 for c in u_label):
                    return ("refused", "NOT_AN_A_LABEL", start)
                problem = u_label_problem(u_label)
                if problem:
                    return ("refused", problem[0], start)
                if punycode_encode(u_label) != text[4:]:
                    return ("refused", "NOT_AN_A_LABEL", start)
                unicode_labels.append(u_label)
                idn = True
            else:
                problem = ldh_problem(label)
                if problem:
                    return ("refused", problem[0], start + problem[1])
                unicode_labels.append(label)
            ascii_labels.append(text)
        else:
            problem = u_label_problem(label)
            if problem:
                return ("refused", problem[0], start + problem[1])
            unicode_labels.append(label)
            ascii_labels.append("xn--" + punycode_encode(label))
            idn = True
        if len(ascii_labels[-1]) > 63:
            return ("refused", "LABEL_TOO_LONG", start)
        last_start = start
        if dot == len(t):
            break
        start = dot + 1
    if unicodedata.category(chr(unicode_labels[-1][0])) == "Nd":
        return ("refused", "LAST_LABEL_DIGIT", last_start)
    if idn and any(map(has_right_to_left, unicode_labels)):
        for label, at in zip(unicode_labels, starts, strict=True):
            if breaks_bidi_rule(label):
                return ("refused", "BIDI_RULE", at)
    ascii_name = ".".join(ascii_labels)
    if len(ascii_name) > 253:
        return ("refused", "NAME_TOO_LONG", None)
    unicode_name = ".".join("".join(map(chr, label)) for label in unicode_labels)
    return ("accepted", {"ascii": ascii_name, "unicode": unicode_name})


def is_dotted_digits(t: list[int]) -> bool:
    return bool(t) and all(c == ord(".") or 48 <= c <= 57 for c in t)


def scan_host(t: list[int], refuse_idn: bool = False):
    """A host: an IPv6 address, bracketed or not, where the text begins ``[`` or holds ``:``; an
    IPv4 address; a refusal of dotted digits as one; and a host name, read under ``refuse_idn``
    where a host and port's option sets it."""
    if (t and t[0] == ord("[")) or ord(":") in t:
        if ord("%") in t:
            return ("refused", "ZONE_IDENTIFIER", t.index(ord("%")))
        bracketed = t[0] == ord("[")
        if not bracketed:
            scanned = addresses.scan_ipv6(t, 0, len(t))
            if scanned[0] == "accepted":
                return ("accepted", {"kind": "ipv6", "octets": scanned[1].hex()})
            return ("refused", "NOT_IPV6", scanned[2])
        if t[-1] == ord("]"):
            scanned = addresses.scan_ipv6(t, 1, len(t) - 1)
            if scanned[0] == "accepted":
                return ("accepted", {"kind": "ipv6", "octets": scanned[1].hex()})
        close = t.index(ord("]")) if ord("]") in t else -1
        scanned = addresses.scan_ipv6(t, 1, len(t) if close < 0 else close)
        if scanned[0] == "refused":
            return ("refused", "NOT_IPV6", scanned[2])
        return ("refused", "NOT_IPV6", len(t) if close < 0 else close + 1)
    v4 = addresses.scan_ipv4(t, 0, len(t))
    if v4[0] == "accepted":
        return ("accepted", {"kind": "ipv4", "octets": v4[1].hex()})
    if is_dotted_digits(t):
        return ("refused", "NOT_IPV4", v4[2])
    name = scan_host_name(t, refuse_idn)
    if name[0] == "refused":
        return name
    return ("accepted", {"kind": "name", **name[1]})


def written_host(value: dict) -> str:
    if value["kind"] == "name":
        return value["unicode"]
    return addresses.written_address(bytes.fromhex(value["octets"]))


# The independent reading


def independent_host_name(t: list[int], refuse_idn: bool = False) -> dict | None:
    """The name's two forms, by RFC 1123's LDH syntax and Python's Punycode codec, given the U-label
    verdict of the scan: None where a label is no LDH label, A-label or U-label, and under
    ``refuse_idn`` where a label, in lower case, begins ``xn--`` or is not of ASCII alone."""
    text = "".join(map(chr, t))
    if not text or text.endswith(".") or len(text.encode("utf-8", "surrogatepass")) > 1000:
        return None
    if refuse_idn and any(not x.isascii() or x.lower().startswith("xn--") for x in text.split(".")):
        return None
    ascii_labels, unicode_labels = [], []
    for label in text.split("."):
        lower = label.lower() if label.isascii() else label
        if lower.isascii():
            if not re.fullmatch(LDH_LABEL, lower):
                return None
            if lower[2:4] == "--":
                if not lower.startswith("xn--"):
                    return None
                try:
                    u = lower[4:].encode("ascii").decode("punycode")
                except (UnicodeError, OverflowError):
                    return None
                if u.isascii() or u.encode("punycode").decode("ascii") != lower[4:]:
                    return None
                if u_label_problem([ord(c) for c in u]):
                    return None
                unicode_labels.append(u)
            else:
                unicode_labels.append(lower)
            ascii_labels.append(lower)
        else:
            folded = "".join(c.lower() if c.isascii() else c for c in label)
            if u_label_problem([ord(c) for c in folded]):
                return None
            a = "xn--" + folded.encode("punycode").decode("ascii")
            if len(a) > 63:
                return None
            ascii_labels.append(a)
            unicode_labels.append(folded)
    ascii_name = ".".join(ascii_labels)
    last = unicode_labels[-1]
    if len(ascii_name) > 253 or unicodedata.category(last[0]) == "Nd":
        return None
    labels = [[ord(c) for c in u] for u in unicode_labels]
    if (
        any(a.startswith("xn--") for a in ascii_labels)
        and any(map(has_right_to_left, labels))
        and any(map(breaks_bidi_rule, labels))
    ):
        return None
    return {"ascii": ascii_name, "unicode": ".".join(unicode_labels)}


def independent_host(t: list[int], refuse_idn: bool = False) -> dict | None:
    text = "".join(map(chr, t))
    inner = text[1:-1] if text.startswith("[") and text.endswith("]") else text
    if text.startswith("[") or ":" in text:
        octets = addresses.independent_address("ipv6", [ord(c) for c in inner])
        return None if octets is None else {"kind": "ipv6", "octets": octets.hex()}
    octets = addresses.independent_address("ipv4", t)
    if octets is not None:
        return {"kind": "ipv4", "octets": octets.hex()}
    if re.fullmatch(r"[0-9.]+", text):
        return None
    name = independent_host_name(t, refuse_idn)
    return None if name is None else {"kind": "name", **name}
