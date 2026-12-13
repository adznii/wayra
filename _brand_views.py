import pefile, json
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone.x86 import X86_OP_REG, X86_OP_IMM

data = open("SolaraV3.exe", "rb").read()
pe = pefile.PE(data=data, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase
text = next(s for s in pe.sections if s.Name.startswith(b".text"))
rdata = next(s for s in pe.sections if s.Name.startswith(b".rdata"))
tb = data[text.PointerToRawData:text.PointerToRawData + text.SizeOfRawData]
rb = data[rdata.PointerToRawData:rdata.PointerToRawData + rdata.SizeOfRawData]
RD = rdata.PointerToRawData

views = json.load(open("_views.json", encoding="utf-8"))
TOK = [b"Solara", b"SOLARA", b"solara", b"getsolara"]

md = Cs(CS_ARCH_X86, CS_MODE_64); md.detail = True
insns = list(md.disasm(tb, IB + text.VirtualAddress))
by_addr = {i.address: k for k, i in enumerate(insns)}

def mov_imm(i):
    if i.mnemonic != "mov" or len(i.operands) != 2:
        return None
    a, b = i.operands
    if a.type == X86_OP_REG and b.type == X86_OP_IMM and a.size in (4, 8) and 0 < b.imm < 65536:
        return (i.address, a.size, b.imm)
    return None

def cands(site_addr):
    k = by_addr.get(site_addr)
    out = []
    if k is None:
        return out
    for j in range(k + 1, min(k + 4, len(insns))):
        m = mov_imm(insns[j])
        if m:
            out.append(("after", m[2], hex(m[0])))
        if insns[j].mnemonic in ("call", "jmp", "ret"):
            break
    for j in range(max(0, k - 4), k):
        m = mov_imm(insns[j])
        if m:
            out.append(("before", m[2], hex(m[0])))
    return out

print("views", len(views))
rows = []
for v in views:
    t = v["target_rva"]
    win = rb[t:t + 300]
    pos = -1; tok = None
    for x in TOK:
        p = win.find(x)
        if p >= 0 and (pos < 0 or p < pos):
            pos = p; tok = x
    if pos < 0:
        continue
    # find nearest preceding site that defines the slice
    c = []
    for s in v["sites"]:
        a = int(s["addr"], 16)
        if s["insn"].startswith("lea"):
            c.extend(cands(a))
    rows.append((t, pos, tok.decode(), c, v["sites"]))

print("rows with token", len(rows))
with open("_brand_views.txt", "w", encoding="utf-8") as f:
    for t, pos, tok, c, sites in sorted(rows):
        f.write("rdoff=0x%x file=0x%x pos=%d tok=%s cands=%s sites=%s\n" % (
            t, RD + t, pos, tok, c, [(s["insn"], s["addr"]) for s in sites]))
        f.write("    %r\n" % rb[t:t + 160])
print("wrote _brand_views.txt")
