"""Finds Webflow-animated elements still invisible after the whole page has been scrolled slowly."""
import asyncio, sys
from playwright.async_api import async_playwright
pages = sys.argv[2:]; widths = [int(x) for x in sys.argv[1].split(',')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        for w in widths:
            ctx = await b.new_context(viewport={'width': w, 'height': 900 if w > 500 else 760}, is_mobile=w < 768, has_touch=w < 1024)
            pg = await ctx.new_page()
            for path in pages:
                await pg.goto('http://127.0.0.1:8770/' + path, wait_until='load'); await pg.wait_for_timeout(500)
                y = 0
                while y < await pg.evaluate('document.documentElement.scrollHeight'):
                    await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(90); y += 250
                await pg.wait_for_timeout(1500)
                bad = await pg.evaluate("""() => [...document.querySelectorAll('[data-w-id]')].filter(e => {
                    const s = getComputedStyle(e), r = e.getBoundingClientRect(); return r.height > 0 && s.display !== 'none' && +s.opacity < 0.2 && !e.closest('.navbar');
                  }).map(e => e.className.split(' ').slice(-1)[0] + '@' + Math.round(e.getBoundingClientRect().top + scrollY))""")
                print(w, path, bad or 'ok', flush=True)
            await ctx.close()
        await b.close()
asyncio.run(main())
