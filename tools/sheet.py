"""Contact sheet: tile several rendered figures into one PNG for a quick visual review.
usage: python3 tools/sheet.py id1 id2 ... [--out /tmp/sheet.png] [--w 1400]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
out = args[args.index("--out") + 1] if "--out" in args else "/tmp/sheet.png"
W = int(args[args.index("--w") + 1]) if "--w" in args else 1400
skip = {args[i + 1] for i, a in enumerate(args[:-1]) if a in ("--out", "--w")}
ids = [a for a in args if not a.startswith("--") and a not in skip]
ims = []
for i in ids:
    p = ROOT / "dist/assets/fig" / f"{i}-1x.webp"
    if not p.exists():
        p = ROOT / "dist/assets/fig" / f"{i}.webp"
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (40, 40, 40, 255))
    bg.alpha_composite(im)
    ims.append((i, bg.convert("RGB")))
cols = 2 if len(ims) > 1 else 1
cw = W // cols
rows = []
for k in range(0, len(ims), cols):
    chunk = ims[k:k + cols]
    scaled = []
    for name, im in chunk:
        r = cw / im.width
        scaled.append((name, im.resize((cw, int(im.height * r)))))
    h = max(s.height for _, s in scaled) + 26
    row = Image.new("RGB", (W, h), (24, 24, 24))
    d = ImageDraw.Draw(row)
    for j, (name, s) in enumerate(scaled):
        row.paste(s, (j * cw, 26))
        d.text((j * cw + 8, 6), name, fill=(250, 200, 80))
    rows.append(row)
H = sum(r.height for r in rows)
sheet = Image.new("RGB", (W, H), (24, 24, 24))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
sheet.save(out)
print("saved", out, sheet.size)
