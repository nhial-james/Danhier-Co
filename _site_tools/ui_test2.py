import os
import asyncio
from playwright.async_api import async_playwright
import tempfile
CV = os.path.join(tempfile.gettempdir(), "fmc-test-cv.pdf")
open(CV, "wb").write(b"%PDF-1.4
1 0 obj<<>>endobj
trailer<<>>
%%EOF
")
B = 'http://127.0.0.1:8766/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        pg = await b.new_page(viewport={'width': 1440, 'height': 800})
        await pg.goto(B + 'jobs/front-office-manager.html#apply', wait_until='load'); await pg.wait_for_timeout(600)
        print('opened via #apply', await pg.evaluate("getComputedStyle(document.querySelector('[data-apply-panel]')).display"))
        await pg.click('#apply-form [type=submit]'); await pg.wait_for_timeout(300)
        print('empty submit stays', await pg.evaluate("getComputedStyle(document.getElementById('apply-form')).display"))
        await pg.fill('#apply-name', 'Browser Test'); await pg.fill('#apply-email', 'browser@example.com'); await pg.fill('#apply-phone', '+254 711 000000')
        await pg.set_input_files('#apply-cv', CV); await pg.check('#apply-consent', force=True)
        await pg.click('#apply-form [type=submit]')
        await pg.wait_for_selector('#apply .w-form-done', state='visible', timeout=15000)
        print('success:', await pg.text_content('#apply .success-text'))
        await pg.screenshot(path='after4/apply-success.png')
        await pg.fill('#newsletter-email', 'news2@example.com'); await pg.click('.newsletter-form button')
        await pg.wait_for_function("document.querySelector('.newsletter-status').textContent.indexOf('Thank you') > -1", timeout=15000)
        print('newsletter:', await pg.text_content('.newsletter-status'))
        await b.close()
asyncio.run(main())
