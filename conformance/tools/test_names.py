"""The tools' own tests of what no case of the suite holds them to: ``ucd.py``'s tables as
``names.py`` reads them, and Python's Punycode codec refused where it raised.

usage: python3 -m unittest   # from this directory
"""

from __future__ import annotations

import unicodedata
import unittest

import names
import punycode
import ucd

NOT_PERMITTED = "CHARACTER_NOT_PERMITTED"


def points(text: str) -> list[int]:
    return [ord(c) for c in text]


class Script(unittest.TestCase):
    def test_the_five_scripts_beyond_the_old_table(self) -> None:
        # Each was outside the table names.py held for the suite's own code points.
        for cp, script in [
            (0x0375, "Greek"),
            (0x1D26, "Greek"),
            (0x2126, "Greek"),
            (0x05F3, "Hebrew"),
            (0x309D, "Hiragana"),
            (0x30FD, "Katakana"),
            (0x31F0, "Katakana"),
            (0x3005, "Han"),
            (0x3007, "Han"),
            (0x3400, "Han"),
            (0x20000, "Han"),
        ]:
            with self.subTest(cp=f"U+{cp:04X}"):
                assert names.script(cp) == script

    def test_none_of_the_five(self) -> None:
        for cp in [0x0061, 0x0374, 0x30FB, 0x0627, 0x0378]:
            with self.subTest(cp=f"U+{cp:04X}"):
                assert names.script(cp) is None

    def test_a_code_point_the_host_does_not_assign_has_none(self) -> None:
        # The tables are of a newer Unicode than the host may be: what they hold of a code point
        # the host leaves unassigned is not read. On Unicode 15.1, CJK Extension J is such.
        unassigned = [
            cp
            for runs in ucd.SCRIPTS.values()
            for lo, hi in runs
            for cp in range(lo, hi + 1)
            if unicodedata.category(chr(cp)) == "Cn"
        ]
        if names.HOST_UNICODE < (17, 0):
            assert 0x323B0 in unassigned
        assert all(names.script(cp) is None for cp in unassigned)


class JoiningType(unittest.TestCase):
    def test_the_listed_and_the_derived(self) -> None:
        for cp, kind in [
            (0x0647, "D"),
            (0x0628, "D"),
            (0x0627, "R"),
            (0x0621, "U"),
            (0x200D, "C"),
            (0xA872, "L"),
            (0x064B, "T"),
            (0x0600, "U"),
            (0x0301, "T"),
            (0x200B, "T"),
            (0x0061, "U"),
            (0x0378, "U"),
        ]:
            with self.subTest(cp=f"U+{cp:04X}"):
                assert names.joining_type(cp) == kind

    def test_a_code_point_the_host_does_not_assign_is_non_joining(self) -> None:
        unassigned = [
            cp
            for runs in ucd.JOINING.values()
            for lo, hi in runs
            for cp in range(lo, hi + 1)
            if unicodedata.category(chr(cp)) == "Cn"
        ]
        assert all(names.joining_type(cp) == "U" for cp in unassigned)


class Contexts(unittest.TestCase):
    def test_a_middle_dot_beside_a_kana_or_han_of_the_data(self) -> None:
        texts = ["\u3007\u30fb", "\u309d\u30fb", "\u30fd\u30fb", "\u30fb\u3400", "\u30fb\U00020000"]
        for text in texts:
            with self.subTest(text=text):
                assert names.scan_host_name(points(text))[0] == "accepted"

    def test_the_text_where_the_hub_and_the_ports_parted(self) -> None:
        # U+30FB twice, then 2, NUL and U+3007: the dots hold by the U+3007, and the NUL is refused.
        text = "\u30fb\u30fb2\x00\u3007=1z"
        assert names.scan_host_name(points(text)) == ("refused", NOT_PERMITTED, 3)

    def test_a_keraia_before_a_greek_letter_of_the_data(self) -> None:
        assert names.scan_host_name(points("\u0375\u1d26"))[0] == "accepted"
        assert names.scan_host_name(points("\u0375\u0375")) == ("refused", NOT_PERMITTED, 1)

    def test_a_non_joiner_between_two_letters_of_the_data(self) -> None:
        assert names.scan_host_name(points("\u0647\u200c\u0627"))[0] == "accepted"
        assert names.scan_host_name(points("\u0627\u200c\u0647")) == ("refused", NOT_PERMITTED, 1)


class Overflow(unittest.TestCase):
    TEXT = "9" * 26 + "a"

    def test_the_codec_raises_it(self) -> None:
        try:
            self.TEXT.encode("ascii").decode("punycode")
        except OverflowError:
            return
        raise AssertionError("the codec no longer raises OverflowError: the catch may go")

    def test_each_reading_refuses_it(self) -> None:
        name = points(f"xn--{self.TEXT}.example")
        assert names.punycode_decode(self.TEXT) is None
        assert names.independent_host_name(name) is None
        assert punycode.independent_decode(points(self.TEXT)) is None
        assert names.scan_host_name(name) == ("refused", "NOT_AN_A_LABEL", 0)
        assert punycode.read(points(self.TEXT)) == ("refused", "OVERFLOW", 0)


class Tables(unittest.TestCase):
    def test_runs_sorted_and_apart(self) -> None:
        for table in (ucd.SCRIPTS, ucd.JOINING):
            for key, runs in table.items():
                with self.subTest(key=key):
                    assert all(a <= b for a, b in runs)
                    assert all(runs[i][1] + 1 < runs[i + 1][0] for i in range(len(runs) - 1))

    def test_no_code_point_of_two_kinds(self) -> None:
        for table in (ucd.SCRIPTS, ucd.JOINING):
            runs = sorted(run for runs in table.values() for run in runs)
            assert all(runs[i][1] < runs[i + 1][0] for i in range(len(runs) - 1))

    def test_the_host_is_no_newer_than_the_tables(self) -> None:
        assert names.HOST_UNICODE <= names.UCD_UNICODE


if __name__ == "__main__":
    unittest.main()
