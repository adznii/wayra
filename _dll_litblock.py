import struct
D = open(r"bin\dll\SolaraV3.dll", "rb").read()

def dump(start, end, label):
    print("==", label, hex(start), hex(end), "==")
    for i in range(start, end, 16):
        b = D[i:i+16]
        text = "".join(chr(c) if 32 <= c < 127 else "." for c in b)
        print(f"{i:08x} {b.hex(' ')}  |{text}|")

dump(0xff5b80, 0xff5d20, "report-error area")
dump(0xffa0f0, 0xffa460, "domain + version + fatal area")
