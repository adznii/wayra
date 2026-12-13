import hashlib, pefile, struct
P=r"bin\dll\SolaraV3.dll"
D=open(P,"rb").read()
print("size",len(D),"md5",hashlib.md5(D).hexdigest())
print("sha256",hashlib.sha256(D).hexdigest()[:16])
pe=pefile.PE(data=D,fast_load=False)
print("IB",hex(pe.OPTIONAL_HEADER.ImageBase))
for s in pe.sections:
    nm=s.Name.rstrip(b"\x00").decode(errors="replace")
    print(nm, "VA", hex(s.VirtualAddress), "raw", hex(s.PointerToRawData),
          "vsz", hex(s.Misc_VirtualSize), "rsz", hex(s.SizeOfRawData))
print("dirs:")
for e in pe.OPTIONAL_HEADER.DATA_DIRECTORY:
    if e.VirtualAddress:
        print(" ", e.name, hex(e.VirtualAddress), hex(e.Size))
