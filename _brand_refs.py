import pefile, struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone.x86 import X86_OP_MEM, X86_OP_IMM, X86_REG_RIP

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

text = next(s for s in pe.sections if s.Name.startswith(b'.text'))
code = data[text.PointerToRawData:text.PointerToRawData + text.SizeOfRawData]
code_va = IB + text.VirtualAddress

md = Cs(CS_ARCH_X86, CS_MODE_64)
md.detail = True

insns = list(md.disasm(code, code_va))

# index instructions by address
by_addr = {i.address: n for n, i in enumerate(insns)}

# collect all lea rip targets
leas = []  # (insn_index, target_va)
for n, ins in enumerate(insns):
    if ins.mnemonic != 'lea':
        continue
    for op in ins.operands:
        if op.type == X86_OP_MEM and op.mem.base == X86_REG_RIP:
            tgt = ins.address + ins.size + op.mem.disp
            leas.append((n, tgt))
            break

print('lea rip refs:', len(leas))

# targets of interest: any target whose 320-byte window contains a brand token
TOK = (b'Solara', b'solara', b'SOLARA')
interest = set()
for n, tgt in leas:
    o = va2off(tgt)
    if o is None:
        continue
    w = data[o:o + 320]
    if any(t in w for t in TOK):
        interest.add(tgt)
print('interesting lea targets:', len(interest))

# all lea targets set for boundary hint
all_targets = set(t for _, t in leas)

def brand_windows(tgt):
    o = va2off(tgt)
    if o is None:
        return []
    out = []
    i = o
    end = min(len(data), o + 800)
    while i < end:
        if data[i] in TOK[0][:0] or True:
            pass
        i += 1
    return out

# for each interesting target, gather immediate candidates from nearby instructions
for tgt in sorted(interest):
    o = va2off(tgt)
    run_text = data[o:o + 200]
    # printable preview
    k = 0
    while k < len(run_text) and 32 <= run_text[k] < 127:
        k += 1
    preview = run_text[:k].decode('utf-8', 'replace')
    # find the first brand token offset in this run
    toff = min([run_text.find(t) for t in TOK if run_text.find(t) >= 0], default=-1)
    print()
    print('=' * 30)
    print(f'target va 0x{tgt:x} file 0x{o:x} preview={preview[:120]!r} brand@{toff}')

    # sites
    sites = [(n, t) for n, t in leas if t == tgt]
    print(f'  lea sites: {len(sites)}')
    cands = {}
    for n, _ in sites:
        lo = max(0, n - 6)
        hi = min(len(insns), n + 14)
        site = insns[n]
        print(f'  site 0x{site.address:x}: {site.mnemonic} {site.op_str}')
        for m in range(lo, hi):
            ins = insns[m]
            for op in ins.operands:
                if op.type == X86_OP_IMM:
                    v = op.imm
                    if 4 <= v <= 4096:
                        cands.setdefault(v, []).append((ins.address, ins.mnemonic, ins.op_str))
    for v in sorted(cands):
        s = data[o:o + v]
        try:
            emb = s.decode('utf-8')
            good = True
        except Exception:
            emb = s.decode('utf-8', 'replace')
            good = False
        after = data[o + v:o + v + 1]
        print(f'    cand len={v} utf8={good} after={after!r} slice={emb[:160]!r} sites={len(cands[v])}')
