import re
for name in ["index.html", "assets_index-gjpJwbhc.js", "assets_index-BNyxkkL2.css"]:
    d = open("wayra_assets/" + name, encoding="utf-8").read()
    print("=" * 20, name, len(d))
    for pat in ["made by", "Made by", "credit", "Credit", "wayra.dev", "wayra.gg", "zax",
                "\u00a9", "copyright", "Copyright", "version", "Version", "discord", "Discord"]:
        for m in re.finditer(re.escape(pat), d):
            s = max(0, m.start() - 90)
            e = min(len(d), m.end() + 90)
            print(pat, "::", d[s:e].replace("\n", "\\n")[:240])
            break
