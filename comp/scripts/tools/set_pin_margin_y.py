# Set the pin designator vertical margin (the Y of 'Margin (X/Y)' in Altium's pin properties) to 0 in a closed SchLib.
# The API only exposes the X margin; Y is stored in the PinVerticalMarginData stream, one zlib record per pin.
# Same-size patch: the text '=393701' becomes '=000000', the recompressed blob is padded to the old length.
import struct
import sys
import re
import zlib

import olefile

NEW = "000000"


def patch_blob(blob):
    text = zlib.decompress(blob).decode("utf-16le")
    if "PINDESIGNATORVERTICALMARGIN=" not in text:
        return blob, False
    head, val = text.split("PINDESIGNATORVERTICALMARGIN=")
    cur = val.rstrip("\0")
    new = (NEW + "0" * len(cur))[: len(cur)] if len(cur) != len(NEW) else NEW
    if cur == new:
        return blob, False
    out = (head + "PINDESIGNATORVERTICALMARGIN=" + new + val[len(cur):]).encode("utf-16le")
    for level in (9, 6, 1, 0):
        for mem in range(9, 0, -1):
            c = zlib.compressobj(level, zlib.DEFLATED, 15, mem)
            z = c.compress(out) + c.flush()
            if len(z) <= len(blob):
                return z + b"\0" * (len(blob) - len(z)), True
    raise SystemExit("cannot fit the patched blob")


def main(path):
    ole = olefile.OleFileIO(path, write_mode=True)
    changed = 0
    for entry in ole.listdir():
        if entry[-1] != "PinVerticalMarginData":
            continue
        d = bytearray(ole.openstream(entry).read())
        n = struct.unpack("<I", d[:4])[0]
        i = 4 + n
        while i < len(d):
            ln = struct.unpack("<I", d[i:i + 4])[0] & 0xFFFFFF
            rec = bytes(d[i + 4:i + 4 + ln])
            m = re.search(b"\x78[\x9c\xda]", rec)  # Altium writes 78 9c or 78 da
            j = m.start()
            blob = rec[j:]
            new, did = patch_blob(blob)
            if did:
                d[i + 4 + j:i + 4 + ln] = new
                changed += 1
            i += 4 + ln
        ole.write_stream(entry, bytes(d))
    ole.close()
    print(path, "patched pins:", changed)


if __name__ == "__main__":
    main(sys.argv[1])
