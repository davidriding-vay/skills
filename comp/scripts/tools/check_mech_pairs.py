#!/usr/bin/env python3
"""Check the house mechanical layer pairs of a CLOSED .PcbLib before publishing.

Usage: python3 check_mech_pairs.py <file.PcbLib> [...]

Reads the Library/Data stream (olefile) and checks that every house pair is a
component layer pair: M5/M6 (Dimensions Top/Bottom), M13/M14, M19/M20,
M27/M28, M33/M34, M35/M36, M37/M38. Exit code 1 if any pair is missing.
Fix with lib_set_mech_layers (kind "<Kind> Top" and "<Kind> Bottom" in ONE
call), save, close and run this again.
"""
import re
import sys

import olefile

REQUIRED = [(5, 6), (13, 14), (19, 20), (27, 28), (33, 34), (35, 36), (37, 38)]


def pairs(path):
    ole = olefile.OleFileIO(path)
    data = ole.openstream("Library/Data").read().decode("latin1", "replace")
    found = {}
    for m in re.finditer(r"\|MECHPAIR(\d+)L([12])=MECHANICAL(\d+)", data):
        found.setdefault(m.group(1), {})[m.group(2)] = int(m.group(3))
    return {tuple(sorted((p.get("1"), p.get("2")))) for p in found.values()
            if p.get("1") and p.get("2")}


def main(paths):
    bad = 0
    for path in paths:
        have = pairs(path)
        missing = [p for p in REQUIRED if p not in have]
        if missing:
            bad = 1
            print(f"FAIL {path}: missing pairs " + ", ".join(f"M{a}/M{b}" for a, b in missing))
        else:
            print(f"ok   {path}: all house pairs present (M5/M6 included)")
    return bad


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
