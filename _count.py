import re, os, collections
targets = {
 "SolaraV3.exe": [b"Solara", b"SOLARA", b"solara", b"getsolara", b"CMD Softworks", b"quiving"],
 "C:/Users/hello/Downloads/bin/dll/SolaraV3.dll": [b"Solara", b"SOLARA", b"solara", b"getsolara", b"CMD Softworks", b"quiving"],
 "C:/Users/hello/Downloads/bin/solara-mcp/solara-mcp.exe": [b"Solara", b"SOLARA", b"solara", b"getsolara", b"CMD Softworks", b"quiving"],
 "C:/Users/hello/Downloads/bin/slaunch/SLaunch.exe": [b"Solara", b"SOLARA", b"solara", b"getsolara", b"CMD Softworks", b"quiving"],
}
for path, needles in targets.items():
    data = open(path,"rb").read()
    print("="*100); print(path, len(data))
    for n in needles:
        cnt = data.count(n)
        print(f"  {n!r}: {cnt}")
