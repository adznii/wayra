import capstone, pefile
D = open(r"bin\dll\SolaraV3.dll", "rb").read()
pe = pefile.PE(data=D, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase

def va2off(va):
    rva = va - IB
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + s.SizeOfRawData:
            return s.PointerToRawData + (rva - s.VirtualAddress)
    return None

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = True

START = 0x18017f000
END   = 0x180182000
off = va2off(START)
code = D[off:off + (END - START)]
out = []
for insn in md.disasm(code, START):
    out.append(f"{insn.address:012x}: {insn.bytes.hex(' '):<30} {insn.mnemonic} {insn.op_str}")

open("_dll_bigdis.txt", "w", encoding="utf-8").write("\n".join(out))
print(f"insns={len(out)}")

# find interesting lines
lines = out
idx = [i for i, l in enumerate(lines) if "rbp + 0x50" in l or "rbp + 0x51" in l]
print(f"rbp+0x50/51 refs: {len(idx)}")
for i in idx[:40]:
    print(lines[i])
