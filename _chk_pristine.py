import hashlib
p="wayra_build.exe.bak_brand"
D=open(p,"rb").read()
print("sha256",hashlib.sha256(D).hexdigest())
print("sha1",hashlib.sha1(D).hexdigest())
print("size",len(D))
print("lower solara",D.lower().count(b"solara"),"case-solara",D.count(b"solara"),"case-Solara",D.count(b"Solara"))
print("getsolara",D.count(b"getsolara"),"wayra",D.lower().count(b"wayra"))
