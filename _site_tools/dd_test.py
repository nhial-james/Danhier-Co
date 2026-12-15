import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        for w, h in [(1440, 700), (1280, 650), (1920, 900)]:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            await pg.goto('http://localhost:8765/index.html', wait_until='load'); await pg.wait_for_timeout(800)
            t = pg.locator('.navbar-dropdown-toggle')
            await t.hover(); await pg.wait_for_timeout(700)
            info = await pg.evaluate("""() => { const l=document.querySelector('.navbar-dropdown-list'); const r=l.getBoundingClientRect();
              return [l.className, Math.round(r.top), Math.round(r.bottom), innerHeight, [...l.querySelectorAll('a')].map(a=>Math.round(a.getBoundingClientRect().bottom))]; }""")
            print(w, h, 'hover', info)
            await pg.screenshot(path=f'after3/dd_{w}x{h}.png')
            await t.click(); await pg.wait_for_timeout(700)
            info2 = await pg.evaluate("() => document.querySelector('.navbar-dropdown-list').className")
            print(w, h, 'after click', info2)
            await pg.close()
        await b.close()
asyncio.run(main())
