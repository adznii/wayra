import struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_64, CS_OP_MEM
D = open(r"bin\dll\SolaraV3.dll","rb").read()
IB = 0x180000000
TEXT_RAW, TEXT_SIZE = 0x400, 0xff0800
TEXT_VA = IB + 0x1000

TARGETS = {
 0x180ff6fc8:"report_err", 0x180ffb548:"dev", 0x180ffb558:"gg",
 0x180ffb568:"net", 0x180ffb578:"sgg", 0x180ffb5c8:"exec",
 0x180ffb628:"ua", 0x180ffb720:"banner", 0x180ffb770:"fatal",
}
md = Cs(CS_ARCH_X86, CS_MODE_64); md.detail=True; md.skipdata=True
hits = {v:[] for v in TARGETS}
blob = D[TEXT_RAW:TEXT_RAW+TEXT_SIZE]
for ins in md.disasm(blob, TEXT_VA):
    if ins.mnemonic == 'lea' and len(ins.operands)==2:
        op = ins.operands[1]
        if op.type == CS_OP_MEM and op.mem.base == 41:
            tgt = ins.address + ins.size + op.mem.disp
            if tgt in TARGETS:
                hits[tgt].append(ins.address)
for va,lab in TARGETS.items():
    print(f"\n### {lab} va {va:#x} leas={len(hits[va])}")
    for a in hits[va]:
        fo = a - IB - 0x1000 + 0x400
        print(f"  lea @0x{a:x} (file 0x{fo:x})")
        code = D[fo:fo+0x60]
        n=0
        for ins in md.disasm(code, a):
            print(f"    {ins.address:012x}: {ins.mnemonic:8s} {ins.op_str}")
            n+=1
            if n>=8: break
