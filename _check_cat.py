import io

js = io.open("wayra_assets/assets_index-gjpJwbhc.js", encoding="utf-8").read()
css = io.open("wayra_assets/assets_index-BNyxkkL2.css", encoding="utf-8").read()
for k in ["data-cat", "dataset.cat", "set-tab", "set-panel", 'wayra"']:
    print("## JS", k, js.count(k))
for k in ["data-cat", "set-panel", "set-tab"]:
    print("## CSS", k, css.count(k))
i = 0
while True:
    i = js.find("dataset.cat", i)
    if i < 0:
        break
    print("JS ctx", i, repr(js[max(0, i - 90):i + 120]))
    i += 5
i = 0
while True:
    i = css.find("data-cat", i)
    if i < 0:
        break
    print("CSS ctx", i, repr(css[max(0, i - 90):i + 120]))
    i += 5
i = 0
while True:
    i = js.find("set-panel", i)
    if i < 0:
        break
    print("JS set-panel", i, repr(js[max(0, i - 90):i + 120]))
    i += 5
