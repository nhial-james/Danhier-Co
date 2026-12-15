import asyncio, sys
from playwright.async_api import async_playwright
async def run(block):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        pg = await b.new_page(viewport={'width':1440,'height':900})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
        if block: await pg.route(block, lambda r: r.abort())
        await pg.goto('http://localhost:8765/' + sys.argv[1], wait_until='networkidle')
        await pg.wait_for_timeout(2500)
        n = await pg.evaluate("[...document.querySelectorAll('[data-w-id]')].filter(e=>getComputedStyle(e).opacity==='0').length+'/'+document.querySelectorAll('[data-w-id]').length")
        await b.close(); return n, errs[:3]
for blk in [None, '**/fmc.js', '**/belgrade.css']:
    print(blk, asyncio.run(run(blk)))
