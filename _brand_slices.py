import pefile, struct

data = open('wayra_build.exe', 'rb').read()
pe = pefile.PE(data=data, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase
sections = []
for s in pe.sections:
    sections.append((s.Name.rstrip(b'\x00').decode(errors='replace'),
                     s.VirtualAddress, max(s.Misc_VirtualSize, s.SizeOfRawData),
                     s.PointerToRawData, s.SizeOfRawData))

def va2off(va):
    rva = va - IB
    for name, sva, vs, raw, rs in sections:
        if sva <= rva < sva + vs:
            return raw + (rva - sva)
    return None

def off2va(off):
    for name, sva, vs, raw, rs in sections:
        if raw <= off < raw + rs:
            return IB + sva + (off - raw)
    return None

TOK = (b'Solara', b'solara', b'SOLARA')

entries = []
for name, sva, vs, raw, rs in sections:
    if name not in ('.rdata', '.data'):
        continue
    for off in range(raw, raw + rs - 16, 8):
        v = struct.unpack_from('<Q', data, off)[0]
        ln = struct.unpack_from('<Q', data, off + 8)[0]
        if not (1 <= ln <= 8192):
            continue
        vo = va2off(v)
        if vo is None:
            continue
        sl = data[vo:vo + ln]
        if not any(t in sl for t in TOK):
            continue
        try:
            txt = sl.decode('utf-8')
            ok = True
        except Exception:
            txt = sl.decode('utf-8', 'replace')
            ok = False
        entries.append((vo, ln, off, name, ok, txt))

# dedupe by (vo,ln)
uniq = {}
for vo, ln, off, sec, ok, txt in entries:
    uniq.setdefault((vo, ln), []).append((off, sec))

print('unique brand slices:', len(uniq))
for (vo, ln), refs in sorted(uniq.items()):
    txt = data[vo:vo + ln].decode('utf-8', 'replace')
    print(f'0x{vo:08x} len={ln:5d} refs={len(refs):2d} va=0x{off2va(vo):x}')
    print('    ' + repr(txt[:400]))

# overlap analysis
spans = sorted(uniq.keys())
print()
print('=' * 20, 'overlaps')
for i, (a, al) in enumerate(spans):
    for b, bl in spans[i + 1:]:
        if b >= a + al:
            break
        if b < a + al:
            print(f'OVERLAP 0x{a:x}+{al} vs 0x{b:x}+{bl} (delta {b - a})')
