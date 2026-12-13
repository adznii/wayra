import sys

d = open('wayra_build.exe','rb').read()

def dump(a, b):
    i = a
    while i < b:
        ch = d[i:i+16]
        asc = ''.join(chr(x) if 32 <= x < 127 else '.' for x in ch)
        print('%08x  %-47s  |%s|' % (i, ' '.join('%02x' % x for x in ch), asc))
        i += 16

for spec in sys.argv[1:]:
    a, b = spec.split(':')
    a = int(a, 16); b = int(b, 16)
    print('===== 0x%x..0x%x =====' % (a, b))
    dump(a, b)
