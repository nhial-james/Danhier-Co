import asyncio
from playwright.async_api import async_playwright
B = 'http://127.0.0.1:8770/'
DEVICES = ['iPhone SE', 'iPhone 13', 'iPad Mini', 'Galaxy S9+', None]
async def run(p, b, name):
    d = dict(p.devices[name]) if name else {'viewport': {'width': 1920, 'height': 1080}}
    d.pop('default_browser_type', None)
    ctx = await b.new_context(**d); pg = await ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    res = []
    vw = d['viewport']['width']
    await pg.goto(B + 'index.html', wait_until='load'); await pg.wait_for_timeout(600)
    mobile = vw < 992
    if mobile:
        await pg.tap('.navbar-menu-buttton'); await pg.wait_for_timeout(600)
        menu_open = await pg.evaluate("getComputedStyle(document.querySelector('.navbar-menu-wrapper')).display !== 'none' && document.querySelector('.navbar-menu-wrapper').getBoundingClientRect().height > 100")
        await pg.tap('.navbar-dropdown-toggle'); await pg.wait_for_timeout(600)
        sub = await pg.evaluate("[...document.querySelectorAll('.navbar-dropdown-links')].filter(a => { const r = a.getBoundingClientRect(); return r.height > 0; }).length")
        inside = await pg.evaluate("[...document.querySelectorAll('.navbar-dropdown-links, .navbar-button-wrapper a')].every(a => { const r = a.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth + 1; })")
        res.append(f'menu open={menu_open} submenu items={sub} all inside screen={inside}')
        await pg.tap('.navbar-menu-buttton'); await pg.wait_for_timeout(500)
    else:
        await pg.click('.navbar-dropdown-toggle'); await pg.wait_for_timeout(600)
        fits = await pg.evaluate("(() => { const l = document.querySelector('.navbar-dropdown-list'); return l.classList.contains('w--open') && l.getBoundingClientRect().bottom <= innerHeight; })()")
        res.append(f'dropdown open & fits={fits}')
        await pg.mouse.click(5, 600); await pg.wait_for_timeout(300)
    # FAQ accordion
    q = pg.locator('.faq-question').first
    await q.scroll_into_view_if_needed(); await (q.tap() if mobile else q.click()); await pg.wait_for_timeout(900)
    res.append('faq opens=' + str(await pg.evaluate("document.querySelector('.faq-answer').getBoundingClientRect().height > 10")))
    # home job search -> jobs page
    await pg.select_option('#job-industry-filter', 'Manufacturing')
    sb = pg.locator('#home-job-search [type=submit]'); await sb.scroll_into_view_if_needed()
    await (sb.tap() if mobile else sb.click()); await pg.wait_for_load_state('load'); await pg.wait_for_timeout(600)
    res.append(f'search -> {pg.url.split("/")[-1][:40]} shows ' + await pg.text_content('[data-jobs-count]'))
    g = pg.locator('[data-view=grid]'); await (g.tap() if mobile else g.click()); await pg.wait_for_timeout(300)
    res.append('grid=' + str(await pg.evaluate("document.getElementById('jobs-list').classList.contains('is-grid')")))
    l = pg.locator('[data-view=list]'); await (l.tap() if mobile else l.click())
    # job page apply
    await pg.goto(B + 'jobs/restaurant-manager.html', wait_until='load'); await pg.wait_for_timeout(500)
    a = pg.locator('[data-apply-open]'); await (a.tap() if mobile else a.click()); await pg.wait_for_timeout(1000)
    res.append('apply form shown=' + str(await pg.evaluate("getComputedStyle(document.getElementById('apply')).display !== 'none'")) +
               ' in view=' + str(await pg.evaluate("document.getElementById('apply-form').getBoundingClientRect().top < innerHeight")))
    # contact form validation
    await pg.goto(B + 'contact.html', wait_until='load'); await pg.wait_for_timeout(400)
    s = pg.locator('#contact-form [type=submit]'); await s.scroll_into_view_if_needed(); await (s.tap() if mobile else s.click()); await pg.wait_for_timeout(300)
    res.append('empty contact blocked=' + str(await pg.evaluate("getComputedStyle(document.getElementById('contact-form')).display !== 'none' && !document.getElementById('First-Name').checkValidity()")))
    res.append('errors=' + str(errs))
    await ctx.close()
    return f'{name or "Desktop 1920"} ({vw}px): ' + ' | '.join(res)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        for n in DEVICES: print(await run(p, b, n), flush=True)
        await b.close()
asyncio.run(main())
