import io, shutil, brotli

SRC = 'assets_all/assets_index-BNyxkkL2.css'   # pristine build css
P = 'wayra_assets/assets_index-BNyxkkL2.css'
shutil.copyfile(SRC, P)

s = io.open(P, encoding='utf-8').read()
orig_len = len(s)

# ---- 1. sidebar property initial value ----
old_prop = '@property --sidebar-w{syntax:"<length>";inherits:true;initial-value:46px}'
new_prop = '@property --sidebar-w{syntax:"<length>";inherits:true;initial-value:44px}'
assert s.count(old_prop) == 1
s = s.replace(old_prop, new_prop)

# ---- 2. :root token rail ----
i = s.find(':root{--chrome:#08000d;')
assert i > 0
j = s.find('}', i)
old_root = s[i:j + 1]
new_root = (':root{--chrome:#00090d;--editor-bg:#000707;--surface:#0f181c;'
 '--surface-hi:#1a2528;--surface-low:#050f12;--border:#212d31;'
 '--border-btn:#1c272b;--border-soft:#141f22;--border-hover:#273d3f;'
 '--focus-ring:#3f5255;--text:#f2f6f7;--text-dim:#7d868a;--text-faint:#5a6161;'
 '--kw:#a0aec8;--fn:#94dbd4;--accent-glow:#a0aec81a;--fn-glow:#94dbd41a;'
 '--btn-g1:#121d20;--btn-g2:#0d161a;--btn-gh1:#1c282c;--btn-gh2:#142024;'
 '--btn-ga1:#1e2b2f;--btn-ga2:#152225;--glass:#0f181ce0;'
 '--accent:#a0aec8;--accent-22:#a0aec838;--accent-45:#a0aec873;'
 '--accent-12:#a0aec81f;--accent-60:#a0aec899;'
 '--ok:#46a758;--bad:#e5484d;--warn:#e0a73e;--info:#6fa8e8;'
 '--titlebar-h:44px;--sidebar-w:44px;--bottombar-h:40px;--filemanager-w:220px;'
 '--gutter:10px;--btn-gap:4px;--r-btn:3px;--r-tab:0px;--r-frame:3px;'
 '--logo-color:#e8f4f3;--ease:cubic-bezier(.2,.9,.25,1);--t-fast:.12s;--t-med:.18s}')
s = s[:i] + new_root + s[j + 1:]

# ---- 3. brand literals outside :root ----
for old, new in [('#c8a0c81f', '#a0aec81f'),   # splash fallback tint
                 ('#08000ded', '#00090ded'),   # ban overlay
                 ('#5a1c29', '#5a292d')]:      # close hover
    n = s.count(old)
    print('literal', old, 'x', n)
    s = s.replace(old, new)

# ---- 3b. console origin label in the base sheet ----
sol_old = 'content:"Solara \u00b7 "'
assert s.count(sol_old) == 1, s.count(sol_old)
s = s.replace(sol_old, 'content:"Wayra \u00b7 "')

# ---- 4. type ----
font_body_old = 'font-family:-apple-system,BlinkMacSystemFont,SF Pro Text,Inter,Segoe UI Variable Text,Segoe UI,Roboto,Helvetica Neue,Arial,sans-serif'
font_body_new = 'font-family:Bahnschrift,"Segoe UI Variable Text","Segoe UI",Inter,system-ui,sans-serif'
assert s.count(font_body_old) == 1
s = s.replace(font_body_old, font_body_new)

font_empty_old = 'font-family:-apple-system,BlinkMacSystemFont,Segoe UI Variable Text,Segoe UI,sans-serif'
font_empty_new = 'font-family:Bahnschrift,"Segoe UI","Segoe UI Variable Text",sans-serif'
assert s.count(font_empty_old) == 1
s = s.replace(font_empty_old, font_empty_new)

font_code_old = 'font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace'
font_code_new = 'font-family:"Cascadia Mono",Consolas,"SF Mono",Menlo,monospace'
assert s.count(font_code_old) == 1
s = s.replace(font_code_old, font_code_new)

font_fallback_old = 'font:13px/19px Consolas,Cascadia Mono,SF Mono,Menlo,monospace'
font_fallback_new = 'font:13px/19px "Cascadia Mono",Consolas,"SF Mono",Menlo,monospace'
assert s.count(font_fallback_old) == 1
s = s.replace(font_fallback_old, font_fallback_new)

font_mcp_old = 'font:12px/1.5 Consolas,Cascadia Mono,SF Mono,Menlo,monospace'
font_mcp_new = 'font:12px/1.5 "Cascadia Mono",Consolas,"SF Mono",Menlo,monospace'
assert s.count(font_mcp_old) == 1
s = s.replace(font_mcp_old, font_mcp_new)

# ---- 5. signature layer: the authored skin is the only layer ----
layer = io.open('_wayra_skin.css', encoding='utf-8').read()
assert 'WAYRA SKIN' in layer

import re as _re
def _minify_css(css):
    css = _re.sub(r'/\*.*?\*/', '', css, flags=_re.S)
    css = _re.sub(r'\s+', ' ', css)
    css = _re.sub(r'\s*([{};,])\s*', r'\1', css)
    css = _re.sub(r'\s*:\s*', ':', css)
    css = _re.sub(r'\s*>\s*', '>', css)
    # zero units and leading zeros
    css = _re.sub(r'(?<![\w.#-])0(?:px|em|rem|%|s|ms)(?![\w])', '0', css)
    css = _re.sub(r'(?<![\d])0\.(\d)', r'.\1', css)
    # drop overridden declarations inside a block
    def _dedupe(m):
        body = m.group(1)
        decls = [d for d in body.split(';') if d]
        seen = {}
        order = []
        for d in decls:
            prop = d.split(':', 1)[0].strip().lower()
            if prop not in seen:
                order.append(prop)
            seen[prop] = d  # later wins
        return '{' + ';'.join(seen[k] for k in order) + '}'
    css = _re.sub(r'\{([^{}]*)\}', _dedupe, css)
    css = css.replace(';}', '}').replace(';;', ';')
    return css.strip()

raw_layer = len(layer)
layer = _minify_css(layer)
print('layer raw', raw_layer, '-> min', len(layer))
s = s + layer
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)

comp = brotli.compress(s.encode('utf-8'), quality=11, lgwin=22, lgblock=0)
print('base chars', orig_len, '+ layer', len(layer), '-> total', len(s))
print('compressed', len(comp), 'capacity 21881', 'margin', 21881 - len(comp))
print('solara hits', s.lower().count('solara'))
print('accent sample', s.count('#a0aec8'))
