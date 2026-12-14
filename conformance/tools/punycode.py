"""RFC 3492's Punycode with IDNA's parameters (section 5), written from the decoding and encoding
procedures of sections 6.2 and 6.3: the scan of the format ``punycode``. The integers are held to
``MAXINT``, 2^31 - 1, the library's own choice of section 6.4's maxint; ``None`` holds them to
none, to tell the cases that rest on that choice from the rest. ``read`` and ``write`` hold the
Punycode to ``LONGEST`` octets, what RFC 1035's 63 of a label leave after ``xn--``. The independent
reading is Python's ``punycode`` codec.
"""

from __future__ import annotations

BASE, TMIN, TMAX, SKEW, DAMP = 36, 1, 26, 38, 700
INITIAL_BIAS, INITIAL_N = 72, 128
MAXINT = 2**31 - 1
DELIMITER = ord("-")
LONGEST = 59


def adapt(delta: int, points: int, first: bool) -> int:
    delta = delta // DAMP if first else delta // 2
    delta += delta // points
    k = 0
    while delta > ((BASE - TMIN) * TMAX) // 2:
        delta //= BASE - TMIN
        k += BASE
    return k + (BASE - TMIN + 1) * delta // (delta + SKEW)


def digit_value(c: int) -> int:
    if ord("a") <= c <= ord("z"):
        return c - ord("a")
    if ord("A") <= c <= ord("Z"):
        return c - ord("A")
    if ord("0") <= c <= ord("9"):
        return c - ord("0") + 26
    return -1


def threshold(k: int, bias: int) -> int:
    return TMIN if k <= bias else min(k - bias, TMAX)


def over(value: int, maxint: int | None) -> bool:
    return maxint is not None and value > maxint


def decode(t: list[int], maxint: int | None = MAXINT):
    """``("accepted", code points)`` or ``("refused", reason, index)``: section 6.2, failing at the
    first code point that breaks it. An integer's refusal is at its first digit."""
    b = max((i for i, c in enumerate(t) if c == DELIMITER), default=0)
    for i, c in enumerate(t[:b]):
        if c >= 0x80:
            return ("refused", "NOT_BASIC", i)
    output = list(t[:b])
    pos = b + 1 if b > 0 else 0
    n, i, bias = INITIAL_N, 0, INITIAL_BIAS
    while pos < len(t):
        start, old, w, k = pos, i, 1, BASE
        while True:
            if pos >= len(t):
                return ("refused", "TRUNCATED", len(t))
            digit = digit_value(t[pos])
            if digit < 0:
                return ("refused", "DIGIT", pos)
            pos += 1
            if over(i + digit * w, maxint):
                return ("refused", "OVERFLOW", start)
            i += digit * w
            t_k = threshold(k, bias)
            if digit < t_k:
                break
            if over(w * (BASE - t_k), maxint):
                return ("refused", "OVERFLOW", start)
            w *= BASE - t_k
            k += BASE
        bias = adapt(i - old, len(output) + 1, old == 0)
        if over(n + i // (len(output) + 1), maxint):
            return ("refused", "OVERFLOW", start)
        n += i // (len(output) + 1)
        i %= len(output) + 1
        if n > 0x10FFFF or 0xD800 <= n <= 0xDFFF:
            return ("refused", "CODE_POINT", start)
        output.insert(i, n)
        i += 1
    return ("accepted", output)


def encode(cps: list[int], maxint: int | None = MAXINT) -> str | None:
    """Section 6.3's encoding, digits in lower case and basic code points as given; ``None`` where
    an integer passes ``maxint``."""
    output = [chr(c) for c in cps if c < 0x80]
    b = h = len(output)
    if b:
        output.append("-")
    n, delta, bias = INITIAL_N, 0, INITIAL_BIAS
    while h < len(cps):
        m = min(c for c in cps if c >= n)
        if over(delta + (m - n) * (h + 1), maxint):
            return None
        delta += (m - n) * (h + 1)
        n = m
        for c in cps:
            if c < n:
                delta += 1
                if over(delta, maxint):
                    return None
            if c == n:
                q, k = delta, BASE
                while True:
                    t_k = threshold(k, bias)
                    if q < t_k:
                        break
                    output.append(digit(t_k + (q - t_k) % (BASE - t_k)))
                    q = (q - t_k) // (BASE - t_k)
                    k += BASE
                output.append(digit(q))
                bias = adapt(delta, h + 1, h == b)
                delta = 0
                h += 1
        delta += 1
        n += 1
    return "".join(output)


def digit(d: int) -> str:
    return chr(ord("a") + d) if d < 26 else chr(ord("0") + d - 26)


def read(t: list[int]):
    """``decode``, of a text of more than ``LONGEST`` octets of UTF-8 refused before it is read."""
    if sum(1 + (c > 0x7F) + (c > 0x7FF) + (c > 0xFFFF) for c in t) > LONGEST:
        return ("refused", "TOO_LONG", 0)
    return decode(t)


def write(cps: list[int]) -> str | None:
    """``encode``, or ``None`` where the Punycode has more than ``LONGEST`` octets. Each code point
    takes one at least, so a text of more is refused unencoded. Within that no integer passes
    ``MAXINT``."""
    if len(cps) > LONGEST:
        return None
    encoded = encode(cps)
    assert encoded is not None, cps
    return encoded if len(encoded) <= LONGEST else None


def independent_decode(t: list[int]) -> list[int] | None:
    """Python's codec, but where it departs from section 6.2: a text whose only delimiter is its
    first character consumes no delimiter, and the ``-`` is then no digit. A text of more than 59
    octets is none."""
    if len("".join(map(chr, t)).encode("utf-8", "surrogatepass")) > 59:
        return None
    if t and t[0] == DELIMITER and DELIMITER not in t[1:]:
        return None
    try:
        decoded = "".join(map(chr, t)).encode("ascii").decode("punycode")
    except (UnicodeError, ValueError):
        return None
    return [ord(c) for c in decoded]


def independent_encode(cps: list[int]) -> str:
    return "".join(map(chr, cps)).encode("punycode", "surrogatepass").decode("ascii")
