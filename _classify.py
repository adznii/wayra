import pefile, struct, re, io, sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

PATH = 'wayra_build.exe'
data = open(PATH, 'rb').read()
pe = pefile.PE(PATH, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase
secs = []
for s in pe.sections:
    secs.append(dict(name=s.Name.rstrip(b'\x00').decode(errors='replace'),
                     va=IB + s.VirtualAddress, rva=s.VirtualAddress,
                     raw=s.PointerToRawData, rawsz=s.SizeOfRawData,
                     vsz=max(s.Misc_VirtualSize, s.SizeOfRawData)))

def va2off(va):
    for s in secs:
        if s['va'] <= va < s['va'] + s['vsz']:
            return s['raw'] + (va - s['va'])
    return None

def off2va(off):
    for s in secs:
        if s['raw'] <= off < s['raw'] + s['rawsz']:
            return s['va'] + (off - s['raw'])
    return None

md = Cs(CS_ARCH_X86, CS_MODE_64)
md.detail = True

text = next(s for s in secs if s['name'] == '.text')
code = data[text['raw']:text['raw'] + text['rawsz']]
base = text['va']

# all rip-relative memory refs (lea, mov, cmp, etc.)
refs = {}
for ins in md.disasm(code, base):
    for op in ins.operands:
        if op.type == 3 and op.mem.base == 41:
            tgt = ins.address + ins.size + op.mem.disp
            refs.setdefault(tgt, []).append(ins.address)

# fat pairs: qword ptr == va, next qword == len, anywhere outside .text
fat = {}
for va, sites in refs.items():
    pass  # placeholder

def find_fat(va, n):
    out = []
    needle = struct.pack('<Q', va) + struct.pack('<Q', n)
    start = 0
    while True:
        i = data.find(needle, start)
        if i < 0:
            break
        out.append(i)
        start = i + 1
    return out

def parse_runs(path):
    runs = []
    for line in open(path, encoding='utf-8'):
        m = re.match(r"\s*(0x[0-9a-f]+) len=(\d+) b'(.*)'\s*$", line)
        if m:
            runs.append((int(m.group(1), 16), int(m.group(2))))
    return runs

def imm_before(off_va, site_va):
    # disassemble window before site
    lo = max(base, site_va - 0x50)
    o = va2off(lo)
    if o is None:
        return []
    out = []
    for ins in md.disasm(data[o:o + (site_va - lo)], lo):
        if ins.mnemonic.startswith('mov') and len(ins.operands) == 2 and ins.operands[1].type == 2:
            v = ins.operands[1].imm
            if 0 < v < 0x2000:
                out.append((ins.address, v))
    return out

def after_site(site_va, n=8):
    o = va2off(site_va)
    out = []
    for i, ins in enumerate(md.disasm(data[o:o + 0x60], site_va)):
        out.append((ins.address, ins.mnemonic, ins.op_str))
        if i >= n:
            break
    return out

runs = parse_runs('_scan2_utf8.txt')
targets = [int(x, 0) for x in sys.argv[1:]] if len(sys.argv) > 1 else [r[0] for r in runs]

with open('_classify_out.txt', 'w', encoding='utf-8') as f:
    def wrt(*a):
        print(*a, file=f)

    for off, n in runs:
        if off not in targets:
            continue
        va = off2va(off)
        s = data[off:off + n]
        txt = s.decode('utf-8', errors='replace')
        wrt('=' * 70)
        wrt('FILE %#x LEN %d TEXT %r' % (off, n, txt))
        # length byte before?
        if off > 0:
            wrt('  prev byte %#x = %#x (%d)  next byte %#x = %#x' % (
                off - 1, data[off - 1], data[off - 1], off + n, data[off + n]))
        # rip refs within +-4
        hits = []
        for delta in range(-4, 5):
            t = va + delta
            for site in refs.get(t, []):
                hits.append((delta, t, site))
        if not hits:
            wrt('  REFS: none (rip-mem)')
        for delta, t, site in sorted(hits):
            wrt('  REF delta=%d target=%#x file=%#x site=%#x imms_before=%s' % (
                delta, t, va2off(t), site, imm_before(va, site)))
            for a, mn, ops in after_site(site, 6):
                wrt('      %#x: %-6s %s' % (a, mn, ops))
        # fat pairs
        fp = find_fat(va, n)
        if off > 0:
            fp += [x for x in find_fat(off2va(off - 1), n) if x not in fp]
        if fp:
            wrt('  FAT PAIRS: %s' % [hex(x) for x in fp])
        # .text immediate occurrences: exact bytes within .text
        locs = []
        start = 0
        while True:
            i = code.find(s, start)
            if i < 0:
                break
            locs.append(text['raw'] + i)
            start = i + 1
        if locs:
            wrt('  TEXT-EMBED: %s' % [hex(x) for x in locs])
print('done')
