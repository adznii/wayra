import struct
D=open("wayra_build.exe","rb").read()
for base in (0xdc0b5e,0xe05190,0xe12799):
    print(f"=== cluster @0x{base:x} ===")
    win=D[base-40:base+140]
    print(repr(win))
    # locate each literal
    for lit in (b"getsolara.dev",b"getsolara.gg",b"solara.gg",b"solara.net",b"solara.png"):
        j=D.find(lit,base-40,base+200)
        print(" ",lit,hex(j) if j>=0 else None)
