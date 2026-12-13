import struct
d = open('wayra_build.exe','rb').read()

def show(start, end, label):
    print(f'==== {label} {start:#x}..{end:#x} ====')
    for base in range(start, end, 16):
        chunk = d[base:base+16]
        hx = ' '.join(f'{c:02x}' for c in chunk)
        asc = ''.join(chr(c) if 32 <= c < 127 else '.' for c in chunk)
        print(f'{base:08x}  {hx:<47}  {asc}')

show(0x11d0f0, 0x11d130, 'tmp constructor')
show(0x5c2340, 0x5c2380, 'fatal ctor')
show(0xd4d4f0, 0xd4d760, 'start pool + tab')
show(0xd4d960, 0xd4df00, 'load/error pools')
show(0xdb5320, 0xdb5390, 'solaratitle ctx')
show(0xdc08d0, 0xdc0a60, 'post cluster')
show(0xdfe3c0, 0xdfe630, 'console source')
show(0xdb4fa0, 0xdb5000, 'pipe')
show(0x237020, 0x237050, 'bootstrap imm A')
show(0x237b40, 0x237b70, 'bootstrap imm B')
show(0xdc0b40, 0xdc0be0, 'domain trio 1')
show(0xe05180, 0xe051f0, 'domain trio 2')
show(0xe12790, 0xe127f0, 'domain trio 3')
