import re
css=open('wayra_assets/assets_index-BNyxkkL2.css',encoding='utf-8').read()
print('len',len(css))
# split selectors at top level approximately
sels=re.findall(r'(?:^|})([^{}@]+)\{',css)
print('rules',len(sels))
for key in ['#titlebar','#sidebar','#bottombar','#main','#file-manager','.splash','.logo-wrap','.logo','.side-btn','.win-btn','#tabbar','.tab','#editor-frame','#console','.bot-btn','.mcp-chip','.status-pill']:
    hits=[s.strip()[:120] for s in sels if key in s]
    print('---',key,len(hits))
    for h in hits[:8]: print('   ',h)
