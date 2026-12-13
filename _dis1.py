import sys
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

pe = pefile.PE("SolaraV3.exe", fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase
sections = [(s.VirtualAddress, s.PointerToRawData, s.SizeOfRawData, s.Misc_VirtualSize) for s in pe.sections]

def va2off(va):
    rva = va - IB
    for sva, praw, sraw, vsize in sections:
        if sva <= rva < sva + max(sraw, vsize):
            return praw + (rva - sva)
    return None

data = open("SolaraV3.exe", "rb").read()
md = Cs(CS_ARCH_X86, CS_MODE_64)
for arg in sys.argv[1:]:
    va = int(arg, 0)
    off = va2off(va)
    print(f"===== {arg} file 0x{off:x} =====")
    code = data[off:off + 96]
    for ins in md.disasm(code, va):
        b = data[va2off(ins.address):va2off(ins.address) + ins.size] if va2off(ins.address) is not None else b""
        print(f"{ins.address:x} {b.hex():<20} {ins.mnemonic} {ins.op_str}")
