import pefile, json, sys
from capstone import *
from capstone.x86 import *

data = open("SolaraV3.exe", "rb").read()
pe = pefile.PE(data=data, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase
text = next(s for s in pe.sections if s.Name.startswith(b".text"))
tb = data[text.PointerToRawData:text.PointerToRawData + text.SizeOfRawData]
tva = IB + text.VirtualAddress
md = Cs(CS_ARCH_X86, CS_MODE_64); md.detail = True

views = json.load(open("_views.json", encoding="utf-8"))
by_target = {v["target_rva"]: v for v in views}

# pick sites that actually matter: branding literal starts
wanted = [0x2db3, 0x292d, 0x28de, 0x2b3c, 0x2af0]
# also find titles like "Solara" literals: search report for 'Solara V3' etc.
for v in views:
    s = v["raw"]
    if "SolaraV3.dll" in s or "Solara V3" in s or "solara-mcp" in s or "getsolara" in s:
        wanted.append(v["target_rva"])
    if len(wanted) > 24:
        break

# map wanted -> one site addr
addrs = []
for t in wanted:
    v = by_target.get(t)
    if not v:
        continue
    for s in v["sites"]:
        addrs.append((t, int(s["addr"], 16)))

addrs.sort(key=lambda x: x[1])
seen = set()
lines = []
for t, a in addrs:
    if t in seen or t is None:
        continue
    seen.add(t)
    off = a - tva
    start = max(0, off - 24)
    lines.append(f"########## TA {t:#x}  site {a:#x}")
    for i in md.disasm(tb[start:off + 90], tva + start):
        mark = ">>" if i.address == a else "  "
        lines.append(f"{mark} {i.address:#x} {i.mnemonic:<8} {i.op_str}")
    lines.append("")

open("_ctx.txt", "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))
