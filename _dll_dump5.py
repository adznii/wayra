D = open(r"bin\dll\SolaraV3.dll","rb").read()
IB = 0x180000000
def hexdump(off, n, label):
    print(f"== {label} @0x{off:x} (VA 0x{IB+off+0x1400:x})")
    seg = D[off:off+n]
    for k in range(0, len(seg), 16):
        row = seg[k:k+16]
        asc = "".join(chr(b) if 32 <= b < 127 else "." for b in row)
        print(f"0x{off+k:08x}  {row.hex(' ')}  {asc}")
    print()
hexdump(0xff5bc0, 0x60, "report_err")
hexdump(0xffa130, 0x140, "domain slots")
hexdump(0xffa2f8, 0x130, "log/banner/fatal")
hexdump(0xff9a60, 0x60, "bootstrapper env")

# assembled VA ranges for lea scan
print("VA map:")
for off,ln,name in [(0xff5bc0,0x60,"report_err"),(0xffa130,0x140,"domains"),(0xffa2f8,0x130,"banner/fatal")]:
    print(f"  {name}: file 0x{off:x}  VA 0x{IB+off+0x1400:x}..0x{IB+off+ln+0x1400:x}")
