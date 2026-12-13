import brotli, os, json

# original compressed sizes from pack table
orig = {
 "event": 566, "/index.html": 7777, "no-clients": 9472, "splash.gif": 272702,
 "dist-js": 800, "webview": 1034, "window-C2": 247, "core": 920,
 "window-Cn": 3129, "index css": 13689, "logo.png": 39513, "index js": 44963,
}
# map extracted filenames
files = {}
for fn in os.listdir("assets_extracted"):
    p = os.path.join("assets_extracted", fn)
    files[fn] = open(p,"rb").read()
print("files:", sorted((k, len(v)) for k,v in files.items()))

# figure out key -> extracted file mapping by trying compress sizes
print("\n=== original recompress at q11/lgwin22 vs pack sizes ===")
for fn, b in sorted(files.items()):
    c = brotli.compress(b, quality=11, lgwin=22)
    print(f"{fn:40s} raw={len(b):8d} q11w22={len(c):8d}")
