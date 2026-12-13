import hashlib, os
src = r"C:\Users\hello\Desktop\wayra exec\_recover\raw.enc"
dst = r"C:\Users\hello\Desktop\wayra exec\wayra_build.exe"
d = open(src, "rb").read()
p = bytes(b ^ 0xA5 for b in d)
open(dst, "wb").write(p)
print("written", len(p))
print("sha1", hashlib.sha1(p).hexdigest())
print("sha256", hashlib.sha256(p).hexdigest())
print("mz", p[:2].hex())
