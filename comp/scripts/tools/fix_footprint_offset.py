#!/usr/bin/env python3
"""Detect and repair the -1270 mm origin offset in a single-footprint PcbLib.

Background (2026-12-17): lib_save_footprint_library (and lib_copy_footprint) can write every
primitive of a footprint displaced by -1270 mm (pad pattern centred at (-1270,-1270) mm instead of
(0,0)); a second save adds another -1270. Altium has no tool to move a whole footprint, so the
Footprint/Data stream is patched directly (same-size edit, embedded 3D model untouched).

usage: fix_footprint_offset.py <file.PcbLib> [--check]
  --check   report only (exit 1 when offset), no change
  default   shift every pad, track, arc, fill, text, region vertex and body vertex by +1270 mm
            and reset MODEL.2D.X/Y from -50000mil to 0.0000mil, then re-check.
Run on the CLOSED file. Needs the olefile package. Pad centres are the bounding-box centre of all pads
(a footprint whose pad pattern is deliberately off-centre, e.g. a module, still reads far below 1270 mm).
"""
import struct
import sys

import olefile

U = 393700.7874          # internal units per mm
SH = 500000000           # +1270 mm


def walk(d):
    p = 4 + struct.unpack('<I', d[0:4])[0]
    recs = []
    while p < len(d):
        t = d[p]
        p += 1
        nb = {2: 6, 5: 2}.get(t, 1)
        bl = []
        for _ in range(nb):
            ln = struct.unpack('<I', d[p:p + 4])[0] & 0xffffff
            bl.append((p + 4, ln))
            p += 4 + ln
        recs.append((t, bl))
    assert p == len(d), (p, len(d))
    return recs


def stream_names(f):
    return ['/'.join(e) for e in f.listdir()
            if e[-1] == 'Data' and len(e) == 2 and e[0] not in ('Library', 'FileVersionInfo')]


def pad_centre(d):
    xs, ys = [], []
    for t, bl in walk(d):
        if t == 2:
            s, _ = bl[4]
            xs.append(struct.unpack_from('<i', d, s + 13)[0])
            ys.append(struct.unpack_from('<i', d, s + 17)[0])
    if not xs:
        return None
    return ((max(xs) + min(xs)) / 2 / U, (max(ys) + min(ys)) / 2 / U)


def check(path):
    f = olefile.OleFileIO(path)
    out = {}
    for nm in stream_names(f):
        out[nm] = pad_centre(f.openstream(nm).read())
    f.close()
    return out


def offset(c):
    return c is not None and (abs(c[0]) > 500 or abs(c[1]) > 500)


def fix(path):
    f = olefile.OleFileIO(path, write_mode=True)
    for nm in stream_names(f):
        d = bytearray(f.openstream(nm).read())
        c = pad_centre(bytes(d))
        if not offset(c):
            continue
        for t, bl in walk(bytes(d)):
            s, ln = bl[0]
            if t == 2:
                s, ln = bl[4]
                offs = [13, 17]
            elif t in (4, 6):
                offs = [13, 17, 21, 25]
            elif t in (1, 3, 5):
                offs = [13, 17]
            elif t in (11, 12):
                b = bytes(d[s:s + ln])
                plen = struct.unpack_from('<I', b, 18)[0]
                ps = 22
                params = b[ps:ps + plen]
                if t == 12:
                    np_ = (params.replace(b'MODEL.2D.X=-50000mil', b'MODEL.2D.X=0.0000mil')
                           .replace(b'MODEL.2D.Y=-50000mil', b'MODEL.2D.Y=0.0000mil'))
                    assert len(np_) == len(params)
                    d[s + ps:s + ps + plen] = np_
                q = ps + plen
                n = struct.unpack_from('<I', b, q)[0]
                for i in range(n * 2):
                    o = s + q + 4 + i * 8
                    v = struct.unpack_from('<d', d, o)[0]
                    struct.pack_into('<d', d, o, v + SH)
                continue
            else:
                print('unhandled record type', t)
                continue
            for o in offs:
                v = struct.unpack_from('<i', d, s + o)[0]
                struct.pack_into('<i', d, s + o, v + SH)
        f.write_stream(nm, bytes(d))
    f.close()


if __name__ == '__main__':
    path = sys.argv[1]
    res = check(path)
    bad = {k: v for k, v in res.items() if offset(v)}
    if '--check' in sys.argv:
        print('OFFSET' if bad else 'ok', {k: (round(v[0], 3), round(v[1], 3)) if v else None for k, v in res.items()})
        sys.exit(1 if bad else 0)
    if not bad:
        print('ok, no offset', path)
        sys.exit(0)
    fix(path)
    res = check(path)
    still = {k: v for k, v in res.items() if offset(v)}
    print('FIXED' if not still else 'STILL OFFSET', {k: (round(v[0], 3), round(v[1], 3)) if v else None for k, v in res.items()})
    sys.exit(1 if still else 0)
