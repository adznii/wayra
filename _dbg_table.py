import struct
import pefile

for name in ("wayra_native.exe", "wayra_build.exe"):
    d = open(name, "rb").read()
    pe = pefile.PE(data=d, fast_load=True)
    IB = pe.OPTIONAL_HEADER.ImageBase

    def r2f(rva):
        for s in pe.sections:
            if s.VirtualAddress <= rva < s.VirtualAddress + max(s.Misc_VirtualSize, s.SizeOfRawData):
                return s.PointerToRawData + (rva - s.VirtualAddress)
        return None

    T = 0xdaebb8
    print(name)
    for i in (11, 12):
        o = T + 32 * i
        kp, kl, dp, dl = struct.unpack_from("<QQQQ", d, o)
        ko, do = r2f(kp - IB), r2f(dp - IB)
        print(f"  entry {i}: klen {kl} dlen {dl} ko 0x{ko:x} do 0x{do:x}")
    print()
