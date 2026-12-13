import json
d = open('SolaraV3.exe', 'rb').read()
R = 0xd4ac00
p = json.load(open('_plan_clean.json'))
seen = set()
for e in p:
    t, L = e['t'], e['len']
    if t in seen: continue
    seen.add(t)
    lo = max(0, t - 48)
    hi = t + L + 48
    seg = d[R+lo:R+hi]
    print(f"=== t={t} L={L} pos={e['pos']} tok={e['tok']}")
    print(repr(seg))
    print(f"    slice: {d[R+t:R+t+L]!r}")
