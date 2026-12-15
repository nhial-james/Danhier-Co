import os
import asyncio, os
from playwright.async_api import async_playwright
import tempfile
CV = os.path.join(tempfile.gettempdir(), "fmc-test-cv.pdf")
open(CV, "wb").write(b"%PDF-1.4
1 0 obj<<>>endobj
trailer<<>>
%%EOF
")
B = 'http://127.0.0.1:8766/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'after4'); os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        pg = await b.new_page(viewport={'width': 1440, 'height': 700})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        # 1 dropdown: click opens and stays open, all items within the viewport
        await pg.goto(B + 'index.html', wait_until='load'); await pg.wait_for_timeout(600)
        await pg.click('.navbar-dropdown-toggle'); await pg.wait_for_timeout(600)
        r = await pg.evaluate("() => { const l=document.querySelector('.navbar-dropdown-list'); return [l.classList.contains('w--open'), getComputedStyle(l).display, Math.round(l.getBoundingClientRect().bottom), innerHeight, [...l.querySelectorAll('a')].map(a=>Math.round(a.getBoundingClientRect().bottom))]; }")
        print('dropdown after click', r)
        await pg.screenshot(path=os.path.join(OUT, 'dropdown.png'), clip={'x': 0, 'y': 0, 'width': 1440, 'height': 520})
        print('hero buttons', await pg.eval_on_selector_all('.section-home-header a.button', 'els => els.map(e => e.textContent + " -> " + e.getAttribute("href"))'))
        print('nav buttons', await pg.eval_on_selector_all('.navbar-button-wrapper a', 'els => els.map(e => e.textContent + " -> " + e.getAttribute("href"))'))
        # 2 jobs page view toggle
        await pg.goto(B + 'jobs.html', wait_until='load'); await pg.wait_for_timeout(500)
        await pg.click('[data-view=grid]'); await pg.wait_for_timeout(300)
        print('grid cols', await pg.evaluate("getComputedStyle(document.getElementById('jobs-list')).gridTemplateColumns"))
        await pg.screenshot(path=os.path.join(OUT, 'jobs-grid.png'), full_page=False)
        await pg.reload(wait_until='load'); await pg.wait_for_timeout(400)
        print('grid remembered', await pg.evaluate("document.getElementById('jobs-list').classList.contains('is-grid')"))
        await pg.select_option('#job-industry-filter', 'Manufacturing'); await pg.wait_for_timeout(200)
        print('count after filter', await pg.text_content('[data-jobs-count]'))
        await pg.click('[data-view=list]')
        # 3 application flow
        await pg.goto(B + 'jobs/restaurant-manager.html', wait_until='load'); await pg.wait_for_timeout(500)
        print('form hidden before', await pg.evaluate("getComputedStyle(document.querySelector('[data-apply-panel]')).display"))
        await pg.click('[data-apply-open]'); await pg.wait_for_timeout(900)
        print('form shown after', await pg.evaluate("getComputedStyle(document.querySelector('[data-apply-panel]')).display"))
        await pg.fill('#apply-name', 'Browser Test'); await pg.fill('#apply-email', 'browser@example.com'); await pg.fill('#apply-phone', '+254 711 000000')
        await pg.set_input_files('#apply-cv', CV)
        print('file label', await pg.text_content('[data-cv-name]'))
        await pg.check('#apply-consent', force=True)
        await pg.screenshot(path=os.path.join(OUT, 'apply-form.png'), full_page=False)
        await pg.click('#apply-form [type=submit]'); await pg.wait_for_timeout(1500)
        print('success shown', await pg.evaluate("getComputedStyle(document.querySelector('#apply .w-form-done')).display"), await pg.text_content('#apply .success-text'))
        # 4 newsletter
        await pg.fill('#newsletter-email', 'news@example.com'); await pg.click('.newsletter-form button'); await pg.wait_for_timeout(1000)
        print('newsletter', await pg.text_content('.newsletter-status'))
        # 5 contact topic preselect
        await pg.goto(B + 'contact.html?topic=post-a-job', wait_until='load'); await pg.wait_for_timeout(400)
        print('contact topic', await pg.input_value('#Service'))
        print('page errors', errs)
        # 6 mobile menu centred
        m = await b.new_page(viewport={'width': 375, 'height': 812}, is_mobile=True, has_touch=True)
        await m.goto(B + 'index.html', wait_until='load'); await m.wait_for_timeout(500)
        await m.click('.navbar-menu-buttton'); await m.wait_for_timeout(700)
        await m.click('.navbar-dropdown-toggle'); await m.wait_for_timeout(700)
        await m.screenshot(path=os.path.join(OUT, 'mobile-menu.png'))
        await b.close()
asyncio.run(main())
