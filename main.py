# No Regex, No Loop: Two Translates and a C-Level Multiply
#
# Fastest run-length decoder by refusing to parse in Python at all. The
# input line is split into its two planes by bytes.translate, which runs
# in C: deleting the digits leaves the letters in order, and turning the
# letters into commas leaves the counts ready for bytes.split. A lookup
# table turns each letter byte into a one-byte bytes object and each
# common count into an int, so the expansion itself is one map() of
# bytes.__mul__ over the pairs, joined once. No re import (loading it
# costs more CPU than decoding most tests), no per-character loop.
#
# Reads the single /input/<id>.in file, writes /output/<id>.out with the
# decoded string and one trailing LF. MAKEFUN_INPUT_DIR /
# MAKEFUN_OUTPUT_DIR override the directories for local testing.

from operator import mul
from os import environ, listdir, makedirs

# Letter byte -> one-byte bytes, so bytes multiplication can repeat it.
_LETTER = [bytes([i]) for i in range(256)]
# Count text -> int for every count under 1000; larger counts fall back
# to int() for the whole line (they are rare by the brief's own bounds).
_COUNT_LIMIT = 1000  # counts >= this take the int() fallback path in main()
_COUNT = {str(i).encode(): i for i in range(1, _COUNT_LIMIT)}
# Translate table: every lowercase letter becomes a comma, digits stay.
_LETTER_TO_COMMA = bytes(44 if 97 <= i <= 122 else i for i in range(256))


def main():
    input_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(input_dir)[0]
    with open(input_dir + "/" + name, "rb") as f:
        data = f.read().strip()

    letters = data.translate(None, b"0123456789")
    counts = data.translate(_LETTER_TO_COMMA).split(b",")[1:]
    try:
        decoded = b"".join(
            map(mul, map(_LETTER.__getitem__, letters), map(_COUNT.__getitem__, counts))
        )
    except KeyError:
        decoded = b"".join(
            map(mul, map(_LETTER.__getitem__, letters), map(int, counts))
        )

    stem = name[:-3] if name.endswith(".in") else name
    try:
        out = open(output_dir + "/" + stem + ".out", "wb")
    except FileNotFoundError:
        makedirs(output_dir, exist_ok=True)
        out = open(output_dir + "/" + stem + ".out", "wb")
    with out:
        out.write(decoded + b"\n")


if __name__ == "__main__":
    main()
