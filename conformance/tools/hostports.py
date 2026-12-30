"""A host and port (RFC 3986 sections 3.2.2 and 3.2.3), answered twice. The scan, written from the
rules ``../cases/README.md`` states, finds the delimiters, then judges the host as the ``host``
format's scan does, then a port's absence, then the port's characters, then its value. The
independent reading splits the text by the ABNF's ``host [":" port]`` as a regular expression,
reads the host as the ``host`` format's independent reading does, and the port as a decimal number.

A text is a list of code points. A scan answers ``("accepted", value)`` or
``("refused", reason, index)``.
"""

from __future__ import annotations

import re

import names

LARGEST_PORT = 65535


def scan_host_port(t: list[int], options: dict | None = None):
    """Under ``refuse_idn`` the host is read so, and its ``INTERNATIONALIZED_LABEL`` is ``HOST``;
    under ``refuse_no_port`` a text with no port, or an empty one, is ``MISSING_PORT`` at its
    length, judged after the host."""
    options = options or {}
    n = len(t)
    if t and t[0] == ord("["):
        close = t.index(ord("]")) if ord("]") in t else -1
        if close < 0:
            return ("refused", "UNCLOSED_IP_LITERAL", 0)
        host_to = close + 1
        if host_to < n and t[host_to] != ord(":"):
            return ("refused", "AFTER_IP_LITERAL", host_to)
        colon = host_to if host_to < n else -1
    else:
        colon = t.index(ord(":")) if ord(":") in t else -1
        second = t.index(ord(":"), colon + 1) if colon >= 0 and ord(":") in t[colon + 1 :] else -1
        if second >= 0:
            return ("refused", "UNBRACKETED_IPV6", second)
        host_to = colon if colon >= 0 else n
    host = names.scan_host(t[:host_to], options.get("refuse_idn") is True)
    if host[0] == "refused":
        return ("refused", "HOST_TOO_LONG" if host[1] == "NAME_TOO_LONG" else "HOST", host[2])
    value = {"host": host[1]}
    if options.get("refuse_no_port") is True and (colon < 0 or colon + 1 == n):
        return ("refused", "MISSING_PORT", n)
    if colon >= 0 and colon + 1 < n:
        for i in range(colon + 1, n):
            if not ord("0") <= t[i] <= ord("9"):
                return ("refused", "PORT", i)
        port = int("".join(map(chr, t[colon + 1 :])))
        if port > LARGEST_PORT:
            return ("refused", "PORT_RANGE", colon + 1)
        value["port"] = port
    return ("accepted", value)


def written_host_port(value: dict) -> str:
    host = value["host"]
    text = names.written_host(host)
    if host["kind"] == "ipv6":
        text = f"[{text}]"
    return text if "port" not in value else f"{text}:{value['port']}"


SPLIT = re.compile(r"(\[[^\]]*\]|[^:\[\]]*)(?::([0-9]*))?", re.DOTALL)


def independent_host_port(t: list[int], options: dict | None = None) -> dict | None:
    options = options or {}
    text = "".join(map(chr, t))
    m = SPLIT.fullmatch(text)
    if m is None:
        return None
    host, port = m.group(1), m.group(2)
    read = names.independent_host([ord(c) for c in host], options.get("refuse_idn") is True)
    if read is None or (options.get("refuse_no_port") is True and not port):
        return None
    if port and int(port) > LARGEST_PORT:
        return None
    return {"host": read} if not port else {"host": read, "port": int(port)}
