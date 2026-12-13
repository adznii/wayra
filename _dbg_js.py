import struct, brotli
import pefile

d = open("wayra_build.exe", "rb").read()
pe = pefile.PE(data=d, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase


def r2f(rva):
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + max(s.Misc_VirtualSize, s.SizeOfRawData):
            return s.PointerToRawData + (rva - s.VirtualAddress)
    return None


T = 0xdaebb8
for i in range(13):
    o = T + 32 * i
    kp, kl, dp, dl = struct.unpack_from("<QQQQ", d, o)
    ko, do = r2f(kp - IB), r2f(dp - IB)
    key = d[ko:ko + kl].decode(errors="replace")
    print(i, key, "kva", hex(kp), "klen", kl, "dva", hex(dp), "dlen", dl, "ko", hex(ko), "do", hex(do))
    if i == 12:
        slice_ = d[do:do + dl]
        print("  slice head", slice_[:16].hex(), "tail", slice_[-16:].hex(), "len", len(slice_), "file end?", do + dl, len(d))
        try:
            raw = brotli.decompress(slice_)
            print("  decompressed", len(raw))
        except Exception as e:
            print("  FAIL", e)
        disk = open("wayra_assets/assets_index-gjpJwbhc.js", "rb").read()
        comp = brotli.compress(disk, quality=11, lgwin=22, lgblock=0)
        print("  recompress", len(comp), "equal_to_slice", comp == slice_)
        for j in range(min(len(comp), len(slice_))):
            if comp[j] != slice_[j]:
                print("  first diff at", j, hex(comp[j]), hex(slice_[j]))
                break
