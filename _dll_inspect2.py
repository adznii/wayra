import struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
D = open(r"bin\dll\SolaraV3.dll","rb").read()
IB = 0x180000000
def tva(fo): return IB+0x1000+(fo-0x400)
def tfo(va): return va-IB-0x1000+0x400

def show(name, off, n):
    print(f"--- {name} @0x{off:x} ---")
    print(repr(D[off:off+n]))
    print()

show("report_err", 0xff5bc0, 0x60)
show("domains", 0xffa130, 0x120)
show("ua_banner_fatal_crash", 0xffa220, 0x1e0)
show("pdb", 0x111e0f0, 0x60)
show("dllname", 0x1165a20, 0x40)
show("rsrc_version", 0x11b5580, 0x1a0)

md = Cs(CS_ARCH_X86, CS_MODE_64); md.detail=True; md.skipdata=True
def dis(name, fo, n=40):
    print(f"### {name} @0x{fo:x} va 0x{tva(fo):x}")
    code=D[fo:fo+0x180]
    c=0
    for ins in md.disasm(code, tva(fo)):
        print(f"  {ins.address:012x}: {ins.mnemonic:8s} {ins.op_str}")
        c+=1
        if c>=n: break
    print()

dis("fatal_site", 0x2bc1c0, 36)
dis("ua_site", 0x2b2b60, 40)
dis("banner_site", 0xb92170, 40)
dis("domain_use", 0x17fe30, 50)
