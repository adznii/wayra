import pefile
from capstone import *
data = open("SolaraV3.exe", "rb").read()
pe = pefile.PE(data=data, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase
text = next(s for s in pe.sections if s.Name.startswith(b".text"))
tb = data[text.PointerToRawData:text.PointerToRawData+text.SizeOfRawData]
tva = IB + text.VirtualAddress
md = Cs(CS_ARCH_X86, CS_MODE_64)
def show(lo, hi):
    for i in md.disasm(tb[lo-tva:hi-tva], lo):
        print(f"{i.address:#x}: {i.mnemonic:<8} {i.op_str}")
    print('---')
for lo, hi in [
    (0x1400365f0, 0x1400367d0),   # 12329 / 11992 cluster
    (0x140036700, 0x1400367b0),
    (0x140036710, 0x140036790),   # 12081/12109
    (0x140021d080, 0x140021d130), # 482777/482816
    (0x140237360, 0x1402373d0),   # SOLARA_BOOTSTRAPPER
    (0x140237500, 0x140237540),   # migration removed
    (0x140237c00, 0x140237cc0),
    (0x14011b240, 0x14011b280),   # solara len6
    (0x14011c5b0, 0x14011c5e0),
    (0x14011c930, 0x14011c960),
    (0x14055ffe0, 0x140560030),
    (0x140560010, 0x140560070),
    (0x140523b10, 0x140523b40),
    (0x140449770, 0x1404497a0),
    (0x140447ea0, 0x140447ed5),
    (0x140209520, 0x140209560),
]:
    show(lo, hi)
