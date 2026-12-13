import re, collections
d = open('wayra_build.exe','rb').read()

def ctx(pat, name, after=24, before=8):
    print(f'==== {name} ====')
    i = 0
    n = 0
    while True:
        i = d.find(pat, i)
        if i < 0: break
        n += 1
        pre = d[max(0,i-before):i]
        post = d[i+len(pat):i+len(pat)+after]
        print(f'{i:#010x} {pre!r} [{pat!r}] {post!r}')
        i += 1
    print(f'-- count {n}')

for pat in (b'Solara V3', b"Solara's", b'Solara.', b'SolaraTab', b'Solara'):
    ctx(pat, pat.decode())
print()
for pat in (b'start_solara:', b'[solara]', b'.solara-tmp', b'.solara-', b'-tmp', b'SOLARA_'):
    ctx(pat, pat.decode())
