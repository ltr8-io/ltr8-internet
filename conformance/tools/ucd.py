"""Two properties of Unicode that Python's ``unicodedata`` lacks and RFC 5892 Appendix A reads: the
Script of the five scripts its rules name, from the UCD's ``Scripts.txt``, and every Joining_Type
that ``ArabicShaping.txt`` lists, both of Unicode ``VERSION``, as ranges of code points.

The tables below are this file's own, so no tool reads another checkout as it runs. They are
written from the UCD's two files by ``--write`` and held to them by ``--verify``: DIR is a
directory holding ``Scripts.txt`` and ``ArabicShaping.txt`` of ``VERSION``, as
https://www.unicode.org/Public/18.0.0/ucd/ serves them, or as ltr8-unicode-identifier's
``ucd/18.0.0/`` holds them. ``names.py`` reads a property here only of a code point that the host's
``unicodedata`` assigns, so a host of an older version reads none of a later character; and it
refuses to run where the host's Unicode is newer than ``VERSION``, until the tables are written
again from that version's files.

usage: ucd.py --verify DIR   # exits 1 where a table differs from DIR's files, or a file is absent
       ucd.py --write DIR    # writes the tables of this file from DIR's files
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

VERSION = "18.0.0"
FIVE = ("Greek", "Hebrew", "Hiragana", "Katakana", "Han")
KINDS = ("C", "D", "L", "R", "T", "U")

# fmt: off
# tables: begin
SCRIPTS = {
    "Greek": (
        (0x0370, 0x0373), (0x0375, 0x0377), (0x037A, 0x037D), (0x037F, 0x037F),
        (0x0384, 0x0384), (0x0386, 0x0386), (0x0388, 0x038A), (0x038C, 0x038C),
        (0x038E, 0x03A1), (0x03A3, 0x03E1), (0x03F0, 0x03FF), (0x1D26, 0x1D2A),
        (0x1D5D, 0x1D61), (0x1D66, 0x1D6A), (0x1DBF, 0x1DBF), (0x1F00, 0x1F15),
        (0x1F18, 0x1F1D), (0x1F20, 0x1F45), (0x1F48, 0x1F4D), (0x1F50, 0x1F57),
        (0x1F59, 0x1F59), (0x1F5B, 0x1F5B), (0x1F5D, 0x1F5D), (0x1F5F, 0x1F7D),
        (0x1F80, 0x1FB4), (0x1FB6, 0x1FC4), (0x1FC6, 0x1FD3), (0x1FD6, 0x1FDB),
        (0x1FDD, 0x1FEF), (0x1FF2, 0x1FF4), (0x1FF6, 0x1FFE), (0x2126, 0x2126),
        (0xAB65, 0xAB65), (0x10140, 0x1018E), (0x101A0, 0x101A0), (0x1D200, 0x1D245),
        (0x1DFF3, 0x1DFF4),
    ),
    "Hebrew": (
        (0x0591, 0x05C9), (0x05D0, 0x05EA), (0x05EF, 0x05F4), (0xFB1D, 0xFB36),
        (0xFB38, 0xFB3C), (0xFB3E, 0xFB3E), (0xFB40, 0xFB41), (0xFB43, 0xFB44),
        (0xFB46, 0xFB4F),
    ),
    "Hiragana": (
        (0x3041, 0x3096), (0x309D, 0x309F), (0x1B001, 0x1B11F), (0x1B123, 0x1B123),
        (0x1B132, 0x1B132), (0x1B150, 0x1B152), (0x1F200, 0x1F200),
    ),
    "Katakana": (
        (0x30A1, 0x30FA), (0x30FD, 0x30FF), (0x31F0, 0x31FF), (0x32D0, 0x32FE),
        (0x3300, 0x3357), (0xFF66, 0xFF6F), (0xFF71, 0xFF9D), (0x1AFF0, 0x1AFF3),
        (0x1AFF5, 0x1AFFB), (0x1AFFD, 0x1AFFE), (0x1B000, 0x1B000), (0x1B120, 0x1B122),
        (0x1B124, 0x1B128), (0x1B155, 0x1B155), (0x1B164, 0x1B168),
    ),
    "Han": (
        (0x2E80, 0x2E99), (0x2E9B, 0x2EF3), (0x2F00, 0x2FD5), (0x3005, 0x3005),
        (0x3007, 0x3007), (0x3021, 0x3029), (0x3038, 0x303B), (0x3400, 0x4DBF),
        (0x4E00, 0x9FFF), (0xF900, 0xFA6D), (0xFA70, 0xFAD9), (0x16FE2, 0x16FE3),
        (0x16FF0, 0x16FF6), (0x20000, 0x2A6DF), (0x2A700, 0x2B81E), (0x2B820, 0x2CEAD),
        (0x2CEB0, 0x2EBE0), (0x2EBF0, 0x2EE5D), (0x2F800, 0x2FA1D), (0x30000, 0x3134A),
        (0x31350, 0x33479),
    ),
}
JOINING = {
    "C": (
        (0x0640, 0x0640), (0x07FA, 0x07FA), (0x0883, 0x0885), (0x180A, 0x180A),
        (0x200D, 0x200D),
    ),
    "D": (
        (0x0620, 0x0620), (0x0626, 0x0626), (0x0628, 0x0628), (0x062A, 0x062E),
        (0x0633, 0x063F), (0x0641, 0x0647), (0x0649, 0x064A), (0x066E, 0x066F),
        (0x0678, 0x0687), (0x069A, 0x06BF), (0x06C1, 0x06C2), (0x06CC, 0x06CC),
        (0x06CE, 0x06CE), (0x06D0, 0x06D1), (0x06FA, 0x06FC), (0x06FF, 0x06FF),
        (0x0712, 0x0714), (0x071A, 0x071D), (0x071F, 0x0727), (0x0729, 0x0729),
        (0x072B, 0x072B), (0x072D, 0x072E), (0x074E, 0x0758), (0x075C, 0x076A),
        (0x076D, 0x0770), (0x0772, 0x0772), (0x0775, 0x0777), (0x077A, 0x077F),
        (0x07CA, 0x07EA), (0x0841, 0x0845), (0x0848, 0x0848), (0x084A, 0x0853),
        (0x0855, 0x0855), (0x0860, 0x0860), (0x0862, 0x0865), (0x0868, 0x0868),
        (0x0886, 0x0886), (0x0889, 0x088D), (0x088F, 0x088F), (0x08A0, 0x08A9),
        (0x08AF, 0x08B0), (0x08B3, 0x08B8), (0x08BA, 0x08C8), (0x1807, 0x1807),
        (0x1820, 0x1878), (0x1887, 0x18A8), (0x18AA, 0x18AA), (0xA840, 0xA871),
        (0x10AC0, 0x10AC4), (0x10AD3, 0x10AD6), (0x10AD8, 0x10ADC), (0x10ADE, 0x10AE0),
        (0x10AEB, 0x10AEE), (0x10B80, 0x10B80), (0x10B82, 0x10B82), (0x10B86, 0x10B88),
        (0x10B8A, 0x10B8B), (0x10B8D, 0x10B8D), (0x10B90, 0x10B90), (0x10BAD, 0x10BAE),
        (0x10D01, 0x10D21), (0x10D23, 0x10D23), (0x10EC3, 0x10EC4), (0x10EC6, 0x10EC7),
        (0x10F30, 0x10F32), (0x10F34, 0x10F44), (0x10F51, 0x10F53), (0x10F70, 0x10F73),
        (0x10F76, 0x10F81), (0x10FB0, 0x10FB0), (0x10FB2, 0x10FB3), (0x10FB8, 0x10FB8),
        (0x10FBB, 0x10FBC), (0x10FBE, 0x10FBF), (0x10FC1, 0x10FC1), (0x10FC4, 0x10FC4),
        (0x10FCA, 0x10FCA), (0x1E900, 0x1E943),
    ),
    "L": (
        (0xA872, 0xA872), (0x10ACD, 0x10ACD), (0x10AD7, 0x10AD7), (0x10D00, 0x10D00),
        (0x10ED9, 0x10EEE), (0x10FCB, 0x10FCB),
    ),
    "R": (
        (0x0622, 0x0625), (0x0627, 0x0627), (0x0629, 0x0629), (0x062F, 0x0632),
        (0x0648, 0x0648), (0x0671, 0x0673), (0x0675, 0x0677), (0x0688, 0x0699),
        (0x06C0, 0x06C0), (0x06C3, 0x06CB), (0x06CD, 0x06CD), (0x06CF, 0x06CF),
        (0x06D2, 0x06D3), (0x06D5, 0x06D5), (0x06EE, 0x06EF), (0x0710, 0x0710),
        (0x0715, 0x0719), (0x071E, 0x071E), (0x0728, 0x0728), (0x072A, 0x072A),
        (0x072C, 0x072C), (0x072F, 0x072F), (0x074D, 0x074D), (0x0759, 0x075B),
        (0x076B, 0x076C), (0x0771, 0x0771), (0x0773, 0x0774), (0x0778, 0x0779),
        (0x0840, 0x0840), (0x0846, 0x0847), (0x0849, 0x0849), (0x0854, 0x0854),
        (0x0856, 0x0858), (0x0867, 0x0867), (0x0869, 0x086A), (0x0870, 0x0882),
        (0x088E, 0x088E), (0x08AA, 0x08AC), (0x08AE, 0x08AE), (0x08B1, 0x08B2),
        (0x08B9, 0x08B9), (0x10AC5, 0x10AC5), (0x10AC7, 0x10AC7), (0x10AC9, 0x10ACA),
        (0x10ACE, 0x10AD2), (0x10ADD, 0x10ADD), (0x10AE1, 0x10AE1), (0x10AE4, 0x10AE4),
        (0x10AEF, 0x10AEF), (0x10B81, 0x10B81), (0x10B83, 0x10B85), (0x10B89, 0x10B89),
        (0x10B8C, 0x10B8C), (0x10B8E, 0x10B8F), (0x10B91, 0x10B91), (0x10BA9, 0x10BAC),
        (0x10D22, 0x10D22), (0x10EC2, 0x10EC2), (0x10F33, 0x10F33), (0x10F54, 0x10F54),
        (0x10F74, 0x10F75), (0x10FB4, 0x10FB6), (0x10FB9, 0x10FBA), (0x10FBD, 0x10FBD),
        (0x10FC2, 0x10FC3), (0x10FC9, 0x10FC9),
    ),
    "T": (
        (0x070F, 0x070F), (0x1885, 0x1886), (0x1E94B, 0x1E94B),
    ),
    "U": (
        (0x0600, 0x0605), (0x0608, 0x0608), (0x060B, 0x060B), (0x0621, 0x0621),
        (0x0674, 0x0674), (0x06DD, 0x06DD), (0x0861, 0x0861), (0x0866, 0x0866),
        (0x0887, 0x0888), (0x0890, 0x0891), (0x08AD, 0x08AD), (0x08E2, 0x08E2),
        (0x1806, 0x1806), (0x180E, 0x180E), (0x1880, 0x1884), (0x200C, 0x200C),
        (0x202F, 0x202F), (0x2066, 0x2069), (0xA873, 0xA873), (0x10AC6, 0x10AC6),
        (0x10AC8, 0x10AC8), (0x10ACB, 0x10ACC), (0x10AE2, 0x10AE3), (0x10BAF, 0x10BAF),
        (0x10F45, 0x10F45), (0x10FB1, 0x10FB1), (0x10FB7, 0x10FB7), (0x10FC0, 0x10FC0),
        (0x10FC5, 0x10FC8), (0x110BD, 0x110BD), (0x110CD, 0x110CD),
    ),
}
# tables: end
# fmt: on


def ranges(points: list[int]) -> list[tuple[int, int]]:
    """The code points as runs, each its first and last."""
    out: list[tuple[int, int]] = []
    for cp in sorted(points):
        if out and out[-1][1] == cp - 1:
            out[-1] = (out[-1][0], cp)
        else:
            out.append((cp, cp))
    return out


def fields(path: Path, version: str):
    """The fields of each data line of a UCD file, which must name ``version`` on its first line."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or version not in lines[0]:
        raise SystemExit(f"{path}: not of Unicode {version}: {lines[0] if lines else 'empty'}")
    for line in lines:
        data = line.split("#", 1)[0].strip()
        if data:
            yield [f.strip() for f in data.split(";")]


