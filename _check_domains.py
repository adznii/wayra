d = open("_pristine_exe.bin", "rb").read()
for off, lit in [(0xdc0b5e, b"getsolara.dev"), (0xdc0b6b, b"getsolara.gg"),
                 (0xdc0b77, b"solara.gg"), (0xdc0bb0, b"download/v3/solara.png")]:
    got = d[off:off + len(lit)]
    print(hex(off), repr(got), "MATCH" if got == lit else "MISMATCH")
print("counts", d.count(b"getsolara"), d.count(b"solara.gg"),
      d.count(b"getsolara.dev"), d.count(b"getsolara.gg"),
      d.count(b"download/v3/solara.png"))
