"""Share images (1200x630 JPEG) for every page, rendered with headless Chromium. Cached by content hash in state/og.json."""
import hashlib, html, io, json, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state", "og.json")
TMP = os.path.join(ROOT, "build", "og")
LOGO = open(os.path.join(ROOT, "static", "img", "ctrl-logo.svg"), encoding="utf-8").read()

TPL = """<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>
@font-face{font-family:Alex;src:url(../../static/fonts/alexandria-bold.woff2)}
@font-face{font-family:Plex;src:url(../../static/fonts/plex-arabic-medium.woff2)}
@font-face{font-family:Inst;src:url(../../static/fonts/instrument-semibold.woff2)}
*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;background:#151413;color:#ece9e3;font-family:Plex,sans-serif;position:relative}
.g1{position:absolute;inset:0;background:radial-gradient(900px 600px at 100%% 0%%,rgba(250,103,95,.33),transparent 60%%),radial-gradient(700px 500px at 0%% 100%%,rgba(156,140,255,.22),transparent 60%%)}
.in{position:absolute;inset:64px 72px;display:flex;flex-direction:column}
.keys{display:flex;gap:14px;align-items:center;direction:ltr;justify-content:flex-end}
.kc{font:600 30px Inst,sans-serif;padding:14px 22px;border-radius:14px;background:linear-gradient(180deg,#34322f,#262422);border:1px solid rgba(255,255,255,.14);border-bottom:6px solid #0c0b0a;color:#ece9e3}
.kc.m{background:linear-gradient(180deg,#ff8f87,%(color)s);color:#141414;border-color:rgba(0,0,0,.2);border-bottom-color:rgba(0,0,0,.45)}
.plus{font:600 30px Inst;color:#9f9a92}
h1{font:700 %(fs)spx/1.32 Alex,sans-serif;margin-top:auto;max-width:1000px}
.foot{margin-top:34px;display:flex;align-items:center;justify-content:space-between;font-size:26px;color:#cfcac2}
.foot .sp{display:flex;align-items:center;gap:14px}
.foot svg{height:34px;width:auto;color:#fff}
.bar{position:absolute;bottom:0;left:0;right:0;height:10px;background:%(color)s}
</style></head><body><div class="g1"></div><div class="in">
<div class="keys">%(keys)s</div>
<h1>%(title)s</h1>
<div class="foot"><span>كورس الميديا باينج المجاني · بالصور خطوة بخطوة</span><span class="sp">برعاية %(logo)s</span></div>
</div><div class="bar"></div></body></html>"""


def render(jobs, out_dir):
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    todo = []
    for name, title, m in jobs:
        color = m["color"] if m else "#fa675f"
        cap = m["cap"] if m else None
        keys = '<span class="kc m">Ctrl</span>' + (f'<span class="plus">+</span><span class="kc">{html.escape(cap)}</span>' if cap else "")
        fs = 64 if len(title) < 40 else (56 if len(title) < 60 else 48)
        doc = TPL % {"color": color, "keys": keys, "title": html.escape(title), "logo": LOGO, "fs": fs}
        h = hashlib.sha1(doc.encode()).hexdigest()[:12]
        if state.get(name) != h or not os.path.exists(os.path.join(out_dir, name)):
            todo.append((name, doc, h))
    if not todo:
        return
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        for name, doc, h in todo:
            fp = os.path.join(TMP, name + ".html")
            open(fp, "w", encoding="utf-8").write(doc)
            pg.goto("file://" + fp, wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(40)
            png = pg.screenshot()
            im = Image.open(io.BytesIO(png)).convert("RGB")
            im.save(os.path.join(out_dir, name), "JPEG", quality=84, optimize=False, progressive=True)
            state[name] = h
        br.close()
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(state, open(STATE, "w"), indent=1, sort_keys=True)
    print(f"og: {len(todo)} images")
