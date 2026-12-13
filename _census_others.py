"""Census of remaining 'solara' hits across the payload binaries.

Maps every UTF-8 and UTF-16LE occurrence to its section/VA, prints the
enclosing string so each hit can be classified keep-vs-patch.
"""
import re
import struct
import sys
import hashlib


def parse_secs(d):
    if d[:2] != b'MZ':
        return None, []
    e = struct.unpack_from('<I', d, 0x3c)[0]
    if d[e:e + 4] != b'PE\0\0':
        return None, []
    nsec = struct.unpack_from('<H', d, e + 6)[0]
    optsz = struct.unpack_from('<H', d, e + 20)[0]
    opt = e + 24
    magic = struct.unpack_from('<H', d, opt)[0]
    if magic == 0x20b:
        ib = struct.unpack_from('<Q', d, opt + 24)[0]
    else:
        ib = struct.unpack_from('<I', d, opt + 28)[0]
    sec = opt + optsz
    out = []
    for i in range(nsec):
        o = sec + i * 40
        name = d[o:o + 8].rstrip(b'\0').decode('latin1')
        vsize, vaddr, rawsize, rawptr = struct.unpack_from('<IIII', d, o + 8)
        out.append((name, vaddr, vsize, rawptr, rawsize))
    return ib, out


def va_of(ib, secs, foff):
    for name, vaddr, vsize, rawptr, rawsize in secs:
        if rawptr <= foff < rawptr + rawsize:
            return ib + vaddr + (foff - rawptr), name
    return None, None


def ascii_context(d, off):
    s = off
    while s > 0 and 0x20 <= d[s - 1] <= 0x7e:
        s -= 1
    e = off
    n = len(d)
    while e < n and 0x20 <= d[e] <= 0x7e:
        e += 1
    return d[s:e]


def utf16_context(d, off):
    s = off
    while s >= 2 and (d[s - 2] | d[s - 1]) and 0x20 <= d[s - 2] <= 0x7e and d[s - 1] == 0:
        s -= 2
    e = off
    n = len(d)
    while e + 1 < n and (d[e] | d[e + 1]) and 0x20 <= d[e] <= 0x7e and d[e + 1] == 0:
        e += 2
    return d[s:e]


def census(path, fh):
    d = open(path, 'rb').read()
    ib, secs = parse_secs(d)
    fh.write('== %s  size %d  imagebase %s  md5 %s\n'
             % (path, len(d), hex(ib) if ib else 'n/a', hashlib.md5(d).hexdigest()))
    fh.write('sections: ' + ', '.join(
        '%s va=%#x vs=%#x raw=%#x+%#x' % (n, v, vs, rp, rs) for n, v, vs, rp, rs in secs) + '\n')
    hits = []
    u16 = re.compile('solara'.encode('utf-16le'), re.I)
    u8 = re.compile(b'solara', re.I)
    covered = set()
    for m in u16.finditer(d):
        hits.append(('u16', m.start()))
        covered.update(range(m.start(), m.end() + 1))
    for m in u8.finditer(d):
        if any(i in covered for i in range(m.start(), m.end())):
            continue
        hits.append(('u8', m.start()))
    hits.sort(key=lambda t: t[1])
    fh.write('hits: %d\n' % len(hits))
    for kind, off in hits:
        va, sec = va_of(ib, secs, off)
        if kind == 'u8':
            ctx = ascii_context(d, off)
            txt = ctx.decode('latin1')
        else:
            ctx = utf16_context(d, off)
            txt = ctx.decode('utf-16le', 'replace')
        fh.write('\n[%s] file=%#x va=%s sec=%s\n  ctx(%d): %r\n'
                 % (kind, off, hex(va) if va is not None else 'None', sec, len(ctx), txt))
        raw = d[max(0, off - 8):off + len(ctx) + 8]
        fh.write('  raw: %s\n' % raw.hex())
    fh.write('\n')


def main():
    out = open('_census_others.txt', 'w', encoding='utf-8')
    for p in sys.argv[1:]:
        census(p, out)
    out.close()
    print('written _census_others.txt')


if __name__ == '__main__':
    main()
