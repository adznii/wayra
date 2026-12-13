import re
c = open("wayra_assets/assets_index-BNyxkkL2.css", encoding="utf-8").read()
for m in re.finditer(r"[^}]{0,240}#splash[^}]*\}", c):
    print(m.group(0))
    print("-" * 20)
d = open("wayra_assets/index.html", encoding="utf-8").read()
print("=== settings groups")
for m in re.finditer(r'<div class="set-group-title">([^<]*)</div>', d):
    print(m.group(1))
print("=== 'about' hits")
for m in re.finditer(r"about", d, re.I):
    s = max(0, m.start() - 100); e = min(len(d), m.end() + 120)
    print(d[s:e].replace("\n", "\\n")[:220])
