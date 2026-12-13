import re, collections
css=open('wayra_assets/assets_index-BNyxkkL2.css',encoding='utf-8').read()
hexes=re.findall(r'#[0-9a-fA-F]{3,8}\b',css)
c=collections.Counter(h.lower() for h in hexes)
print('hex literals',len(hexes),'distinct',len(c))
for h,n in c.most_common():
    print(n,h)
print('rgba count',len(re.findall(r'rgba?\(',css)))
for m in sorted(set(re.findall(r'rgba?\([^)]*\)',css))):
    print(m)
