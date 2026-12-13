import struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
D = open(r"bin\dll\SolaraV3.dll","rb").read()
IB = 0x180000000
def tva(fo): return IB+0x1000+(fo-0x400)
def tfo(va): return va-IB-0x1000+0x400
md = Cs(CS_ARCH_X86, CS_MODE_64); md.detail=True; md.skipdata=True

def dis_range(name, fo, n):
    print(f"### {name} @0x{fo:x} va 0x{tva(fo):x}")
    code=D[fo:fo+n]
    c=0
    for ins in md.disasm(code, tva(fo)):
        print(f"  {ins.address:012x}: {ins.mnemonic:8s} {ins.op_str}")
        c+=1
    print()

dis_range("fun_cont", 0x180a30-0xfffa60 if False else 0x17fe30+0x300, 0) if False else None
dis_range("blob_1840", 0x180b40, 0x180)
dis_range("solara_gg_blob", 0x182e80, 0xc0)

# xrefs: find call targets landing in [0x18017f000,0x180182000]
lo, hi = 0x18017f000, 0x180183000
print("== call xrefs into decoder blob region ==")
blob = D[0x400:0x400+0xff0800]
for ins in md.disasm(blob, IB+0x1000):
    if ins.mnemonic=="call" and ins.operands and ins.operands[0].type==2:  # imm
        t=ins.operands[0].imm
        if lo<=t<hi:
            print(f"  call@{ins.address:x} -> {t:x}")