def points(text: str) -> range:
    first, _, last = text.partition("..")
    return range(int(first, 16), int(last or first, 16) + 1)


def read(directory: Path) -> tuple[dict, dict]:
    """The two tables of ``directory``'s files, or an exit naming the file that is absent."""
    for name in ("Scripts.txt", "ArabicShaping.txt"):
        if not (directory / name).is_file():
            raise SystemExit(f"{directory}: no {name}, of Unicode {VERSION}")
    scripts: dict[str, list[int]] = {name: [] for name in FIVE}
    for cps, name in fields(directory / "Scripts.txt", VERSION):
        if name in scripts:
            scripts[name].extend(points(cps))
    joining: dict[str, list[int]] = {kind: [] for kind in KINDS}
    for row in fields(directory / "ArabicShaping.txt", VERSION):
        joining[row[2]].extend(points(row[0]))
    return (
        {name: ranges(cps) for name, cps in scripts.items()},
        {kind: ranges(cps) for kind, cps in joining.items()},
    )


def source(scripts: dict, joining: dict) -> str:
    """The tables as this file holds them, four runs a line."""
    out = []
    for title, table in (("SCRIPTS", scripts), ("JOINING", joining)):
        out.append(f"{title} = {{")
        for key, runs in table.items():
            out.append(f'    "{key}": (')
            for i in range(0, len(runs), 4):
                row = " ".join(f"(0x{a:04X}, 0x{b:04X})," for a, b in runs[i : i + 4])
                out.append(f"        {row}")
            out.append("    ),")
        out.append("}")
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--verify", type=Path, metavar="DIR")
    group.add_argument("--write", type=Path, metavar="DIR")
    args = parser.parse_args()
    scripts, joining = read(args.verify or args.write)
    if args.write:
        here = Path(__file__)
        text = here.read_text(encoding="utf-8")
        tables = source(scripts, joining)
        begin, end = text.index("# tables: begin\n") + 16, text.index("\n# tables: end")
        new = text[:begin] + tables + text[end:]
        here.write_text(new, encoding="utf-8")
        print(f"ucd.py: the tables of Unicode {VERSION} written")
        return
    found = {k: tuple(v) for k, v in scripts.items()}, {k: tuple(v) for k, v in joining.items()}
    if found != (SCRIPTS, JOINING):
        pairs = (("Script", SCRIPTS, found[0]), ("Joining_Type", JOINING, found[1]))
        for title, ours, theirs in pairs:
            for key in sorted(set(ours) | set(theirs)):
                if ours.get(key) != theirs.get(key):
                    print(f"ucd.py: {title} {key} differs from {args.verify}")
        sys.exit(1)
    count = sum(b - a + 1 for runs in SCRIPTS.values() for a, b in runs)
    print(f"ucd.py: the tables are Unicode {VERSION}'s: {count:,} code points of the five scripts")


if __name__ == "__main__":
    main()
