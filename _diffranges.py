a = open('SolaraV3.exe', 'rb').read()
b = open('wayra_build.exe', 'rb').read()
assert len(a) == len(b)
diff = [i for i in range(len(a)) if a[i] != b[i]]
print('diff bytes:', len(diff))
if diff:
    ranges = []
    s = diff[0]; p = diff[0]
    for i in diff[1:]:
        if i != p + 1:
            ranges.append((s, p + 1))
            s = i
        p = i
    ranges.append((s, p + 1))
    for s, e in ranges:
        print('0x%08x..0x%08x (%d)' % (s, e, e - s))
