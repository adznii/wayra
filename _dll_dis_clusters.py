import capstone
D = open(r"bin\dll\SolaraV3.dll", "rb").read()
IB = 0x180000000
delta = 0x1400

def va2off(va):
    rva = va - IB
    return rva - delta

def dis(va_start, n=80):
    off = va2off(va_start)
    code = D[off:off + n * 16]
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    md.detail = True
    print(f"== disasm {va_start:#x} (file {off:#x})")
    count = 0
    for insn in md.disasm(code, va_start):
        print(f"  {insn.address:#x}: {insn.bytes.hex(' '):<24} {insn.mnemonic} {insn.op_str}")
        count += 1
        if count >= n:
            break

dis(0x1801809e0, 70)
dis(0x1800dc90, 40)
dis(0x1801e1f0, 30)
dis(0x1802f2d0, 30)
