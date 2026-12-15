"""sheet.py OUT page [page...] : one row per page; columns = available widths, scaled to the same height band."""
import sys, os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
out, pages = sys.argv[1], sys.argv[2:]
widths = [(1920, 380), (1024, 250), (768, 200), (320, 120)]
cols = []
for pg in pages:
    ims = []
    for w, tw in widths:
        f = f'{os.environ.get("VIS", "vis")}/{pg}-{w}.png'
        if os.path.exists(f):
            im = Image.open(f); ims.append(im.resize((tw, round(im.size[1] * tw / im.size[0]))))
    cols.append(ims)
H = max(sum(0 for _ in c) + max(i.size[1] for i in c) for c in cols)
W = sum(sum(i.size[0] + 8 for i in c) + 30 for c in cols)
s = Image.new('RGB', (W, H), '#bbb'); x = 0
for c in cols:
    for i in c: s.paste(i, (x, 0)); x += i.size[0] + 8
    x += 30
s.save(out); print(s.size)
