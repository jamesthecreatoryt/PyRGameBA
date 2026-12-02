#!/usr/bin/env python3
"""Rewrite PyRGameBA RGBA literals into ordinary packed integers.

Usage:
    python convert_rgba_literals.py game.py
    python convert_rgba_literals.py game.py -o game_311.py

The source file is never overwritten unless it is explicitly selected as the
output path. Strings and comments are left untouched.
"""

from __future__ import annotations

import argparse
import io
import re
import tokenize
from pathlib import Path


_RGB = re.compile(r"r([01]{3})g([01]{3})b([01]{3})\Z")
_ALPHA = re.compile(r"a([01]{3})\Z")


def convert(source: str) -> tuple[str, int]:
    """Convert adjacent ``rXXXgXXXbXXX-aXXX`` literals in Python source."""
    lines = source.splitlines(keepends=True)
    line_offsets = [0]
    for line in lines:
        line_offsets.append(line_offsets[-1] + len(line))

    tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    replacements: list[tuple[int, int, str]] = []

    for index in range(len(tokens) - 2):
        color, dash, alpha = tokens[index:index + 3]
        rgb_match = _RGB.fullmatch(color.string) if color.type == tokenize.NAME else None
        alpha_match = _ALPHA.fullmatch(alpha.string) if alpha.type == tokenize.NAME else None
        if not rgb_match or not alpha_match or dash.string != "-" or dash.type != tokenize.OP:
            continue

        # Require the three pieces to be touching, so ordinary expressions like
        # ``r000g000b001 - a111`` are not mistaken for the custom literal.
        if not (
            color.end == dash.start
            and dash.end == alpha.start
            and color.start[0] == dash.start[0] == alpha.start[0]
        ):
            continue

        r, g, b = (int(bits, 2) for bits in rgb_match.groups())
        a = int(alpha_match.group(1), 2)
        packed = (r << 9) | (g << 6) | (b << 3) | a
        start = line_offsets[color.start[0] - 1] + color.start[1]
        end = line_offsets[alpha.end[0] - 1] + alpha.end[1]
        replacements.append((start, end, str(packed)))

    for start, end, replacement in reversed(replacements):
        source = source[:start] + replacement + source[end:]
    return source, len(replacements)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Python file containing RGBA literals")
    parser.add_argument("-o", "--output", type=Path, help="output path (default: <name>_311.py)")
    args = parser.parse_args()

    with tokenize.open(args.source) as file:
        original = file.read()
        encoding = file.encoding

    converted, count = convert(original)
    output = args.output or args.source.with_name(f"{args.source.stem}_311{args.source.suffix}")
    output.write_text(converted, encoding=encoding, newline="")
    print(f"Converted {count} RGBA literal(s): {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
