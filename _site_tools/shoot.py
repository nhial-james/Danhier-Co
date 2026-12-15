"""Full-page screenshots of the local site. usage: python shoot.py OUTDIR WIDTH page1 page2 ..."""
import sys, os, asyncio
from playwright.async_api import async_playwright
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE = os.environ.get("BASE", "http://localhost:8765/")
async def main():
    out, w, pages = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        ctx = await b.new_context(viewport={"width": w, "height": 900}, device_scale_factor=1,
                                  is_mobile=w < 768, has_touch=w < 768)
        errs = []
        for pg in pages:
            page = await ctx.new_page()
            page.on("console", lambda m, pg=pg: m.type in ("error", "warning") and errs.append(f"{pg}: {m.type}: {m.text}"))
            page.on("pageerror", lambda e, pg=pg: errs.append(f"{pg}: pageerror: {e}"))
            page.on("response", lambda r, pg=pg: r.status >= 400 and errs.append(f"{pg}: HTTP {r.status} {r.url}"))
            await page.goto(BASE + pg, wait_until="networkidle")
            y = 0
            while y < await page.evaluate("document.documentElement.scrollHeight"):
                await page.evaluate(f"window.scrollTo(0,{y})"); await page.wait_for_timeout(140); y += 400
            await page.evaluate("window.scrollTo(0,0)"); await page.wait_for_timeout(2500)
            name = pg.replace("/", "__").replace(".html", "") or "index"
            await page.screenshot(path=os.path.join(out, f"{name}-{w}.png"), full_page=True)
            await page.close()
        await b.close()
        print("\n".join(errs) or "no console errors")
asyncio.run(main())
