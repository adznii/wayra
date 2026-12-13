import json, struct
import pefile
from capstone import *

EXE = 'wayra_build.exe'
d = open(EXE, 'rb').read()
pe = pefile.PE(EXE, fast_load=True)
recs = json.load(open('_recs.json'))
md = Cs(CS_ARCH_X86, CS_MODE_64)


def va2f(va):
    rva = va - 0x140000000
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + s.SizeOfRawData:
            return rva - s.VirtualAddress + s.PointerToRawData
    return None


def f2va(off):
    for s in pe.sections:
        if s.PointerToRawData <= off < s.PointerToRawData + s.SizeOfRawData:
            return 0x140000000 + s.VirtualAddress + (off - s.PointerToRawData)
    return None


def dis(va, before=24, size=112):
    f = va2f(va - before)
    if f is None:
        return '  <bad va %#x>' % va
    code = d[f:f + size]
    lines = []
    for ins in md.disasm(code, va - before):
        mark = '>>' if ins.address == va else '  '
        lines.append('%s %#x: %-8s %s' % (mark, ins.address, ins.mnemonic, ins.op_str))
    return '\n'.join(lines)


targets = [
    0xd4d50d, 0xd4d52d, 0xd4d566, 0xd4d567, 0xd4d592, 0xd4d5b3, 0xd4d5b4, 0xd4d5dc,
    0xd4d9b3, 0xd4db31, 0xd4db4d, 0xd4dc36, 0xd4dc77, 0xd4dd3a, 0xd4dd99, 0xd4de9e,
    0xdaf00b, 0xdaf0d0,
    0xdb48d0, 0xdb4ae8, 0xdb5010, 0xdb507c, 0xdb5223, 0xdb55ab, 0xdb5663,
    0xdbf9f8, 0xdbfdf0, 0xdbfe48, 0xdbff77, 0xdc004e, 0xdc0193,
    0xdc03c0, 0xdc0498, 0xdc090b, 0xdc0996, 0xdc0a0e, 0xdc0a20, 0xdc0b13,
    0xdc1298, 0xdc130c,
    0xdf25dc, 0xdf261f, 0xdf2698, 0xdfe441, 0xdfe5f0,
    0xe04550, 0xe046f9, 0xe049fb, 0xe04afe, 0xe04a86, 0xe04b10, 0xe04c68,
    0xe04da8, 0xe05200, 0xe05c71,
    0x5c2362, 0x5c2f62,
]

out = []
for t in targets:
    tva = f2va(t)
    ents = [r for r in recs if abs(r['file'] - t) <= 8]
    out.append('')
    out.append('#### file %#x va %#x' % (t, tva if tva else 0))
    out.append('raw: ' + repr(d[t - 16:t + 150]))
    if tva:
        pat = struct.pack('<Q', tva)
        start = 0
        n = 0
        while n < 8:
            i = d.find(pat, start)
            if i < 0:
                break
            nxt = d[i + 8:i + 16]
            out.append('  pair@file %#x va %#x next8hex=%s u64=%s' % (
                i, f2va(i), nxt.hex(),
                struct.unpack('<Q', nxt)[0] if len(nxt) == 8 else '?'))
            start = i + 1
            n += 1
    if not ents:
        out.append('  NO RECS')
    for r in ents:
        out.append('  entry file %#x va %#x preview %r' % (r['file'], r['va'], r['preview'][:90]))
        for s in r['sites']:
            out.append('  site %#x lens %s' % (s['addr'], s['lens']))
            out.append(dis(s['addr']))

open('_brand_dump.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('wrote', len(out), 'lines')
