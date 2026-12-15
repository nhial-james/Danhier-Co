"""Download chosen Pexels photos (free Pexels licence) and export them at the template's original
image aspect ratios as WebP + responsive variants. Re-runnable."""
import os, subprocess, sys
from PIL import Image
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from paths import SITE as _SITE
SITE = os.path.join(_SITE, 'images')
CACHE = os.path.join(ROOT, 'photo_src'); os.makedirs(CACHE, exist_ok=True)
# slug: (pexels id, target w, target h, horizontal focus 0..1, vertical focus 0..1)
PLAN = {
 'dc-hero': (30689114, 1366, 911, .5, .4),
 'dc-home-info': (19957218, 1200, 1183, .5, .4),
 'dc-home-story': (9488840, 1200, 1105, .5, .4),
 'dc-home-why': (9301829, 1200, 1293, .5, .4),
 'dc-cta': (8730904, 1366, 713, .5, .4),
 'dc-best': (4989174, 1200, 1256, .5, .4),
 'dc-about-team': (3869649, 1440, 960, .5, .4),
 'dc-about-consultants': (9301293, 1200, 1256, .5, .4),
 'dc-about-leadership': (36551042, 1200, 1143, .5, .4),
 'dc-svc-policy-a': (6170642, 1200, 1353, .5, .4),
 'dc-svc-policy-b': (7841489, 1200, 1315, .5, .4),
 'dc-svc-orgdev-a': (12361162, 1200, 1353, .5, .4),
 'dc-svc-orgdev-b': (5668496, 1200, 1315, .5, .4),
 'dc-svc-compliance-a': (7654126, 1200, 1353, .5, .4),
 'dc-svc-compliance-b': (6170646, 1200, 1315, .5, .4),
 'dc-svc-academic-a': (27769510, 1200, 1353, .5, .4),
 'dc-svc-academic-b': (5940713, 1200, 1315, .5, .4),
 'dc-svc-career-a': (5439148, 1200, 1353, .5, .4),
 'dc-svc-career-b': (5439436, 1200, 1315, .5, .4),
 'dc-svc-digital-a': (7971542, 1200, 1353, .5, .4),
 'dc-svc-digital-b': (13377868, 1200, 1315, .5, .4),
 'dc-svc-marketing-a': (7433325, 1200, 1353, .5, .4),
 'dc-svc-marketing-b': (7680650, 1200, 1315, .5, .4),
 'dc-svc-ai-a': (19805876, 1200, 1353, .5, .4),
 'dc-svc-ai-b': (1181672, 1200, 1315, .5, .4),
 'dc-svc-insurance-a': (7731331, 1200, 1353, .5, .4),
 'dc-svc-insurance-b': (8297145, 1200, 1315, .5, .4),
 'dc-svc-healthit-a': (5452252, 1200, 1353, .5, .4),
 'dc-svc-healthit-b': (5452224, 1200, 1315, .5, .4),
 'dc-svc-techpm-a': (5745179, 1200, 1353, .5, .4),
 'dc-svc-techpm-b': (9301248, 1200, 1315, .5, .4),
 'dc-seg-healthcare': (34605560, 1200, 800, .5, .4),
 'dc-seg-insurers': (8297705, 1200, 800, .5, .4),
 'dc-seg-education': (34211750, 1200, 800, .5, .4),
 'dc-seg-ngos': (39942531, 1200, 800, .5, .4),
 'dc-seg-smes': (30020992, 1200, 800, .5, .4),
 'dc-seg-individuals': (8770475, 1200, 800, .5, .4),
 'dc-seg-government': (9182268, 1200, 800, .5, .4),
 'dc-seg-research': (19126179, 1200, 800, .5, .4),
 'dc-seg-associations': (28102680, 1200, 800, .5, .4),
 'dc-seg-fintech': (8475146, 1200, 800, .5, .4),
}
VARIANTS = (500, 800, 1080)
def fetch(pid):
    p = os.path.join(CACHE, f'{pid}.jpg')
    if not os.path.exists(p) or os.path.getsize(p) < 20000:
        url = f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=2000'
        subprocess.run(['curl', '-sL', url, '-o', p], check=True)
    return p
def crop(im, w, h, fx, fy):
    sw, sh = im.size; r = w / h
    if sw / sh > r: cw, ch = int(sh * r), sh
    else: cw, ch = sw, int(sw / r)
    x = int((sw - cw) * fx); y = int((sh - ch) * fy)
    return im.crop((x, y, x + cw, y + ch)).resize((w, h), Image.LANCZOS)
if __name__ == '__main__':
    for slug, (pid, w, h, fx, fy) in PLAN.items():
        im = Image.open(fetch(pid)).convert('RGB')
        out = crop(im, w, h, fx, fy)
        out.save(os.path.join(SITE, f'{slug}.webp'), 'WEBP', quality=80, method=6)
        for vw in VARIANTS:
            if vw < w:
                out.resize((vw, round(h * vw / w)), Image.LANCZOS).save(
                    os.path.join(SITE, f'{slug}-p-{vw}.webp'), 'WEBP', quality=78, method=6)
        print(slug, im.size, '->', (w, h))
