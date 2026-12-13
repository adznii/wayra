"""Find (VA,len) carriers for a literal and report every occurrence of a target
string with classification-friendly context. Read-only."""
import struct, sys, re
import pefile

P = "wayra_build.exe"
data = open(P, "rb").read()
pe = pefile.PE(data=data, fast_load=True)
IB = pe.OPTIONAL_HEADER.ImageBase
secs = [(s.Name.rstrip(b"\x00").decode(errors="replace"), s.VirtualAddress,
         max(s.Misc_VirtualSize, s.SizeOfRawData), s.PointerToRawData, s.SizeOfRawData)
        for s in pe.sections]


def off2va(off):
    for name, sva, vs, raw, rs in secs:
        if raw <= off < raw + rs:
            return IB + sva + (off - raw)
    return None


def va2off(va):
    rva = va - IB
    for name, sva, vs, raw, rs in secs:
        if sva <= rva < sva + vs:
            return raw + (rva - sva)
    return None


def carriers(target_off, ln):
    tva = off2va(target_off)
    out = []
    for name, sva, vs, raw, rs in secs:
        if name not in (".rdata", ".data", ".data.rel.ro"):
            continue
        for off in range(raw, raw + rs - 16, 8):
            v, l = struct.unpack_from("<QQ", data, off)
            if v == tva and l == ln:
                out.append((name, off))
    return out


def report(lit):
    hits = [m.start() for m in re.finditer(re.escape(lit), data)]
    print(f"== {lit!r} ({len(lit)} B) occurrences: {len(hits)}")
    for o in hits:
        cs = carriers(o, len(lit))
        print(f"   @0x{o:x} va=0x{(off2va(o) or 0):x} carriers={[(n, hex(c)) for n, c in cs]}")
    return hits


for lit in [b"Solara V3 IDE", b"SolaraTab", b"solara-theme.json", b"SolaraV3.pdb",
            b"SolaraV3.dll", b"SolaraV3_loaded_", b"SolaraV3.exe", b"solara_v3_lib",
            b"solara-mcp", b"solara.banned", b"solara:start-failed", b"solara:ready"]:
    report(lit)
