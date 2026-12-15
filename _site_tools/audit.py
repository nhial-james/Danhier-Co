"""Responsive audit: every page x every width. Writes audit_report.json and prints a summary.
Checks: page overflow, elements outside the viewport, clipped text, distorted images, small touch
targets (mobile), tiny text, over-long lines (desktop), uneven cards in the same grid row."""
import asyncio, glob, json, os, sys
from collections import defaultdict
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
from paths import SITE
PAGES = sorted(p.replace(os.sep, '/') for p in glob.glob('**/*.html', root_dir=SITE, recursive=True) if not p.replace(os.sep, '/').startswith('_site_tools/'))
WIDTHS = [int(w) for w in (sys.argv[1].split(',') if len(sys.argv) > 1 else '320,375,390,430,768,1024,1366,1440,1920'.split(','))]
BASE = os.environ.get('BASE', 'http://127.0.0.1:8770/')

JS = r"""() => {
  const vw = document.documentElement.clientWidth, out = {overflow: document.documentElement.scrollWidth - vw, issues: []};
  const skip = e => e.closest('.partners-track, .navbar-menu-wrapper, .w-nav-overlay, .hp-field, .sr-only, .skip-link, .w-dropdown-list, script, style, noscript, [aria-hidden="true"]');
  const visible = e => { const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const name = e => (e.tagName.toLowerCase() + '.' + (e.className && e.className.baseVal === undefined ? String(e.className).trim().split(/\s+/).slice(0, 2).join('.') : '')).slice(0, 48);
  const text = e => (e.innerText || e.alt || e.value || '').trim().replace(/\s+/g, ' ').slice(0, 40);
  for (const e of document.querySelectorAll('body *')) {
    if (skip(e) || !visible(e)) continue;
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    if (s.transform !== 'none' && e.closest('[style*="translate"]')) continue;
    if (r.right > vw + 1 || r.left < -1) out.issues.push(['offscreen', name(e), Math.round(r.left), Math.round(r.right), text(e)]);
    if (e.children.length === 0 && e.scrollWidth > e.clientWidth + 2 && s.overflowX === 'visible' && e.clientWidth > 0 && /\S/.test(e.textContent))
      out.issues.push(['text-clipped', name(e), e.clientWidth, e.scrollWidth, text(e)]);
    if (e.tagName === 'IMG' && e.naturalWidth && (s.objectFit === 'fill' || s.objectFit === '')) {
      const a = r.width / r.height, n = e.naturalWidth / e.naturalHeight;
      if (Math.abs(a - n) / n > 0.04) out.issues.push(['img-distorted', name(e), a.toFixed(2), n.toFixed(2), e.getAttribute('src')]);
    }
    if (vw < 768 && e.matches('a.button, button, input:not([type=hidden]):not([type=checkbox]), select, textarea, .navbar-menu-buttton, a.arrow-link, a.footer-link, a.contact-icon, .share-button, .navbar-link, .navbar-dropdown-toggle'))
      if (r.height < 40 || r.width < 40) out.issues.push(['small-target', name(e), Math.round(r.width), Math.round(r.height), text(e)]);
    if (e.children.length === 0 && /\S/.test(e.textContent) && parseFloat(s.fontSize) < 13.5 && !e.closest('.footer-bottom-component'))
      out.issues.push(['tiny-text', name(e), s.fontSize, '', text(e)]);
    if (vw >= 1024 && e.tagName === 'P' && r.width / parseFloat(s.fontSize) > 48 && e.innerText.length > 160)
      out.issues.push(['long-lines', name(e), Math.round(r.width / parseFloat(s.fontSize)) + 'em', '', text(e)]);
  }
  // uneven cards: grid children on the same row with very different heights
  for (const g of document.querySelectorAll('.home-services-component, .services-component, .blog-collection-list, .testimonial-component, .impact-grid, .values-component')) {
    if (!visible(g)) continue;
    const rows = {};
    for (const c of g.children) { if (!visible(c)) continue; const r = c.getBoundingClientRect(); (rows[Math.round(r.top)] = rows[Math.round(r.top)] || []).push(r.height); }
    for (const [t, hs] of Object.entries(rows)) if (hs.length > 1 && Math.max(...hs) - Math.min(...hs) > 8) out.issues.push(['uneven-cards', name(g), Math.round(Math.min(...hs)), Math.round(Math.max(...hs)), '']);
  }
  return out;
}"""

async def worker(b, w, queue, results):
    ctx = await b.new_context(viewport={'width': w, 'height': 900}, is_mobile=w < 768, has_touch=w < 1024, device_scale_factor=1)
    pg = await ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    while queue:
        path = queue.pop()
        errs.clear()
        for attempt in range(4):
            try:
                await pg.goto(BASE + path, wait_until='load'); break
            except Exception:
                await pg.wait_for_timeout(1500)
        h = await pg.evaluate('document.documentElement.scrollHeight')
        for y in range(0, h, 700):
            await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(60)
        await pg.wait_for_timeout(900)
        r = await pg.evaluate(JS)
        r['errors'] = list(errs)
        results[(w, path)] = r
    await ctx.close()

async def main():
    results = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        for w in WIDTHS:
            queue = list(PAGES)
            await asyncio.gather(*[worker(b, w, queue, results) for _ in range(3)])
            print('done width', w, flush=True)
        await b.close()
    json.dump({f'{w}|{p}': v for (w, p), v in results.items()}, open(os.path.join(HERE, 'audit_report.json'), 'w'), indent=0)
    # summary grouped by issue signature
    sig = defaultdict(set)
    for (w, p), v in results.items():
        if v['overflow'] > 0: sig[('page-overflow', '', str(v['overflow']))].add((w, p))
        for e in v['errors']: sig[('console', e[:80], '')].add((w, p))
        for kind, el, a, bb, t in v['issues']:
            sig[(kind, el, t)].add((w, p))
    for (kind, el, t), where in sorted(sig.items(), key=lambda x: (x[0][0], -len(x[1]))):
        ws = sorted({w for w, _ in where}); ps = sorted({p for _, p in where})
        print(f'{kind:13} {el:48} "{t}" widths={ws} pages={len(ps)} e.g. {ps[0]}')

asyncio.run(main())
