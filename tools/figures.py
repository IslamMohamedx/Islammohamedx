"""Render figure snippets (figures/<module>/<id>.html) to WebP with headless Chromium.
Each snippet starts with a JSON comment:  <!-- {"w": 980, "alt": "...", "photo": false} -->
Output: dist/assets/fig/<id>.webp (2x) and <id>-1x.webp, plus state/figs.json {id: {hash, w, h, alt}}.
Only changed snippets (or a changed fig.css) are rendered again."""
import hashlib, io, json, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures")
STATE = os.path.join(ROOT, "state", "figs.json")
TMP = os.path.join(ROOT, "build", "fig")

META_RE = re.compile(r"^\s*<!--\s*(\{.*?\})\s*-->", re.S)


def snippets():
    out = {}
    for mod in sorted(os.listdir(FIG)):
        d = os.path.join(FIG, mod)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if f.endswith(".html"):
                fid = f[:-5]
                assert fid not in out, "duplicate figure id " + fid
                out[fid] = os.path.join(d, f)
    return out


def parse(path):
    src = open(path, encoding="utf-8").read()
    m = META_RE.match(src)
    meta = json.loads(m.group(1)) if m else {}
    body = src[m.end():] if m else src
    return meta, body


def encode(png_bytes, photo):
    im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    res = {}
    for key, scale in (("2x", 1.0), ("1x", 0.5)):
        img = im if scale == 1.0 else im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.LANCZOS)
        best = None
        for mode in ("lossless", "lossy"):
            buf = io.BytesIO()
            if mode == "lossless":
                img.save(buf, "WEBP", lossless=True, method=6, quality=90)
            else:
                img.save(buf, "WEBP", quality=88 if not photo else 82, method=6)
            data = buf.getvalue()
            if best is None or len(data) < len(best):
                best = data
            if not photo and mode == "lossless" and len(data) < 260_000:
                break  # flat UI: lossless is crisp and small enough
        res[key] = (best, img.width, img.height)
    return res


def render(out_dir, only=None, force=False):
    css = open(os.path.join(FIG, "fig.css"), encoding="utf-8").read()
    css_hash = hashlib.sha1(css.encode()).hexdigest()[:10]
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    todo = []
    all_snips = snippets()
    for fid, path in all_snips.items():
        if only and fid not in only:
            continue
        meta, body = parse(path)
        h = hashlib.sha1((css_hash + json.dumps(meta, sort_keys=True) + body).encode()).hexdigest()[:12]
        ok = os.path.exists(os.path.join(out_dir, fid + ".webp")) and os.path.exists(os.path.join(out_dir, fid + "-1x.webp"))
        if force or state.get(fid, {}).get("hash") != h or not ok:
            todo.append((fid, path, meta, body, h))
    # forget removed figures
    for fid in list(state):
        if fid not in all_snips:
            state.pop(fid)
    if not todo:
        return state
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1600, "height": 1200}, device_scale_factor=2)
        for fid, path, meta, body, h in todo:
            w = int(meta.get("w", 980))
            html = (
                '<!doctype html><html><head><meta charset="utf-8">'
                f'<link rel="stylesheet" href="../../figures/fig.css"><style>#fig{{width:{w}px}}</style></head>'
                f'<body><div id="fig" class="{meta.get("theme", "t-gen")}">{body}</div></body></html>'
            )
            tmp = os.path.join(TMP, fid + ".html")
            open(tmp, "w", encoding="utf-8").write(html)
            pg.goto("file://" + tmp, wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(60)
            box = pg.locator("#fig").bounding_box()
            pad = 18  # room for markers that sit outside the frame
            clip = {"x": max(0, box["x"] - pad), "y": max(0, box["y"] - pad),
                    "width": box["width"] + 2 * pad, "height": box["height"] + 2 * pad}
            png = pg.screenshot(clip=clip, omit_background=True)
            enc = encode(png, meta.get("photo", False))
            for key, (data, iw, ih) in enc.items():
                name = fid + (".webp" if key == "2x" else "-1x.webp")
                open(os.path.join(out_dir, name), "wb").write(data)
            state[fid] = {"hash": h, "w": enc["1x"][1], "h": enc["1x"][2], "alt": meta.get("alt", ""),
                          "kb": round(len(enc["2x"][0]) / 1024)}
            print(f"fig {fid}: {enc['1x'][1]}x{enc['1x'][2]} css px, {state[fid]['kb']} KB")
        br.close()
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False, sort_keys=True)
    return state


if __name__ == "__main__":
    out = os.path.join(ROOT, "dist", "assets", "fig")
    ids = {a for a in sys.argv[1:] if not a.startswith("--")}
    render(out, only=ids or None, force="--force" in sys.argv)
