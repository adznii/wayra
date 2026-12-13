import re
for fp in ["wayra_assets/index.html","wayra_assets/assets_index-gjpJwbhc.js","wayra_assets/assets_index-BNyxkkL2.css"]:
    d = open(fp,"rb").read().decode("utf-8")
    print("="*25, fp)
    for m in re.finditer(r"(?i)solara", d):
        s,e=m.start(),m.end()
        a=max(0,s-45); b=min(len(d),e+45)
        ctx = d[a:b].replace("\n"," ")
        print(f"  {s:#08x}: ...{ctx}...")
