import pefile
from capstone import *
from capstone.x86 import *

path = r"SolaraV3.exe"
data = open(path,"rb").read()
pe = pefile.PE(data=data, fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase
text = pe.sections[0]
text_raw = text.PointerToRawData; text_va = text.VirtualAddress; text_size = text.SizeOfRawData

md = Cs(CS_ARCH_X86, CS_MODE_64); md.detail = True
code = bytes(data[text_raw:text_raw+text_size])
insns = list(md.disasm(code, base + text_va))
addr2idx = {insn.address: i for i, insn in enumerate(insns)}

def show(target, before=8, after=14):
    i = addr2idx.get(target)
    if i is None: 
        print("not found", hex(target)); return
    print("="*100)
    for j in range(max(0,i-before), min(len(insns), i+after)):
        insn = insns[j]
        mark = " >>>" if insn.address == target else "    "
        print(f"{mark} {insn.address:#x}: {insn.mnemonic} {insn.op_str}")

for t in [0x140035ce4, 0x140035d0f, 0x140035e52, 0x140036644, 0x140036685, 0x140036739, 0x140036740, 0x14002c13c, 0x1400360c7, 0x140035e27]:
    show(t)
