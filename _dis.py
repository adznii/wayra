import capstone, pefile, sys

PATH = 'wayra_build.exe'
data = open(PATH, 'rb').read()
pe = pefile.PE(PATH, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase
secs = []
for s in pe.sections:
    secs.append(dict(name=s.Name.rstrip(b'\x00').decode(errors='replace'),
                     va=IB + s.VirtualAddress, raw=s.PointerToRawData,
                     rawsz=s.SizeOfRawData))

def va_to_off(va):
    for s in secs:
        if s['va'] <= va < s['va'] + s['rawsz']:
            return s['raw'] + (va - s['va'])
    return None

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = False

for arg in sys.argv[1:]:
    va = int(arg, 0)
    off = va_to_off(va)
    print('==== VA %#x file %#x' % (va, off if off is not None else -1))
    if off is None:
        continue
    code = data[off:off + 240]
    for ins in md.disasm(code, va):
        print('  %#x: %-8s %s' % (ins.address, ins.mnemonic, ins.op_str))
        if ins.address - va > 200:
            break
