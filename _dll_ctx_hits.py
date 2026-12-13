import capstone, pefile
D = open(r"bin\dll\SolaraV3.dll", "rb").read()
pe = pefile.PE(data=D, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase

def off2va(off):
    for s in pe.sections:
        if s.PointerToRawData <= off < s.PointerToRawData + s.SizeOfRawData:
            return IB + s.VirtualAddress + (off - s.PointerToRawData)
    return None

def va2off(va):
    rva = va - IB
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + s.SizeOfRawData:
            return s.PointerToRawData + (rva - s.VirtualAddress)
    return None

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = True

def ctx(va, back=80, fwd=120):
    off = va2off(va)
    if off is None:
        print("no map", hex(va)); return
    start = max(0, off - back)
    code = D[start:off + fwd]
    base = off2va(start)
    print(f"== ctx around {va:#x} (file {off:#x}) ==")
    for insn in md.disasm(code, base):
        mark = "  <<<" if insn.address <= va < insn.address + insn.size else ""
        if 0 <= insn.address - va <= fwd or va - (insn.address + insn.size) <= back:
            print(f"  {insn.address:#x}: {insn.bytes.hex(' '):<28} {insn.mnemonic} {insn.op_str}{mark}")

ctx(0x180177e7a)
ctx(0x180180a6d)
ctx(0x1801819cf)
ctx(0x180182a59)
ctx(0x180183b22)
