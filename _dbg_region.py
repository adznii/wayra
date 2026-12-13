for name in ("_pristine_exe.bin", "wayra_native.exe", "wayra_build.exe"):
    d = open(name, "rb").read()
    for off, ln in ((0xda3bf8, 40), (0xda3c11, 32), (0xda2bf8, 32), (0xda32e8, 32)):
        print(f"{name:22s} @0x{off:x}: {d[off:off+ln]!r}")
    print()
