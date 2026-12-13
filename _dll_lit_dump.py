import struct

D = open(r"bin\dll\SolaraV3.dll", "rb").read()
IB = 0x180000000

def dump(raw, n, label):
    b = D[raw:raw + n]
    print(label, hex(raw), repr(b))

dump(0xff5bc8, 48, "report_err")
dump(0xffa148, 64, "domains")
dump(0xffa228, 32, "ua")
dump(0xffa320, 32, "banner")
dump(0xffa350, 24, "crashpath")
dump(0xffa370, 130, "fatal")

# VERSIONINFO: parse strings
base = 0x11b54a0
blob = D[base:base + 768]
print("blob head", blob[:6])

def walk(off, end, depth=0):
    while off + 6 <= end:
        wlen, vlen, typ = struct.unpack_from("<HHH", blob, off)
        if wlen == 0:
            break
        key_end = off + 6
        while key_end + 1 < off + wlen and blob[key_end:key_end + 2] != b"\x00\x00":
            key_end += 2
        key = blob[off + 6:key_end].decode("utf-16-le", "replace")
        vstart = key_end + 2
        val = blob[vstart:vstart + vlen * (1 if typ == 1 else 2)]
        if typ == 1:
            val_txt = val.decode("latin-1", "replace")
        else:
            val_txt = val.decode("utf-16-le", "replace")
        print("  " * depth + f"@{off:#x} wlen={wlen} vlen={vlen} typ={typ} key={key!r} val={val_txt!r}")
        if typ == 1 and key not in ("VS_VERSION_INFO",):
            walk(vstart + (vlen or 0) + ((4 - ((vlen or 0) + (vstart - off)) % 4) % 4), off + wlen, depth + 1)
        else:
            walk(vstart, off + wlen, depth + 1)
        pad = (4 - (wlen % 4)) % 4
        off += wlen + pad

walk(0, 768)
