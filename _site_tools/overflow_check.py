import asyncio, glob, os
from playwright.async_api import async_playwright
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import SITE
pages = sorted(p.replace(os.sep, '/') for p in glob.glob('**/*.html', root_dir=SITE, recursive=True) if not p.replace(os.sep, '/').startswith('_site_tools/'))
JS = """() => { const cw = document.documentElement.clientWidth; const bad = [];
 for (const e of document.querySelectorAll('body *')) { if (e.closest('.partners-track, .w-nav-overlay, .navbar-menu-wrapper, .why-content-wrapper, [style*="translate"]')) continue;
   const r = e.getBoundingClientRect(); if (r.width && r.right > cw + 1) bad.push((e.className||e.tagName).toString().slice(0,40) + ' ' + Math.round(r.right));
   if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflowX === 'visible' && e.children.length === 0 && e.clientWidth > 0) bad.push('text-overflow:' + (e.className||e.tagName).toString().slice(0,30)); }
 return [document.documentElement.scrollWidth - cw, bad.slice(0, 4)]; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        for w in (320, 375, 768, 1024):
            ctx = await b.new_context(viewport={'width': w, 'height': 800}, is_mobile=w < 768, has_touch=w < 768)
            pg = await ctx.new_page()
            for path in pages:
                await pg.goto('http://localhost:8765/' + path, wait_until='load')
                await pg.wait_for_timeout(250)
                extra, bad = await pg.evaluate(JS)
                if extra > 0 or bad: print(w, path, 'overflow', extra, bad)
            await ctx.close()
        await b.close(); print('checked', len(pages), 'pages x 4 widths')
asyncio.run(main())
