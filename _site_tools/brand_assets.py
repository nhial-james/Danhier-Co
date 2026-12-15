"""Danhier & Co. brand files for the website: header/footer logos, favicons, badge and Open Graph images.

Source logos come from ../brand/logo (the approved Phase 2 files). PNGs are rendered with Playwright (Chromium).
Run on its own (python brand_assets.py) or via build_site.py.
"""
import os, re, shutil
from paths import SITE
HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.normpath(os.path.join(SITE, '..', 'brand', 'logo'))
IMG = os.path.join(SITE, 'images')

def clean_svg(src):
    # SVGs used in <img> cannot load web fonts, so drop the @import and rely on the fallback stacks.
    s = open(os.path.join(BRAND, src), encoding='utf-8').read()
    return re.sub(r'<defs><style>@import[^<]*</style></defs>', '', s)

def run():
    open(os.path.join(IMG, 'danhier-logo-header.svg'), 'w', encoding='utf-8').write(clean_svg('logo-primary.svg'))
    open(os.path.join(IMG, 'danhier-logo-white.svg'), 'w', encoding='utf-8').write(clean_svg('logo-reversed.svg').replace('<rect width="960" height="190" fill="#0B2D5B"/>', ''))
    fav = clean_svg('favicon.svg')
    for name in ('favicon.svg', 'safari-pinned-tab.svg', 'app-icon-square.svg'):
        open(os.path.join(SITE, name), 'w', encoding='utf-8').write(fav)
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='msedge')
        pg = b.new_page(viewport={'width': 512, 'height': 512})
        pg.set_content(f'<html><body style="margin:0">{fav.replace(chr(39)+"64"+chr(39), "512").replace("width=\"64\" height=\"64\"", "width=\"512\" height=\"512\"")}</body></html>')
        big = os.path.join(HERE, '_fav512.png')
        pg.locator('svg').screenshot(path=big, omit_background=True)
        im = Image.open(big).convert('RGBA')
        for s in (16, 32, 48, 64, 96, 128, 192, 256, 384, 512):
            im.resize((s, s), Image.LANCZOS).save(os.path.join(SITE, f'favicon-{s}x{s}.png'))
        for name, s in (('android-chrome-192x192.png', 192), ('android-chrome-512x512.png', 512), ('apple-touch-icon.png', 180),
                        ('apple-touch-icon-152x152.png', 152), ('apple-touch-icon-167x167.png', 167), ('mstile-150x150.png', 150)):
            im.resize((s, s), Image.LANCZOS).save(os.path.join(SITE, name))
        im.resize((96, 96), Image.LANCZOS).save(os.path.join(IMG, 'danhier-badge-square.png'))
        im.save(os.path.join(SITE, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
        os.remove(big)
        # Open Graph cards
        logo = clean_svg('logo-reversed.svg')
        og = os.path.join(IMG, 'og'); os.makedirs(og, exist_ok=True)
        pg.set_viewport_size({'width': 1200, 'height': 630})
        for out, line in (('og-default.jpg', 'Practical expertise where health, technology and policy meet.'),
                          ('og-services.jpg', 'Health-IT · Insurance vetting · Digital · Careers · Proposals · Policy'),
                          ('og-blog-article.jpg', 'South Sudan and Kenya')):
            pg.set_content(f'''<html><body style="margin:0;width:1200px;height:630px;background:#0B2D5B;font-family:Georgia,serif;color:#fff;
                display:flex;flex-direction:column;justify-content:center;padding:0 90px;box-sizing:border-box;position:relative;overflow:hidden">
                <div style="width:760px">{logo}</div>
                <p style="font-size:40px;line-height:1.25;margin:40px 0 0;max-width:900px">{line}</p>
                <div style="position:absolute;right:-180px;bottom:-260px;width:700px;height:500px;border-top:34px solid #D9A520;border-radius:50%;transform:rotate(-14deg)"></div>
                </body></html>''')
            pg.screenshot(path=os.path.join(og, out[:-4] + '.png'))
            Image.open(os.path.join(og, out[:-4] + '.png')).convert('RGB').save(os.path.join(og, out), 'JPEG', quality=86, optimize=True)
            os.remove(os.path.join(og, out[:-4] + '.png'))
        b.close()
    wm = os.path.join(SITE, 'site.webmanifest')
    open(wm, 'w', encoding='utf-8').write('{"name":"Danhier & Co. Consultants","short_name":"Danhier & Co.","icons":[{"src":"/android-chrome-192x192.png","sizes":"192x192","type":"image/png"},{"src":"/android-chrome-512x512.png","sizes":"512x512","type":"image/png"}],"theme_color":"#0B2D5B","background_color":"#ffffff","display":"standalone"}\n')
    bc = os.path.join(SITE, 'browserconfig.xml')
    open(bc, 'w', encoding='utf-8').write('<?xml version="1.0" encoding="utf-8"?>\n<browserconfig><msapplication><tile><square150x150logo src="/mstile-150x150.png"/><TileColor>#0B2D5B</TileColor></tile></msapplication></browserconfig>\n')
    print('brand assets written')

if __name__ == '__main__':
    run()
