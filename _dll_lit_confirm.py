import struct
D = open(r"bin\dll\SolaraV3.dll", "rb").read()

def rd(off, n):
    return D[off:off+n]

print("== domain region raw 0xffa120..0xffa1f0 ==")
h = rd(0xffa120, 0xd0)
for i in range(0, len(h), 16):
    chunk = h[i:i+16]
    asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
    print(f"  {0xffa120+i:08x}  {chunk.hex(' '):<47}  {asc}")

print("\n== UA region raw 0xffa220..0xffa250 ==")
h = rd(0xffa220, 0x40)
for i in range(0, len(h), 16):
    chunk = h[i:i+16]
    asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
    print(f"  {0xffa220+i:08x}  {chunk.hex(' '):<47}  {asc}")

print("\n== fatal region raw 0xffa360..0xffa400 ==")
h = rd(0xffa360, 0xa0)
for i in range(0, len(h), 16):
    chunk = h[i:i+16]
    asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
    print(f"  {0xffa360+i:08x}  {chunk.hex(' '):<47}  {asc}")

# decode what the unrolled loop produces from the literal at VA 0xffb548,
# given add 0xc1 and xor (0xf7+i)&0xff
print("\n== per-byte encode preview for dom slots ==")
for base_off, name, n in [(0xffa148, "dom_dev", 13), (0xffa158, "dom_gg", 12),
                          (0xffa168, "dom_net", 13), (0xffa178, "dom_solaragg", 9)]:
    src = rd(base_off, n)
    out = bytes((((src[i] + 0xc1) & 0xff) ^ ((0xf7 + i) & 0xff)) for i in range(n))
    print(f"  {name:13s} src={src} out={out.hex(' ')}")
