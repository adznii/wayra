import re
exe = open("SolaraV3.exe", "rb").read()
BASE = 0xd4ac00
print("=== EXE overlapping literal regions ===")
for lo, hi in [(11960, 12160), (686840, 686960), (686960, 687330), (761520, 761620), (436000, 436100)]:
    seg = exe[BASE+lo:BASE+hi]
    print(f"--- {lo}..{hi}")
    print(repr(seg))
    # printable view
    print("".join(chr(b) if 32 <= b < 127 else "." for b in seg))

print()
print("=== DLL context ===")
dll = open(r"C:\Users\hello\Downloads\bin\dll\SolaraV3.dll", "rb").read()
offs = [16750645, 16768408, 16768424, 16768440, 16768427, 16768456, 16768536,
        16768632, 16766656, 16769028, 16769053, 16768880, 18257724, 18584788,
        18584526, 18584848, 18584632, 18584476]
for o in offs:
    seg = dll[o-72:o+112]
    print(f"--- 0x{o:x}")
    print(repr(seg))
    print("".join(chr(b) if 32 <= b < 127 else "." for b in seg))
