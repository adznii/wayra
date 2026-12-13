import struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

path = r"bin\dll\SolaraV3.dll"
data = open(path,'rb').read()
IB = 0x180000000

def dis_at_va(va, n=40, before=0):
    fo = va - IB  # .text: file = va - IB (since va 0x1000 -> file 0x400? no!)
    # text mapping: va = IB + 0x1000 + (file - 0x400). So file = va - IB - 0x1000 + 0x400 = va - IB - 0xc00
    fo = va - IB - 0xc00
    blob = data[fo-before:fo+0x200]
    md = Cs(CS_ARCH_X86, CS_MODE_64); md.detail=True
    print(f"--- disasm around VA {hex(va)} (file {hex(fo)}) ---")
    for ins in md.disasm(blob, va-before):
        print(f"{ins.address:016x}: {ins.mnemonic} {ins.op_str}   ; {ins.bytes.hex()}")
        if ins.address > va + 0xa0: break

dis_at_va(0x1802b37bd, before=0x30)
dis_at_va(0x1802bce1a, before=0x60)
dis_at_va(0x18028deae, before=0x20)

# raw hexdump helper (file offsets)
def hx(fo, n=0x80):
    b = data[fo:fo+n]
    print(f"--- hex file {hex(fo)} ---")
    for i in range(0,len(b),16):
        chunk=b[i:i+16]
        print(f"{fo+i:08x}: {chunk.hex(' ')}  {''.join(chr(c) if 32<=c<127 else '.' for c in chunk)}")

hx(0x182ef0, 0x140)
hx(0x1881c0, 0x1d0)
hx(0x11659e0, 0x60)
hx(0x29bac0, 0x80)
hx(0xbdc2f0, 0x60)
