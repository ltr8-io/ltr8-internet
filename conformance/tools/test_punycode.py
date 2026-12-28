"""The tools' own tests of what no case of the suite holds them to: Python's Punycode codec refused
where it raises.

usage: python3 -m unittest   # from this directory
"""

from __future__ import annotations

import unittest

import punycode


class Overflow(unittest.TestCase):
    TEXT = "9" * 26 + "a"

    def test_the_codec_raises_it(self) -> None:
        try:
            self.TEXT.encode("ascii").decode("punycode")
        except (OverflowError, UnicodeError):  # OverflowError from 3.13, UnicodeError in 3.12
            return
        raise AssertionError("the codec no longer raises for it: the catch may go")

    def test_each_reading_refuses_it(self) -> None:
        points = [ord(c) for c in self.TEXT]
        assert punycode.independent_decode(points) is None
        assert punycode.read(points) == ("refused", "OVERFLOW", 0)


if __name__ == "__main__":
    unittest.main()
