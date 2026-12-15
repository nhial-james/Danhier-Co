# -*- coding: utf-8 -*-
"""Builds the Danhier & Co. Consultants website from the purchased Belgrade Webflow template
(adapted from the build originally written for Frank Management Consult).

The pristine template pages in ./template_original are used as the component library: every page is
produced by loading a template page and replacing its text, links, images and metadata in place, so
the template's classes, layout, Webflow interactions (data-w-id) and responsive behaviour are kept.

Run:  python build_site.py        (writes into the website folder; see paths.py)
"""
import copy, json, os, re, shutil, sys
from bs4 import BeautifulSoup, NavigableString, Tag
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content as C

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'template_original')
from paths import SITE as OUT, BRAND
TEMPLATE_CSS = open(os.path.join(SRC, 'css', 'belgrade.css'), encoding='utf-8').read()
WRITTEN = []          # (path, priority) for sitemap
OLD_SVC_ICON = '6516bd392311232aeedda3f5_person-light.svg'
ICON_SRC = os.path.join(HERE, 'icons_src')
SVC_ICONS = {**{k: v['icon'] for k, v in C.SERVICES.items()}, 'all': 'stack'}

def icon_src(name, p):
    return f'{p}images/icons/{name}.svg'

def set_icon(img, name, p):
    if img is not None:
        img['src'] = icon_src(name, p); img['alt'] = ''

def write_icons():
    out = os.path.join(OUT, 'images', 'icons'); os.makedirs(out, exist_ok=True)
    for f in os.listdir(ICON_SRC):
        raw = open(os.path.join(ICON_SRC, f), encoding='utf-8').read()
        open(os.path.join(out, f), 'w', encoding='utf-8', newline='\n').write(raw.replace('fill="currentColor"', 'fill="#ffffff"'))
        open(os.path.join(out, f[:-4] + '-ink.svg'), 'w', encoding='utf-8', newline='\n').write(raw.replace('fill="currentColor"', 'fill="#0B2D5B"'))

# ============================================================================ helpers
def load(rel):
    with open(os.path.join(SRC, rel), encoding='utf-8', errors='replace') as f:
        return BeautifulSoup(f.read(), 'html.parser')

def frag(html):
    return list(BeautifulSoup(html, 'html.parser').contents)

def set_html(el, html):
    el.clear()
    for n in frag(html):
        el.append(n)

def heading(el, plain, em=None, br=False):
    """Template headings are 'Plain text <em>emphasis</em>'."""
    el.clear()
    el.append(NavigableString(plain + (' ' if em and not br else '')))
    if em:
        if br:
            el.append(BeautifulSoup('<br/>', 'html.parser').contents[0])
        t = BeautifulSoup('<em></em>', 'html.parser').em
        t.string = em
        el.append(t)

def one(soup, sel):
    r = soup.select(sel)
    assert len(r) >= 1, f'selector not found: {sel}'
    return r[0]

def generic_wnode(id_):
    """True when the CSS for a #w-node id is only an auto placement (safe to drop on clones)."""
    rules = re.findall(r'#' + re.escape(id_) + r'\s*\{([^}]*)\}', TEMPLATE_CSS)
    return all(re.fullmatch(r'\s*grid-area:\s*span 1 / span 1 / span 1 / span 1;?\s*', r) or
               re.fullmatch(r'\s*(justify-self|align-self):\s*\w+;?\s*', r) for r in rules)

def clone(tag):
    c = copy.copy(tag)
    for el in [c] + c.find_all(True):
        i = el.get('id', '')
        if i.startswith('w-node-') and generic_wnode(i):
            del el['id']
    return c

def ensure_count(items, n):
    """Clone the last template item until there are n items; remove extras."""
    items = list(items)
    while len(items) < n:
        c = clone(items[-1]); items[-1].insert_after(c); items.append(c)
    for extra in items[n:]:
        extra.decompose()
    return items[:n]

def img_attrs(slug, w):
    from PIL import Image
    variants = [v for v in (500, 800, 1080) if os.path.exists(os.path.join(OUT, 'images', f'{slug}-p-{v}.webp'))]
    return variants

def swap_img(img, slug, alt, p):
    from PIL import Image
    full = os.path.join(OUT, 'images', f'{slug}.webp')
    w, h = Image.open(full).size
    img['src'] = f'{p}images/{slug}.webp'
    variants = [v for v in (500, 800, 1080) if os.path.exists(os.path.join(OUT, 'images', f'{slug}-p-{v}.webp'))]
    if variants and img.get('sizes'):
        img['srcset'] = ', '.join([f'{p}images/{slug}-p-{v}.webp {v}w' for v in variants] + [f'{p}images/{slug}.webp {w}w'])
    elif img.has_attr('srcset'):
        del img['srcset']
    img['alt'] = alt
    # intrinsic size lets the browser reserve space before the photo loads (no layout shift);
    # the stylesheet sets img { height: auto } so these attributes never override the template's sizing
    img['width'] = str(w); img['height'] = str(h)
    img['style'] = f'aspect-ratio: {w} / {h}'   # used only when the template's own height rule has nothing to resolve against

def unlightbox(a):
    """Template video lightboxes -> static image (no company video exists)."""
    a.name = 'div'
    for k in ('href',):
        if a.has_attr(k): del a[k]
    a['class'] = [c for c in a.get('class', []) if c not in ('w-lightbox', 'w-inline-block')]
    for o in a.select('.lightbox-overlay, script.w-json'):
        o.decompose()

def fix_inline_colours(soup):
    for el in soup.find_all(style=True):
        el['style'] = el['style'].replace('rgba(25,46,64', 'rgba(11,45,91').replace('rgba(25, 46, 64', 'rgba(11, 45, 91')

# ============================================================================ shared chrome
def svc_url(slug, p): return f'{p}services/{slug}.html'
def post_url(slug, p): return f'{p}insights/{slug}.html'

def build_navbar(soup, p, current):
    nav = one(soup, '.navbar')
    logo_a = one(nav, '.navbar-logo-link')
    logo_a['href'] = f'{p}index.html'
    logo_a['aria-label'] = f'{C.SHORT} home'
    for k in ('aria-current',):
        if logo_a.has_attr(k): del logo_a[k]
    logo_a['class'] = [c for c in logo_a['class'] if c != 'w--current']
    img = logo_a.img
    img['src'] = f'{p}images/danhier-logo-header.svg'; img['alt'] = C.COMPANY
    img['width'] = '960'; img['height'] = '190'; img['loading'] = 'eager'
    menu = one(nav, '.navbar-menu')
    links = menu.find_all('a', class_='navbar-link', recursive=False)
    about, blog = links[0], links[-1]
    about['href'] = f'{p}about.html'; about.string = 'About us'
    # services dropdown
    dd = one(menu, '.navbar-dropdown-link')
    dd['data-hover'] = 'false'   # open on click (and on hover via CSS); a click no longer closes a hover-opened menu
    toggle_label = dd.select_one('.navbar-dropdown-toggle > div')
    toggle_label.string = 'Services'
    dd.select_one('.dropdown-icon')['alt'] = ''
    dd.select_one('.dropdown-icon')['src'] = f'{p}images/65169717c741cfd8c5ca5391_chevron-down.svg'
    items = ensure_count(dd.select('a.navbar-dropdown-links'), len(C.SERVICES) + 1)
    overview = items.pop()
    overview['href'] = f'{p}services.html'
    overview.select_one('.text-weight-medium').string = 'All services'
    overview.select_one('p').string = 'An overview of everything we offer'
    set_icon(overview.img, SVC_ICONS['all'], p)
    if current == 'services.html':
        overview['class'] = overview['class'] + ['w--current']; overview['aria-current'] = 'page'
    for a, (slug, s) in zip(items, C.SERVICES.items()):
        a['href'] = svc_url(slug, p)
        a.select_one('.text-weight-medium').string = s['name']
        a.select_one('p').string = s['menu_desc']
        set_icon(a.img, SVC_ICONS[slug], p)
        if current == f'services/{slug}.html':
            a['class'] = a['class'] + ['w--current']; a['aria-current'] = 'page'
    blog['href'] = f'{p}who-we-serve.html'; blog.string = 'Who We Serve'
    pk = copy.copy(blog); pk['href'] = f'{p}packages.html'; pk.string = 'Packages'
    blog.insert_after(pk)
    ct = copy.copy(blog); ct['href'] = f'{p}contact.html'; ct.string = 'Contact'
    pk.insert_after(ct)
    for a, page in ((about, 'about.html'), (blog, 'who-we-serve.html'), (pk, 'packages.html'), (ct, 'contact.html')):
        if current == page or (page == 'who-we-serve.html' and current.startswith('who-we-serve/')) or (page == 'packages.html' and current.startswith('packages/')):
            a['class'] = a['class'] + ['w--current']; a['aria-current'] = 'page'
    btns = nav.select('.navbar-button-wrapper a')
    btns[0]['href'] = f'https://wa.me/{C.WHATSAPP}'; btns[0].string = 'WhatsApp'
    btns[0]['data-wa-link'] = ''; btns[0]['aria-label'] = f'Chat with {C.SHORT} on WhatsApp'
    btns[1]['href'] = f'{p}contact.html'; btns[1].string = 'Enquire'
    mb = nav.select_one('.navbar-menu-buttton')
    if mb is not None:
        mb['aria-label'] = 'Open menu'

def build_footer(soup, p):
    ft = soup.select_one('.footer')
    if ft is None:
        return
    a = one(ft, '.footer-logo-link'); a['href'] = f'{p}index.html'; a['aria-label'] = f'{C.SHORT} home'
    a.img['src'] = f'{p}images/danhier-logo-header.svg'; a.img['alt'] = C.COMPANY
    a.img['width'] = '960'; a.img['height'] = '190'
    wrap = one(ft, '.footer-logo-wrapper')
    addr = BeautifulSoup(
        '<address class="text-size-small footer-address">' + '<br/>'.join(C.ADDRESS_LINES) +
        '</address>', 'html.parser').address
    wrap.append(addr)
    lists = ft.select('.footer-link-list')
    # column 1: company links
    lists[0].select_one('.text-weight-medium').string = 'Company'
    links = ensure_count(lists[0].find_all('a', class_='footer-link'), 6)
    for el, (href, label) in zip(links, [('about.html', 'About us'), ('services.html', 'Our services'),
                                         ('who-we-serve.html', 'Who we serve'), ('packages.html', 'Packages'),
                                         ('contact.html', 'Contact'), ('privacy-policy.html', 'Privacy & data protection')]):
        el['href'] = href if href.startswith('http') else p + href
        el.string = label
        if el.has_attr('target'): del el['target']
    # column 2: contact & social (only LinkedIn is published on the current site)
    social = copy.copy(lists[1]); lists[1].insert_after(social)
    for lst, title, data in ((lists[1], 'Contact', [(f'mailto:{C.EMAIL}', C.EMAIL, False), (f'tel:{C.PHONE_1[1]}', C.PHONE_1[0], False),
                                                   (f'https://wa.me/{C.WHATSAPP}', 'WhatsApp', True)]),
                             (social, 'Follow us', [(C.LINKEDIN, 'LinkedIn', True)])):
        lst.select_one('.text-weight-medium').string = title
        links = ensure_count(lst.find_all('a', class_='footer-link'), len(data))
        for el, (href, label, ext) in zip(links, data):
            el['href'] = href; el.string = label
            if ext: el['target'] = '_blank'; el['rel'] = 'noopener'
            elif el.has_attr('target'): del el['target']
    one(ft, '.footer-menu-wrapper')['class'] = one(ft, '.footer-menu-wrapper')['class'] + ['is-three']
    bottom = one(ft, '.footer-bottom-component .text-size-small')
    bottom.string = f'© {C.YEAR} {C.COMPANY}. All rights reserved.'
    legal = ft.select('.footer-legal-list a')
    legal[0]['href'] = f'{p}privacy-policy.html'; legal[0].string = 'Privacy & Data Protection'
    legal[1]['href'] = f'{p}terms-of-service.html'; legal[1].string = 'Terms of Service'

def build_cta(soup, p, h2='Tell Us What You Are Working On', text='Talk to us about your project. Everything you share is treated as confidential.', newsletter=False, source=''):
    cta = soup.select_one('.section-cta')
    if cta is None:
        return
    heading(one(cta, 'h2'), h2)
    one(cta, '.cta-content p').string = text
    a = one(cta, '.cta-content a'); a['href'] = f'{p}contact.html'; a.string = 'Get in touch'
    if newsletter:
        a['class'] = a['class'] + ['is-secondary']
        form = f'''<div class="margin-top margin-medium newsletter-block">
<div class="newsletter-title text-color-white"><img src="{icon_src('bell-ringing', p)}" alt="" class="newsletter-icon"/>Get new job alerts by email</div>
<form class="newsletter-form" data-endpoint="{p}api/subscribe.php" data-newsletter novalidate>
<label for="newsletter-email" class="sr-only">Email address</label>
<input id="newsletter-email" type="email" name="email" required autocomplete="email" maxlength="254" placeholder="Your email address" class="form-input w-input newsletter-input"/>
<input type="hidden" name="source" value="{source}"/>
<div class="hp-field" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"/></label></div>
<button type="submit" class="button is-white w-button">Subscribe</button>
</form>
<p class="newsletter-status text-size-small text-color-white" role="status" aria-live="polite">Job alerts, career tips and company news. You can unsubscribe at any time.</p>
</div>'''
        one(cta, '.cta-content p').parent.insert_after(BeautifulSoup(form, 'html.parser').div)
    swap_img(one(cta, 'img.cta-image'), 'dc-cta', '', p)
    one(cta, 'img.cta-image')['alt'] = ''

def industries_strip(soup):
    sec = soup.select_one('.section-logos')
    if sec is None:
        return
    if partners_strip(soup, sec):
        return
    lst = one(sec, '.logo-list')
    lst['aria-label'] = 'Sectors we serve'
    lst['role'] = 'list'
    for item, name in zip(sec.select('.logo-item'), C.SEGMENTS_STRIP):
        item['role'] = 'listitem'
        set_html(item, f'<div class="text-size-medium text-weight-medium industry-name">{name}</div>')

def badge_author(item, p, name, role):
    img = item.select_one('img.testimonial-image')
    img['src'] = f'{p}images/danhier-badge-square.png'; img['alt'] = ''
    img['class'] = img['class'] + ['is-brand-badge']
    ps = item.select('.testimonial-author-content p')
    ps[0].string = name; ps[1].string = role

# ============================================================================ head / SEO
def org_jsonld():
    return {
        "@context": "https://schema.org",
        "@type": ["Organization", "ProfessionalService", "LocalBusiness"],
        "@id": C.SITE_URL + "/#organization",
        "name": C.COMPANY,
        "alternateName": [C.SHORT],
        "slogan": C.TAGLINE,
        "foundingDate": C.FOUNDED,
        "url": C.SITE_URL + "/",
        "logo": C.SITE_URL + "/android-chrome-512x512.png",
        "image": C.SITE_URL + "/images/og/og-default.jpg",
        "email": C.EMAIL,
        "telephone": C.PHONE_1[1],
        "address": {"@type": "PostalAddress", "streetAddress": C.ADDRESS_LINES[0], "addressLocality": "Juba", "addressCountry": "SS"},
        "areaServed": [{"@type": "Country", "name": "South Sudan"}, {"@type": "Country", "name": "Kenya"}],
        "sameAs": [C.LINKEDIN],
        "knowsAbout": [s['name'] for s in C.SERVICES.values()],
    }

def breadcrumbs(trail):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": C.SITE_URL + '/' + (u if u != 'index.html' else '')}
        for i, (n, u) in enumerate(trail)]}

def faq_jsonld(qas):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in qas]}

def set_head(soup, path, title, desc, og='og-default.jpg', og_type='website', jsonld=(), p='', robots=None, extra_head=''):
    head = soup.head
    for el in head.find_all(['title']):
        el.decompose()
    for el in head.find_all('meta'):
        if el.get('name') in ('description', 'twitter:card', 'twitter:title', 'twitter:description', 'twitter:image', 'robots', 'theme-color') \
           or (el.get('property') or '').startswith('og:'):
            el.decompose()
    for el in head.find_all('link'):
        if any(r in (el.get('rel') or []) for r in ('shortcut', 'icon', 'apple-touch-icon', 'canonical', 'manifest', 'mask-icon')):
            el.decompose()
    url = C.SITE_URL + '/' + ('' if path == 'index.html' else path)
    og_url = f'{C.SITE_URL}/images/og/{og}'
    esc = lambda s: s.replace('&', '&amp;').replace('"', '&quot;')
    tags = f'''<title>{title}</title>
<meta name="description" content="{esc(desc)}"/>
{f'<meta name="robots" content="{robots}"/>' if robots else ''}
<link rel="canonical" href="{url}"/>
<meta property="og:site_name" content="{C.COMPANY}"/>
<meta property="og:type" content="{og_type}"/>
<meta property="og:title" content="{esc(title)}"/>
<meta property="og:description" content="{esc(desc)}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{og_url}"/>
<meta property="og:image:width" content="1200"/>
<meta property="og:image:height" content="630"/>
<meta property="og:locale" content="en_GB"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:title" content="{esc(title)}"/>
<meta name="twitter:description" content="{esc(desc)}"/>
<meta name="twitter:image" content="{og_url}"/>
<link rel="icon" href="{p}favicon.ico" sizes="any"/>
<link rel="icon" type="image/svg+xml" href="{p}favicon.svg"/>
<link rel="icon" type="image/png" sizes="32x32" href="{p}favicon-32x32.png"/>
<link rel="apple-touch-icon" sizes="180x180" href="{p}apple-touch-icon.png"/>
<link rel="manifest" href="{p}site.webmanifest"/>
<link rel="mask-icon" href="{p}safari-pinned-tab.svg" color="#0B2D5B"/>
<meta name="theme-color" content="#0B2D5B"/>
<link rel="preload" href="{p}fonts/65169ad5797619e3db8077e7_Author-Regular.ttf" as="font" type="font/ttf" crossorigin/>
{extra_head}'''
    for ld in jsonld:
        tags += '\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    vp = head.find('meta', attrs={'name': 'viewport'})
    for n in reversed(frag(tags)):
        vp.insert_after(n)
    soup.html['lang'] = 'en-GB'
    # remove the template's comment-only style block note
    for c in head.find_all(string=lambda t: isinstance(t, NavigableString) and 'Please keep this css' in t):
        c.extract()

def finish(soup, path, priority='0.6', scripts=True):
    p = '../' * path.count('/')
    fix_inline_colours(soup)
    for im in soup.find_all('img'):
        if (im.get('alt') or '').strip() in ('Icon', 'Image', 'dropdown arrow', 'Testimonial Image'):
            im['alt'] = ''
    body = soup.body
    nav = soup.select_one('.navbar')
    if nav is not None and soup.find(id='main-content') is None:
        target = nav.find_next_sibling()
        if target is not None:
            target['id'] = target.get('id') or 'main-content'
            skip_to = target['id']
            body.insert(0, BeautifulSoup(f'<a class="skip-link" href="#{skip_to}">Skip to main content</a>', 'html.parser').a)
    if scripts:
        body.append(BeautifulSoup(site_extras(p), 'html.parser'))
        body.append(BeautifulSoup(f'<script src="{p}js/fmc.js" defer></script>', 'html.parser').script)
    html = str(soup)
    html = html.replace('�', '')  # stray broken characters from the template export
    assert 'Belgrade' not in html and 'belgrade.com' not in html.lower().replace('belgrade.css', ''), f'Belgrade text left in {path}'
    for bad in ('Frank', 'frank-mgt', 'fmc-', 'Nairobi recruitment'):
        assert bad not in html.replace('js/fmc.js', ''), f'{bad!r} left in {path}'
    assert 'Lorem' not in html and 'lorem' not in html.replace('loremIpsum-logo', ''), f'lorem left in {path}'
    out = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)
    WRITTEN.append((path, priority))
    print('wrote', path)

WA_ICON = '<svg width="26" height="26" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2s.2-1.1.1-1.2l-.4-.2z"/></svg>'

def site_extras(p):
    """Sticky mobile CTA bar (WhatsApp / Call / Enquire), desktop WhatsApp button and cookie notice."""
    return (f'<a class="wa-float" href="https://wa.me/{C.WHATSAPP}" data-wa-link aria-label="Chat on WhatsApp">{WA_ICON}</a>'
            f'<nav class="cta-bar" aria-label="Quick contact"><a href="https://wa.me/{C.WHATSAPP}" data-wa-link>WhatsApp</a>'
            f'<a href="tel:{C.PHONE_1[1]}">Call</a><a href="{p}contact.html">Enquire</a></nav>'
            f'<div class="cookie-notice" id="cookie-notice" role="dialog" aria-label="Cookie notice" hidden>'
            f'<p class="text-size-small">We use essential cookies to run this site. With your permission we also use analytics to understand how it is used. '
            f'<a href="{p}privacy-policy.html">Privacy notice</a></p><div class="button-row">'
            f'<button type="button" class="button is-small w-button" data-consent="yes">Accept analytics</button>'
            f'<button type="button" class="button is-secondary is-small w-button" data-consent="no">Essential only</button></div></div>')

def page(template, path):
    soup = load(template)
    p = '../' * path.count('/')
    build_navbar(soup, p, path)
    build_footer(soup, p)
    return soup, p

def faq_fill(soup, qas):
    items = soup.select('.faq-accordion')
    assert len(items) == len(qas), (len(items), len(qas))
    for it, (q, a) in zip(items, qas):
        it.select_one('.faq-question .heading-style-h5').string = q
        set_html(it.select_one('.faq-answer p'), a)
        it.select_one('.faq-question img')['alt'] = ''

def blog_card(card, post, p, with_summary=True):
    for a in card.find_all('a'):
        a['href'] = post_url(post['slug'], p)
    img = card.find('img', class_=re.compile('blog(-featured)?-image'))
    swap_img(img, post['img'], post['alt'], p)
    card.find('h3').string = post['title']
    para = card.find_all('p') or card.select('.text-size-regular')
    if para:
        para[0].string = post['summary']
    for a in card.select('a.blog-image-wrapper, a.blog-featured-image-wrapper'):
        a['aria-label'] = post['title']
    for a in card.select('a.arrow-link'):
        a['aria-label'] = 'Read more: ' + post['title']

# ============================================================================ pages
HOME_FAQ = [
    ("Do you give medical advice?",
     "No. Our clinical background informs how we design workflows and records systems. We do not provide clinical or medical advice; clinical decisions stay with qualified health professionals."),
    ("Who makes the final decision on an insurance claim?",
     "The insurer. Our vetting reviews claim information against criteria agreed with the insurer. Final claim decisions always stay with the insurer."),
    ("Will you write my assignment or thesis?",
     "No. Academic support means editing, guidance and tutoring. We never write assessed work."),
    ("Can you guarantee a visa, scholarship or credential outcome?",
     "No. Outcomes rest with embassies, institutions and other authorities. Requirements and fees change, so we confirm current rules before we quote."),
    ("Do you work in South Sudan and Kenya?",
     f"Yes. {C.DELIVERY_NOTE} Each service page shows where it is delivered."),
]

def build_home():
    soup, p = page('index.html', 'index.html')
    set_head(soup, 'index.html',
             'Danhier & Co. Consultants | Health-IT, Insurance, Digital & Policy Consultancy in Juba',
             'Juba-based consultancy serving South Sudan and Kenya: health records and claims workflows, insurance vetting, digital builds, career development, proposals and policy research.',
             jsonld=[org_jsonld(), {"@context": "https://schema.org", "@type": "WebSite", "@id": C.SITE_URL + "/#website",
                                    "url": C.SITE_URL + "/", "name": C.COMPANY, "publisher": {"@id": C.SITE_URL + "/#organization"}},
                     faq_jsonld(HOME_FAQ)])
    hdr = one(soup, '.section-home-header')
    heading(one(hdr, 'h1'), 'Practical Expertise Where', 'Health, Technology & Policy Meet')
    one(hdr, 'p').string = ('We help clinics, insurers, NGOs, schools and growing businesses build systems that work: records and claims workflows, '
                            'digital tools, careers support, proposals and policy research. Based in Juba, serving South Sudan and Kenya.')
    b = hdr.select('a.button')
    b[0]['href'] = 'contact.html'; b[0].string = 'Start an enquiry'
    b[1]['href'] = 'services.html'; b[1].string = 'Explore services'
    swap_img(one(hdr, 'img.home-header-image'), 'dc-hero', 'Consultants meeting with a client team in an office', p)
    one(hdr, 'img.home-header-image')['loading'] = 'eager'
    industries_strip(soup)
    home_impact(soup, p)
    info = one(soup, '.section-home-info')
    heading(one(info, 'h2'), 'Built for Real Clinics,', 'Real Teams')
    paras = info.select('p.text-size-medium')
    paras[0].string = C.PROMISE + ' Our clinical background shapes how we design workflows, forms and records. We do not provide clinical or medical advice.'
    for el, t in zip(paras[1:], ['Health records and claims workflows', 'Insurance vetting against agreed criteria', 'Digital, careers, proposals and policy']):
        el.string = t
    for i in info.select('img.icon-1x1-xsmall'): i['alt'] = ''
    swap_img(one(info, 'img.image'), 'dc-home-info', 'Health worker using a tablet in a clinic', p)
    # services: 6 lead cards (S9, S10, S6, S5, S2, S1)
    svc = one(soup, '.section-home-services')
    heading(one(svc, 'h2'), 'Services That Solve', 'Everyday Problems')
    cards = ensure_count(svc.select('.home-services-item'), 6)
    lead = list(C.SERVICES.items())[:6]
    for card, (slug, s_) in zip(cards, lead):
        set_icon(card.select_one('img.icon-1x1-medium'), s_['icon'], p)
        card.find('h3').string = s_['name']
        card.select('p')[0].string = s_['card']
        a = card.select_one('a.arrow-link'); a['href'] = svc_url(slug, p); a['aria-label'] = 'Read more about ' + s_['name']
        for i in card.find_all('img'): i['alt'] = ''
    home_latest_packages(soup, svc, p)
    home_bridge(soup, p, svc)
    story = one(soup, '.section-home-story')
    heading(one(story, 'h2'), 'Clear Steps,', 'No Surprises')
    set_html(one(story, 'p.text-size-medium'),
             'Every engagement starts with understanding the problem and agreeing scope, timeline and fee in writing. '
             'We check in regularly, deliver practical outputs you can use straight away, and hand over documentation and training so your team can carry the work forward.'
             '<br/><br/>Confidentiality is built in from the first conversation.')
    one(story, 'a.button')['href'] = 'contact.html'
    lb = one(story, 'a.lightbox'); unlightbox(lb)
    swap_img(one(story, 'img.lightbox-image'), 'dc-home-story', 'Consultant advising a client at a meeting', p)
    # testimonials -> our promise and our commitments (no client testimonials yet: [TESTIMONIAL] once permission is given)
    items = soup.select('.section-home-testimonial .testimonial-item')
    for it, (h, body_) in zip(items, [
        ('Our promise', C.PROMISE),
        ('Our commitment', 'Plain English, honest scoping and confidentiality in every engagement. We say what we can and cannot do, and where outcomes rest with others.')]):
        it.select_one('.heading-style-h3').string = h
        it.select_one('.testimonial-content > .margin-bottom > div').string = body_
        badge_author(it, p, C.COMPANY, 'Juba, South Sudan')
    why = one(soup, '.section-home-why')
    heading(one(why, 'h2'), 'Why work', 'with us?')
    one(why, 'p.text-size-medium').string = 'We combine clinical, technical and policy understanding in one small, practical team.'
    for it, (t, d) in zip(why.select('.why-item'), [
        ('Both sides of the table', 'We understand clinical work and technology, so we can translate between the two.'),
        ('Practical, not theoretical', 'Outputs you can use straight away, designed for real connections and real workloads.'),
        ('Confidential by design', 'Secure handling of files and data, with agreed access and retention.'),
        ('Honest about limits', 'Clear about what we do, and where decisions rest with insurers, authorities or institutions.')]):
        it.select_one('.heading-style-h4-2').string = t
        it.find('p').string = d
    swap_img(one(why, 'img.image'), 'dc-home-why', 'Small team working together at a whiteboard', p)
    blog = one(soup, '.section-home-blog')
    heading(one(blog, 'h2'), 'Who We', 'Serve')
    for a in blog.select('a.button'): a['href'] = 'who-we-serve.html'; a.string = 'All sectors'
    for card, seg in zip(blog.select('.blog-item'), C.SEGMENTS[:3]):
        segment_card(card, seg, p)
    faq = one(soup, '.section-home-faq')
    heading(one(faq, 'h2'), 'Good to', 'know')
    one(faq, '.faq-content p, p.text-size-medium').string = 'Straight answers about how we work. Can’t find what you need? Get in touch.'
    a = one(faq, 'a.button'); a['href'] = 'contact.html'; a.string = 'Contact us'
    faq_fill(soup, HOME_FAQ)
    build_cta(soup, p)
    finish(soup, 'index.html', '1.0')

def build_about():
    soup, p = page('about.html', 'about.html')
    set_head(soup, 'about.html', 'About Us | Danhier & Co. Consultants, Juba',
             'Danhier & Co. Consultants is a Juba-based consultancy, established in 2023, combining policy, careers and compliance with digital, health-IT and insurance expertise for South Sudan and Kenya.',
             jsonld=[org_jsonld(), breadcrumbs([('Home', 'index.html'), ('About us', 'about.html')])])
    hdr = one(soup, '.section-about-header')
    heading(one(hdr, 'h1'), 'A Practical Consultancy', 'for Health, Technology & Policy')
    txt = hdr.find(string=lambda t: t and 'Lorem ipsum' in t)
    txt.replace_with(NavigableString(
        'Danhier & Co. Consultants was established in Juba, South Sudan in 2023 and also serves clients in Kenya. We combine policy, careers and compliance work '
        'with digital, health-IT and insurance expertise, for healthcare providers, insurers, education institutions, NGOs and SMEs.'))
    b = hdr.select('a.button'); b[0]['href'] = 'contact.html'; b[0].string = 'Get in touch'
    b[1]['href'] = 'services.html'; b[1].string = 'Our services'
    unlightbox(one(hdr, 'a.lightbox'))
    swap_img(one(hdr, 'img.lightbox-image'), 'dc-about-team', 'Professional team working together in an office', p)
    one(hdr, 'img.lightbox-image')['loading'] = 'eager'
    ap = one(soup, '.section-about-approach')
    heading(one(ap, 'h2'), 'How We Work –', 'Your Problem First')
    t = ap.find(string=lambda t: t and 'Lorem ipsum' in t)
    t.replace_with(NavigableString('We start by understanding how your work actually happens, agree scope in writing, and deliver practical outputs that your team can keep using after we leave.'))
    for it, (h, d, ic) in zip(ap.select('.approach-item'), [
        ('Clinical and technical', 'We understand both care delivery and technology, and translate between them.', 'link'),
        ('Plain English', 'Clear writing and honest scoping, without jargon or hype.', 'file-text'),
        ('Confidential by design', 'Secure handling of files and data in every engagement.', 'check-circle'),
        ('South Sudan and Kenya', 'Based in Juba, serving clients in both countries.', 'globe-hemisphere-east')]):
        it.find('h3').string = h
        it.find(string=lambda t: t and 'Lorem' in t).replace_with(NavigableString(d))
        set_icon(it.find('img'), ic, p)
    swap_img(one(ap, 'img.image'), 'dc-about-consultants', 'Consultants reviewing documents around a meeting table', p)
    tr = one(soup, '.section-about-trust')
    heading(one(tr, 'h2'), 'Our', 'Team')
    tr.find(string=lambda t: t and 'Enim in magna' in t).replace_with(NavigableString(
        '[TEAM NAME], [TITLE]: [SHORT BIO, including relevant clinical, technical or policy background and [YEARS] of experience]. '
        'Add one short paragraph per team member, using only verified credentials.'))
    q = tr.find(string=lambda t: t and 'consetetur sadipscing' in t)
    q.replace_with(NavigableString('“' + C.PROMISE + '”'))
    badge_author(one(tr, '.testimonial-item'), p, C.COMPANY, 'Our promise')
    swap_img(one(tr, 'img.image'), 'dc-about-leadership', 'Confident professional in a modern office', p)
    va = one(soup, '.section-about-values')
    heading(one(va, 'h2'), 'What We Stand For')
    va.find(string=lambda t: t and 'Lorem ipsum' in t).replace_with(NavigableString(
        'These principles guide every engagement, from the first conversation to handover.'))
    values = [('Practical', 'Solutions that work in real settings, on real connections, with real workloads.'),
              ('Credible', 'We only claim what we can stand behind, and we are clear about where outcomes rest with others.'),
              ('Confidential', 'Client, patient and claims information is protected and shared only as agreed.'),
              ('Clear', 'Plain English in our writing, our scoping and our pricing.'),
              ('Respectful', 'We listen to the people who will use what we build.'),
              ('Responsible', 'No clinical advice, no writing of assessed work, and human decisions on what matters.')]
    items = ensure_count(va.select('.values-item'), len(values))
    for it, (h, d) in zip(items, values):
        it.select_one('.values-title-wrapper .heading-style-h3').string = h
        it.select_one('.approach-content-wrapper p').string = d
    build_cta(soup, p)
    finish(soup, 'about.html', '0.8')

def build_services():
    soup, p = page('services.html', 'services.html')
    set_head(soup, 'services.html', 'Our Services | Health-IT, Insurance Vetting, Digital, Careers & Policy | Danhier & Co.',
             'Eleven service lines from Danhier & Co.: insurance vetting, the Health–IT Bridge, digital build, career development, proposals, policy research and more, in South Sudan and Kenya.',
             og='og-services.jpg', jsonld=[breadcrumbs([('Home', 'index.html'), ('Services', 'services.html')]),
                 {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
                     {"@type": "ListItem", "position": i + 1, "name": s_['name'], "url": f"{C.SITE_URL}/services/{k}.html"} for i, (k, s_) in enumerate(C.SERVICES.items())]}])
    hdr = one(soup, '.section-services-header')
    heading(one(hdr, 'h1'), 'Our Services')
    hdr.find(string=lambda t: t and 'Lorem' in t).replace_with(NavigableString(
        'Eleven service lines across health-IT, insurance, digital, careers, organisational development and policy, delivered from Juba to clients in South Sudan and Kenya.'))
    items = ensure_count(soup.select('.section-services-list .services-item'), len(C.SERVICES))
    for it, (slug, s_) in zip(items, C.SERVICES.items()):
        set_icon(it.select_one('img.icon-1x1-medium'), s_['icon'], p)
        it.find('h2').string = s_['name']
        t = it.find(string=lambda t: t and 'Lorem' in t)
        if t: t.replace_with(NavigableString(s_['list_desc']))
        a = it.select_one('a.arrow-link'); a['href'] = svc_url(slug, p); a['aria-label'] = 'Read more about ' + s_['name']
        for i in it.find_all('img'): i['alt'] = ''
    industries_strip(soup)
    tests = soup.select('.section-services-testimonial .testimonial-item')
    for it, (h, body_, role) in zip(tests, [
        ('For organisations', 'Clinics, insurers, NGOs, schools, government bodies and businesses: workflows, systems, proposals, research and digital presence.', 'Organisations'),
        ('For individuals', 'Students, professionals and expats: CVs, LinkedIn, interview preparation, academic guidance and visa or credential paperwork.', 'Individuals')]):
        it.select_one('.heading-style-h3').string = h
        it.select_one('.testimonial-content > .margin-bottom > div').string = body_
        badge_author(it, p, C.SHORT, role)
    build_cta(soup, p)
    finish(soup, 'services.html', '0.9')

def build_service(slug):
    s_ = C.SERVICES[slug]
    path = f'services/{slug}.html'
    soup, p = page('service/talent-acquisition.html', path)
    set_head(soup, path, f"{s_['title']} | {C.SHORT}", s_['meta'], og='og-services.jpg', p=p, jsonld=[
        breadcrumbs([('Home', 'index.html'), ('Services', 'services.html'), (s_['name'], path)]),
        {"@context": "https://schema.org", "@type": "Service", "name": s_['name'], "serviceType": s_['name'],
         "description": s_['meta'], "provider": {"@id": C.SITE_URL + "/#organization"},
         "areaServed": [{"@type": "Country", "name": "South Sudan"}, {"@type": "Country", "name": "Kenya"}], "url": f"{C.SITE_URL}/{path}"}])
    body = s_['body'] + f'<br/><br/><strong>Where we deliver:</strong> South Sudan: {s_["where"][0]} · Kenya: {s_["where"][1]}'
    fill_service_layout(soup, p, s_['name'], s_['header'], s_['h2'], body, s_['points'], s_['img'],
                        [(C.SERVICES[m]['name'], C.SERVICES[m]['card'], svc_url(m, p), 'Read more') for m in s_['more']],
                        button=('Enquire about this service', 'contact.html', False),
                        icons=(s_['icon'], [C.SERVICES[m]['icon'] for m in s_['more']]))
    build_cta(soup, p)
    finish(soup, path, '0.8')

def fill_service_layout(soup, p, h1, header_p, h2, body, points, imgs, more, button=('Get in touch', 'contact.html', False), icons=None):
    hdr = one(soup, '.section-services-header')
    if icons:
        set_icon(hdr.select_one('img.icon-1x1-medium'), icons[0], p)
        for img, ic in zip(soup.select('.section-service-more img.icon-1x1-medium'), icons[1]):
            set_icon(img, ic, p)
    heading(one(hdr, 'h1'), h1)
    one(hdr, 'p').string = header_p
    for i in hdr.find_all('img'): i['alt'] = ''
    what = one(soup, '.section-service-what')
    heading(one(what, 'h2'), h2[0], h2[1])
    para = what.find(string=lambda t: t and 'Welcome to our' in t).parent
    set_html(para, body)
    a = one(what, 'a.button'); a.string = button[0]
    a['href'] = button[1] if button[1].startswith('http') else p + button[1]
    if button[2]: a['target'] = '_blank'; a['rel'] = 'noopener'
    swap_img(one(what, 'img.image'), imgs[0], imgs[1], p)
    kp = one(soup, '.section-service-keypoints')
    for it, (h, d) in zip(kp.select('.keypoints-item'), points):
        it.find('h3').string = h
        it.find(string=lambda t: t and 'Lorem' in t).replace_with(NavigableString(d))
    swap_img(one(kp, 'img.image'), imgs[2], imgs[3], p)
    mo = one(soup, '.section-service-more')
    for it, (n, d, href, label) in zip(mo.select('.services-item'), more):
        it.find('h3').string = n
        it.find(string=lambda t: t and 'Lorem' in t).replace_with(NavigableString(d))
        a = it.select_one('a.arrow-link'); a['href'] = href; a['aria-label'] = f'{label}: {n}'
        a.find(string=lambda t: t and 'Read more' in t).replace_with(NavigableString(label))
        if href.startswith('http'): a['target'] = '_blank'; a['rel'] = 'noopener'
        for i in it.find_all('img'): i['alt'] = ''

def segment_card(card, seg, p, with_summary=True):
    for a in card.find_all('a'):
        a['href'] = seg_url(seg, p)
    img = card.find('img', class_=re.compile('blog(-featured)?-image'))
    swap_img(img, seg['img'], seg['alt'], p)
    card.find('h3').string = seg['name'] + (' (priority)' if seg.get('priority') else '')
    para = card.find_all('p') or card.select('.text-size-regular')
    if para:
        para[0].string = seg['summary']
    for a in card.select('a.blog-image-wrapper, a.blog-featured-image-wrapper'):
        a['aria-label'] = seg['name']
    for a in card.select('a.arrow-link'):
        a['aria-label'] = 'Read more: ' + seg['name']

def build_segments():
    path = 'who-we-serve.html'
    soup, p = page('blog.html', path)
    set_head(soup, path, 'Who We Serve | Healthcare, Insurers, NGOs, Education & SMEs | Danhier & Co.',
             'Danhier & Co. serves healthcare providers, insurers, NGOs and humanitarian programmes, education institutions, SMEs, individuals, government and more in South Sudan and Kenya.',
             jsonld=[breadcrumbs([('Home', 'index.html'), ('Who We Serve', path)])])
    hdr = one(soup, '.section-blog-header')
    heading(one(hdr, 'h1'), 'Who We', 'Serve')
    one(hdr, 'p.text-size-medium').string = 'Ten sectors, one practical team. Choose yours to see the problems we help with, the services involved and the packages that fit.'
    segment_card(one(soup, '.blog-featured-item'), C.SEGMENTS[0], p)
    one(soup, '.blog-featured-item img')['loading'] = 'eager'
    wraps = ensure_count(soup.select('.blog-collection-list > .blog-collection-item'), len(C.SEGMENTS) - 1)
    cards = [w.select_one('.blog-item') for w in wraps]
    for card, seg in zip(cards, C.SEGMENTS[1:]):
        segment_card(card, seg, p)
    feat = one(soup, '.blog-featured-item h3'); feat.name = 'h2'; feat['class'] = ['heading-style-h3']
    for h in soup.select('.blog-item h3'): h.name = 'h2'
    build_cta(soup, p)
    finish(soup, path, '0.8')

def build_segment(i):
    seg = C.SEGMENTS[i]
    path = f"who-we-serve/{seg['slug']}.html"
    soup, p = page('post/the-future-of-work-adapting-hr-strategies-for-a-new-era.html', path)
    set_head(soup, path, f"{seg['name']} | Who We Serve | {C.SHORT}", seg['summary'] + ' South Sudan and Kenya.', p=p, jsonld=[
        breadcrumbs([('Home', 'index.html'), ('Who We Serve', 'who-we-serve.html'), (seg['name'], path)])])
    hdr = one(soup, '.section-blog-post')
    one(hdr, 'h1').string = seg['name']
    share_wrap = one(hdr, '.blog-post-share-wrapper')
    share_wrap.replace_with(BeautifulSoup(
        f'<div class="share-bar"><div class="button-row"><a href="#seg-enquire" class="button w-button">Enquire</a>'
        f'<a href="https://wa.me/{C.WHATSAPP}" data-wa-link class="button is-secondary w-button">WhatsApp us</a></div></div>', 'html.parser').div)
    img = one(hdr, 'img.blog-post-image'); swap_img(img, seg['img'], seg['alt'], p)
    rt = one(soup, '.blog-post-content .text-rich-text')
    svc = ''.join(f'<li><a href="{svc_url(sl, p)}">{C.SERVICES[sl]["name"]}</a>: {C.SERVICES[sl]["card"]}</li>' for sl in seg['services'])
    pk = [k for k in C.PACKAGES if k['slug'] in seg['packages']]
    pks = ''.join(f'<li><a href="{pkg_url(k, p)}">{k["name"]}</a>: {k["summary"]}</li>' for k in pk)
    set_html(rt, f'<p>{seg["intro"]}</p>'
                 f'<h2 class="heading-style-h3">How we help</h2><ul>' + ''.join(f'<li>{x}</li>' for x in seg['needs']) + '</ul>'
                 f'<h2 class="heading-style-h3">Services involved</h2><ul>{svc}</ul>'
                 f'<h2 class="heading-style-h3">Packages that fit</h2><ul>{pks}</ul>'
                 f'<h2 class="heading-style-h3">Where we work</h2><p>{C.DELIVERY_NOTE}</p>'
                 f'<h2 class="heading-style-h3">Examples of our work</h2><p>[CASE STUDY – add a short, approved example for this sector once the client has agreed to it being shared.]</p>'
                 f'<p id="seg-enquire"><a href="{p}contact.html?segment={seg["slug"]}" class="button w-button">Send an enquiry</a></p>')
    rel = one(soup, '.section-post-related')
    heading(one(rel, 'h2'), 'Other Sectors')
    for a in rel.select('a.button'): a['href'] = p + 'who-we-serve.html'; a.string = 'All sectors'
    others = [C.SEGMENTS[(i + k) % len(C.SEGMENTS)] for k in (1, 2, 3)]
    for card, q in zip(rel.select('.blog-item'), others):
        segment_card(card, q, p)
    build_cta(soup, p)
    finish(soup, path, '0.7')

CONTACT_FAQ = [
    ('Where are you based?', f'Our office is at {C.ADDRESS_ONE_LINE}. We also serve clients in Kenya, remotely and on site by agreement.'),
    ('How quickly will you reply?', 'We aim to reply within [RESPONSE TIME]. For anything urgent, message us on WhatsApp.'),
    ('Is what I share confidential?', 'Yes. Everything you share is treated as confidential and used only to respond to your enquiry. See our <a href="privacy-policy.html">Privacy and Data Protection</a> page.'),
    ('How is pricing worked out?', 'We agree scope, timeline and fee in writing before work starts. Where third-party fees apply, for example visas or registrations, we confirm current rules before quoting.'),
    ('Can I book a call?', f'Yes. Use our <a href="{C.BOOKING_URL}">booking link</a> or send the form and we will suggest times.'),
]

def build_contact():
    path = 'contact.html'
    soup, p = page('contact.html', path)
    set_head(soup, path, 'Contact Us | Danhier & Co. Consultants, Juba',
             'Contact Danhier & Co. Consultants in Juba, South Sudan. Email, call or WhatsApp us, or send an enquiry about a service or package.',
             jsonld=[org_jsonld(), breadcrumbs([('Home', 'index.html'), ('Contact', path)]), faq_jsonld(CONTACT_FAQ)])
    sec = one(soup, '.section-contact-form')
    heading(one(sec, 'h1'), 'Tell Us What', 'You Are Working On')
    sec.find(string=lambda t: t and 'Lorem' in t).replace_with(NavigableString(
        'Whether you run a clinic, an insurer, an NGO, a school or a business, or need help with your own career or paperwork, we are happy to talk. Everything you share is confidential.'))
    items = ensure_count(sec.select('a.contact-icon'), 4)
    phone_tpl = items[1]
    items[2].replace_with(c := copy.copy(phone_tpl)); items[2] = c
    data = [(f'mailto:{C.EMAIL}', C.EMAIL, '651724b71411d7246d6469a2_envelope-simple.svg'),
            (f'tel:{C.PHONE_1[1]}', C.PHONE_1[0], '6517244478ac86ad30d73793_phone.svg'),
            (f'https://wa.me/{C.WHATSAPP}', 'WhatsApp us', '6517244478ac86ad30d73793_phone.svg'),
            (C.MAPS_URL, C.ADDRESS_ONE_LINE, '651724c42d3b570bd785a936_house.svg')]
    for a, (href, label, icon) in zip(items, data):
        a['href'] = href
        a.img['src'] = p + 'images/' + icon; a.img['alt'] = ''
        a.find_all('div', recursive=False)[-1].string = label
        if href.startswith('http'): a['target'] = '_blank'; a['rel'] = 'noopener'
        if 'wa.me' in href: a['data-wa-link'] = ''
    extra = BeautifulSoup(
        f'<div class="contact-extras"><div class="map-embed"><iframe title="Map showing our location in Juba" src="{C.MAPS_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>'
        f'<p class="text-size-small"><a href="{C.BOOKING_URL}">Book a call</a></p></div>', 'html.parser').div
    items[-1].parent.insert_after(extra)
    form = one(sec, 'form')
    form['id'] = 'contact-form'; form['name'] = 'contact-form'; form['data-name'] = 'Contact Form'
    form['method'] = 'post'
    form['data-mailto'] = C.EMAIL
    form['data-endpoint'] = 'api/contact.php'
    for k in ('data-wf-page-id', 'data-wf-element-id'):
        if form.has_attr(k): del form[k]
    form.append(BeautifulSoup('<div class="hp-field" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"/></label></div>', 'html.parser').div)
    form.append(BeautifulSoup('<input type="hidden" name="Page" value="contact.html"/>', 'html.parser').input)
    labels = {'First-Name': 'Your first name', 'Last-Name': 'Your last name', 'Email': 'Your email', 'Phone': 'Phone / WhatsApp (optional)'}
    for lab in form.select('label.form-label'):
        if lab.get('for') in labels: lab.string = labels[lab['for']]
    phone = form.find('input', attrs={'name': 'Phone'})
    if phone is not None and phone.has_attr('required'): del phone['required']
    sel = form.find('select')
    sel_label = form.find('label', attrs={'for': sel.get('id')}) if sel.get('id') else sel.find_previous('label')
    if sel_label: sel_label.string = 'What is your enquiry about?'
    set_html(sel, '<option value="">Select one...</option>' + ''.join(f'<option value="{o}">{o}</option>' for o in C.ENQUIRY_TOPICS))
    seg_html = ('<div class="form-field-wrapper"><label for="Segment" class="form-label">Which best describes you?</label>'
                '<select id="Segment" name="Segment" class="form-input w-select"><option value="">Select one...</option>' +
                ''.join(f'<option value="{x["name"]}" data-slug="{x["slug"]}">{x["name"]}</option>' for x in C.SEGMENTS) + '</select></div>')
    anchor = sel.find_parent(class_='form-field-wrapper') or sel
    anchor.insert_before(BeautifulSoup(seg_html, 'html.parser').div)
    ta = form.find('textarea')
    ta_label = form.find('label', attrs={'for': ta.get('id')}) if ta.get('id') else ta.find_previous('label')
    if ta_label: ta_label.string = 'Your message'
    ta['placeholder'] = 'A few lines about what you need, your timing and your organisation.'
    cb_label = form.find(string=lambda t: t and 'I accept the' in t)
    cb_wrap = cb_label.parent
    link = cb_wrap.find('a')
    cb_label.replace_with(NavigableString('I agree to the '))
    if link is not None:
        link['href'] = 'privacy-policy.html'; link.string = 'Privacy Policy'
    form.find('input', attrs={'type': 'submit'})['value'] = 'Send enquiry'
    ok = one(sec, '.success-text'); ok.string = 'Thank you! Your enquiry has been sent. We will get back to you shortly.'
    one(sec, '.error-text').string = f'Sorry, something went wrong. Please email {C.EMAIL} or message us on WhatsApp.'
    faqsec = one(soup, '.section-contact-faq')
    heading(one(faqsec, 'h2'), 'Have questions?', 'We have answers.', br=True)
    faqsec.find(string=lambda t: t and 'Lorem' in t).replace_with(NavigableString('Quick answers about getting in touch and working with us.'))
    faq_fill(soup, CONTACT_FAQ)
    finish(soup, path, '0.8')

LEGAL_NOTE = '<p><strong>[DRAFT – requires legal review and approval by Danhier & Co. Consultants before publication. Replace the bracketed placeholders.]</strong></p>'

def build_legal(path, title, desc, html):
    soup, p = page(path, path)
    set_head(soup, path, f'{title} | {C.SHORT}', desc, jsonld=[breadcrumbs([('Home', 'index.html'), (title, path)])])
    one(soup, '.legal-content h1').string = title
    set_html(one(soup, '.legal-content .text-rich-text'), LEGAL_NOTE + html)
    build_cta(soup, p)
    finish(soup, path, '0.3')

PRIVACY = f'''<p>Last updated: [EFFECTIVE DATE]</p>
<p>{C.COMPANY} (“Danhier & Co.”, “we”, “us”) respects your privacy. This notice explains how we collect, use and protect personal data when you use this website, contact us, or use our services in South Sudan and Kenya. Where we process data of people in Kenya, we do so in line with the Data Protection Act, 2019 of Kenya. [Confirm the applicable law and any registration requirements in South Sudan.]</p>
<h2>Who we are</h2><p>{C.COMPANY}, {C.ADDRESS_ONE_LINE}. Email: <a href="mailto:{C.EMAIL}">{C.EMAIL}</a>. Telephone: {C.PHONE_1[0]}. [Data protection contact; registration with the Office of the Data Protection Commissioner of Kenya, if applicable]</p>
<h2>Information we collect</h2><p>Contact details you give us (name, email, phone, organisation and your message); information you share for an engagement, such as CVs, application documents or organisational documents; and basic technical information about how this website is used, only with your consent where analytics are involved.</p>
<h2>Health and insurance information</h2><p>Some engagements, such as claims vetting and health records work, involve sensitive health information. We access it only as agreed in writing with the client, use it only for the agreed purpose, limit who can see it, and keep it for the agreed retention period. We do not provide clinical or medical advice, and final claim decisions stay with the insurer.</p>
<h2>How we use your information</h2><p>To respond to enquiries; to deliver and manage services you request; to send you information you ask for; and to meet our legal obligations. We rely on your consent, our contract with you, our legitimate interests or legal obligations, as appropriate.</p>
<h2>Sharing your information</h2><p>We share information only as needed to deliver a service you have asked for (for example, submitting an application you have authorised) and with trusted providers who process data on our behalf, such as email and hosting providers. We do not sell personal data. [Describe any transfers between South Sudan, Kenya and other countries, and the safeguards used.]</p>
<h2>How long we keep information</h2><p>We keep personal data only as long as needed for the purposes above or as required by law. [Insert retention periods, e.g. enquiries, client files, claims files.]</p>
<h2>Security</h2><p>We use reasonable technical and organisational measures to protect personal data, including access controls and secure storage. Enquiries sent through this website are stored in a private location that is not publicly accessible.</p>
<h2>Your rights</h2><p>You may ask to access, correct or delete your personal data, object to or restrict its processing, or withdraw consent at any time by contacting <a href="mailto:{C.EMAIL}">{C.EMAIL}</a>. In Kenya, you may also complain to the Office of the Data Protection Commissioner.</p>
<h2>Cookies and analytics</h2><p>We use essential cookies needed to run this site. Analytics ([GA4 / PLAUSIBLE]) only run if you accept them in the cookie notice. You can change your choice by clearing this site’s data in your browser.</p>
<h2>Changes to this notice</h2><p>We may update this notice from time to time. The latest version will always be published on this page.</p>'''

TERMS = f'''<p>Last updated: [EFFECTIVE DATE]</p>
<p>These terms apply to your use of the {C.COMPANY} website. By using this website you agree to these terms.</p>
<h2>About us</h2><p>This website is operated by {C.COMPANY}, {C.ADDRESS_ONE_LINE}. [Registration number]</p>
<h2>Information on this website</h2><p>The information on this website is general information about our services. It is not legal, medical, financial or immigration advice, and it does not form a contract. Prices, where shown, are confirmed in writing before any work starts.</p>
<h2>Our services</h2><p>Each engagement is governed by the scope and terms agreed with the client in writing. In particular: our clinical background informs workflow design but we do not provide clinical or medical advice; insurance vetting means reviewing information against agreed criteria and final claim decisions stay with the insurer; academic support means editing, guidance and tutoring and we never write assessed work; and for visa, scholarship and credential services, outcomes rest with third parties and requirements and fees can change.</p>
<h2>Intellectual property</h2><p>The content of this website, including text, the Danhier & Co. name and logo, belongs to {C.COMPANY} or its licensors and may not be reused without permission. Photographs are used under the Pexels licence.</p>
<h2>Links to other websites</h2><p>This website may link to other websites. We are not responsible for their content or privacy practices.</p>
<h2>Liability</h2><p>We take care to keep this website accurate and up to date but do not guarantee that it is free from errors or always available. To the extent permitted by law, we are not liable for any loss arising from the use of this website.</p>
<h2>Governing law</h2><p>[Confirm governing law: the laws of South Sudan, or Kenya for engagements contracted in Kenya.]</p>
<h2>Contact</h2><p>Questions about these terms: <a href="mailto:{C.EMAIL}">{C.EMAIL}</a>.</p>'''

def build_404():
    soup = load('404.html')
    build_navbar(soup, '/', '404.html')
    build_footer(soup, '/')
    set_head(soup, '404.html', f'Page Not Found | {C.SHORT}', 'The page you are looking for does not exist or has been moved.', robots='noindex')
    one(soup, 'h1').string = 'Page Not Found'
    set_html(one(soup, '.utility-page-form-block .text-size-medium'), 'The page you are looking for doesn’t exist or has been moved.')
    a = one(soup, '.utility-page-form-block a.button'); a['href'] = '/index.html'; a.string = 'Back to home'
    for el in soup.find_all(['link', 'script', 'img']):
        for attr in ('href', 'src'):
            v = el.get(attr)
            if v and not v.startswith(('http', '/', '#', 'data:')):
                el[attr] = '/' + v
    finish(soup, '404.html', None, scripts=False)

# ============================================================================ jobs, partners, extra home sections
import datetime as _dt
PARTNERS_DIR = os.path.join(OUT, 'images', 'partners')

def import_section(template, selector):
    """Copy a section from another template page. Webflow page interactions (data-w-id) only run on
    their own page, so entrance-animation start states are removed to keep the section visible."""
    sec = copy.copy(one(load(template), selector))
    for el in [sec] + sec.find_all(True):
        if el.has_attr('data-w-id'):
            del el['data-w-id']
        st = el.get('style', '')
        if 'opacity:0' in st.replace(' ', '') or 'transform' in st:
            del el['style']
    return sec

def nice_date(iso):
    try: return _dt.date.fromisoformat(iso).strftime('%-d %b %Y') if os.name != 'nt' else _dt.date.fromisoformat(iso).strftime('%#d %b %Y')
    except Exception: return iso

def job_url(j, p): return f'{p}jobs/{j["slug"]}.html'

def job_meta_line(j):
    bits = [j['industry'], j['location'], j['job_type']]
    return ' · '.join(b for b in bits if b)

def partners_strip(soup, sec):
    """Client logos (from the current website) as a continuously scrolling row in the template's logo strip."""
    manifest = os.path.join(PARTNERS_DIR, 'partners.json')
    if not os.path.exists(manifest):
        return False
    logos = json.load(open(manifest, encoding='utf-8'))
    p = '../' * 0
    lst = one(sec, '.logo-list')
    comp = one(sec, '.logo-component')
    comp['class'] = comp['class'] + ['is-partners']
    lst['class'] = lst['class'] + ['partners-track']
    lst['aria-label'] = 'Organisations we have recruited for'
    lst['role'] = 'list'
    proto = sec.select('.logo-item')[0]
    for it in sec.select('.logo-item'):
        it.extract()
    for rep_ in range(2):  # second copy makes the loop seamless; hidden from assistive tech
        for lg in logos:
            it = copy.copy(proto)
            if it.has_attr('id'): del it['id']
            it['role'] = 'listitem'
            if rep_: it['aria-hidden'] = 'true'
            set_html(it, f'<img src="images/partners/{lg["file"]}" alt="{"" if rep_ else lg["name"]}" class="logo-image partner-logo" loading="lazy" width="{lg["w"]}" height="{lg["h"]}"/>')
            lst.append(it)
    heading_html = ('<div class="partners-heading"><div class="margin-bottom margin-xsmall"><h2 class="heading-style-h3">Our <em>Partners</em></h2></div>'
                    '<p class="text-size-medium">Trusted across international agencies, regional enterprises, and emerging SMEs.</p></div>')
    comp.insert_before(BeautifulSoup(heading_html, 'html.parser').div)
    sec['class'] = sec.get('class', []) + ['is-partners']
    return True

def pkg_url(k, p): return f'{p}packages/{k["slug"]}.html'
def seg_url(seg, p): return f'{p}who-we-serve/{seg["slug"]}.html'
def pkg_meta_line(k):
    return ' · '.join([k['type'], k['segments'][0]] + (['+ more'] if len(k['segments']) > 1 else []))

def home_impact(soup, p):
    """Template 'impact in numbers' cards, used for plain facts (no invented statistics)."""
    stats = [('map-pin', 'Juba', 'Head office in South Sudan'), ('globe-hemisphere-east', 'Kenya', 'Clients served remotely and on site'),
             ('buildings', C.FOUNDED, 'Established')]
    cards = ''.join(f'<div class="impact-card"><div class="impact-icon"><img src="{icon_src(ic, p)}" alt="" class="icon-1x1-small" loading="lazy"/></div>'
                    f'<div class="impact-number">{n}</div><div class="impact-label">{label}</div></div>'
                    for ic, n, label in stats)
    html = ('<section class="section-impact"><div class="padding-global"><div class="container-large"><div class="padding-section-medium">'
            '<div class="impact-header"><div class="margin-bottom margin-xsmall"><h2>Danhier & Co. <em>at a Glance</em></h2></div>'
            f'<p class="text-size-medium">{C.DELIVERY_NOTE}</p></div>'
            f'<div class="impact-grid">{cards}</div></div></div></div></section>')
    one(soup, '.section-logos').insert_after(BeautifulSoup(html, 'html.parser').section)

def package_filter_form(home=False, panel=False):
    opt = lambda vals: ''.join(f'<option value="{v.replace("&", "&amp;")}">{v.replace("&", "&amp;")}</option>' for v in vals)
    btn = '<div class="jobs-filter-action"><input type="submit" class="button w-button" value="Find packages"/></div>' if (home or panel) else ''
    attrs = 'action="packages.html" method="get"' if home else ''
    return f'''<form id="{'home-job-search' if home else 'job-filters'}" {attrs} class="jobs-filter{' is-home' if (home or panel) else ''}" role="search" aria-label="Find a package">
<div class="form-field-wrapper"><label for="job-keyword-filter" class="form-label">Keyword</label><input id="job-keyword-filter" name="q" class="form-input w-input" type="search" placeholder="e.g. clinic, proposal, CV"/></div>
<div class="form-field-wrapper"><label for="job-type-filter" class="form-label">Package type</label><select id="job-type-filter" name="type" class="form-input w-select"><option value="">All types</option>{opt(C.PACKAGE_TYPES)}</select></div>
<div class="form-field-wrapper"><label for="job-industry-filter" class="form-label">Who it’s for</label><select id="job-industry-filter" name="industry" class="form-input w-select"><option value="">Everyone</option>{opt(C.PACKAGE_SEGMENTS)}</select></div>
{btn}</form>'''

def home_latest_packages(soup, services_section, p):
    sec = copy.copy(services_section)
    for el in [sec] + sec.find_all(True):
        if el.has_attr('data-w-id'): del el['data-w-id']
        if 'opacity:0' in el.get('style', '').replace(' ', ''): del el['style']
    sec['class'] = ['section-home-services', 'is-latest-jobs']
    sec['id'] = 'packages'
    heading(one(sec, 'h2'), 'Fixed-Scope Ways', 'to Get Started')
    h2wrap = one(sec, 'h2').parent
    h2wrap.insert_after(BeautifulSoup('<p class="text-size-medium latest-jobs-intro">Clear scope, timeline and deliverables. Pricing is confirmed after a short scoping call.</p>', 'html.parser').p)
    grid = one(sec, '.home-services-component')
    feat = [k for k in C.PACKAGES if k['slug'] in ('claims-vetting-pilot', 'clinic-digital-starter', 'proposal-desk')]
    cards = ensure_count(sec.select('.home-services-item'), len(feat))
    for card, k in zip(cards, feat):
        card.find('h3').string = k['name']
        set_html(card.select('p')[0], f'{k["summary"]}<br/><span class="job-deadline">{pkg_meta_line(k)}</span>')
        a = card.select_one('a.arrow-link'); a['href'] = pkg_url(k, p); a['aria-label'] = 'Package details: ' + k['name']
        a.find(string=lambda t: t and t.strip()).replace_with(NavigableString('Package details'))
        for i in card.find_all('img'): i['alt'] = ''
        set_icon(card.select_one('img.icon-1x1-medium'), 'briefcase', p)
    h2wrap.parent.append(BeautifulSoup('<div class="margin-top margin-medium">' + package_filter_form(home=True) + '</div>', 'html.parser').div)
    grid.insert_after(BeautifulSoup('<div><div class="margin-top margin-large"><a href="packages.html" class="button w-button">View all 11 packages</a></div></div>', 'html.parser').div)
    services_section.insert_after(sec)

def home_bridge(soup, p, after):
    sec = import_section('about.html', '.section-about-approach')
    sec['class'] = ['section-about-approach', 'is-home']
    heading(one(sec, 'h2'), 'The Health–IT', 'Bridge')
    one(sec, 'p.text-size-medium').string = C.PROMISE + ' We map how care and claims really flow, then design records, forms and systems around that.'
    points = [
        ('Workflow mapping', 'How patients, records and claims move through your facility today.'),
        ('Records and forms', 'Capture what is needed once, in the right order, on paper or screen.'),
        ('Claims that flow', 'Fewer gaps and rejections between clinic and insurer.'),
        ('Plain requirements', 'Specifications developers can build and clinicians can sign off.'),
        ('Low-bandwidth ready', 'Designs that respect shared devices, patchy data and power cuts.'),
        ('No clinical advice', 'Clinical background informs design; clinical decisions stay with clinicians.')]
    items = ensure_count(sec.select('.approach-item'), len(points))
    icons = ['target', 'file-text', 'check-circle', 'list-bullets', 'lightning', 'users']
    for it, (h, d), ic in zip(items, points, icons):
        it.find('h3').string = h
        it.find(string=lambda t: t and 'Lorem' in t).replace_with(NavigableString(d))
        set_icon(it.find('img'), ic, p)
    lst = one(sec, '.approach-list')
    lst.insert_after(BeautifulSoup(
        '<div class="margin-top margin-medium"><div class="button-row">'
        '<a href="services/health-it-bridge.html" class="button w-button">About the Health–IT Bridge</a>'
        '<a href="packages/health-records-claims-workflow.html" class="button is-secondary w-button">Workflow design package</a></div></div>', 'html.parser').div)
    swap_img(one(sec, 'img.image'), 'dc-best', 'Health professional working with a laptop in a clinic', p)
    after.insert_after(sec)

def build_packages():
    path = 'packages.html'
    soup, p = page('services.html', path)
    set_head(soup, path, 'Packages | Fixed-Scope Consulting Packages | Danhier & Co.',
             'Fixed-scope packages from Danhier & Co.: Clinic Digital Starter, Claims Vetting Pilot, Proposal Desk, Campus Career Programme and more, for South Sudan and Kenya.',
             og='og-services.jpg', jsonld=[breadcrumbs([('Home', 'index.html'), ('Packages', path)]),
                 {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
                     {"@type": "ListItem", "position": k + 1, "url": f"{C.SITE_URL}/packages/{x['slug']}.html", "name": x['name']} for k, x in enumerate(C.PACKAGES)]}])
    hdr = one(soup, '.section-services-header')
    heading(one(hdr, 'h1'), 'Our', 'Packages')
    hdr.find(string=lambda t: t and 'Lorem' in t).replace_with(NavigableString(
        'Fixed-scope ways to get started, each with clear deliverables. Filter by type or by who it is for, then open a package to enquire. Prices are confirmed after a short scoping call.'))
    hdr.find('p').parent.insert_after(BeautifulSoup(f'<div class="margin-top margin-medium">{package_filter_form(panel=True)}</div>', 'html.parser').div)
    comp = one(soup, '.section-services-list .services-component')
    comp['data-jobs-list'] = '#jobs-empty'; comp['id'] = 'jobs-list'
    n = len(C.PACKAGES)
    comp.insert_before(BeautifulSoup(
        f'<div class="jobs-toolbar"><p class="text-size-medium jobs-count" data-jobs-count data-noun="package" aria-live="polite">{n} packages</p>'
        f'<div class="view-toggle" role="group" aria-label="Choose how packages are shown">'
        f'<button type="button" class="view-toggle-button is-active" data-view="list" aria-pressed="true" aria-controls="jobs-list"><img src="{icon_src("list-bullets-ink", p)}" alt=""/>List</button>'
        f'<button type="button" class="view-toggle-button" data-view="grid" aria-pressed="false" aria-controls="jobs-list"><img src="{icon_src("squares-four-ink", p)}" alt=""/>Grid</button>'
        f'</div></div>', 'html.parser').div)
    items = ensure_count(soup.select('.section-services-list .services-item'), n)
    for it, k in zip(items, C.PACKAGES):
        it['data-job'] = ''; it['data-type'] = k['type']; it['data-industry'] = '|'.join(k['segments'])
        it.find('h2').string = k['name']
        par = it.find(string=lambda t: t and 'Lorem' in t).parent
        set_html(par, f'{k["summary"]}<br/><span class="job-deadline">{k["type"]} · For: {", ".join(k["segments"])}</span>')
        a = it.select_one('a.arrow-link'); a['href'] = pkg_url(k, p); a['aria-label'] = 'Package details: ' + k['name']
        a.find(string=lambda t: t and t.strip()).replace_with(NavigableString('Details & enquire'))
        for i in it.find_all('img'): i['alt'] = ''
        set_icon(it.select_one('img.icon-1x1-medium'), 'briefcase', p)
    comp.insert_after(BeautifulSoup(
        '<div id="jobs-empty" class="jobs-empty"><h2 class="heading-style-h3">No packages match your search</h2>'
        '<p class="text-size-medium">Try another filter, or <a href="contact.html">tell us what you need</a> and we will suggest the right scope.</p></div>', 'html.parser').div)
    industries_strip(soup)
    tests = soup.select('.section-services-testimonial .testimonial-item')
    for it, (h, body_, role) in zip(tests, [
        ('Not sure which package fits?', 'Tell us what you are trying to achieve. We will suggest a package or a custom scope after a short call.', 'Custom scope'),
        ('How pricing works', 'Every package is scoped and priced in writing before work starts. Where third-party fees apply, we confirm current rules before quoting.', 'Clear pricing')]):
        it.select_one('.heading-style-h3').string = h
        it.select_one('.testimonial-content > .margin-bottom > div').string = body_
        badge_author(it, p, C.SHORT, role)
    build_cta(soup, p)
    finish(soup, path, '0.9')

def build_package(k):
    path = f'packages/{k["slug"]}.html'
    soup, p = page('privacy-policy.html', path)
    for el in soup.find_all(['img', 'link', 'script', 'a']):
        for attr in ('src', 'href', 'srcset'):
            v = el.get(attr)
            if v and not v.startswith(('http', '#', 'mailto', 'tel', '/', '../', 'data:')) and el.find_parent(class_='legal-content') is None \
               and el.find_parent(class_='navbar') is None and el.find_parent(class_='footer') is None:
                el[attr] = '../' + v
    set_head(soup, path, f'{k["name"]} | Packages | {C.SHORT}', k['summary'], og='og-services.jpg', p=p,
             jsonld=[breadcrumbs([('Home', 'index.html'), ('Packages', 'packages.html'), (k['name'], path)]),
                     {"@context": "https://schema.org", "@type": "Service", "name": k['name'], "description": k['summary'],
                      "provider": {"@id": C.SITE_URL + "/#organization"},
                      "areaServed": [{"@type": "Country", "name": "South Sudan"}, {"@type": "Country", "name": "Kenya"}], "url": f'{C.SITE_URL}/{path}'}])
    legal = one(soup, '.legal-content')
    one(legal, 'h1').string = k['name']
    facts = [('Type', k['type']), ('For', ', '.join(k['segments'])), ('Timeline', k['timeline']), ('Price', k['price'])]
    facts_html = ''.join(f'<div class="job-fact"><div class="text-size-small">{a}</div><div class="text-weight-medium">{b}</div></div>' for a, b in facts)
    one(legal, 'h1').insert_after(BeautifulSoup(
        f'<div class="margin-top margin-medium"><div class="job-facts">{facts_html}</div>'
        f'<div class="margin-top margin-medium"><div class="button-row">'
        f'<a href="#apply" class="button w-button" data-apply-open aria-controls="apply">Enquire about this package</a>'
        f'<a href="{p}packages.html" class="button is-secondary w-button">All packages</a></div></div></div>', 'html.parser').div)
    svc_links = ''.join(f'<li><a href="{svc_url(sl, p)}">{C.SERVICES[sl]["name"]}</a></li>' for sl in k['services'])
    notes = []
    if 'insurance-case-management-vetting' in k['services']: notes.append('Vetting means reviewing information against agreed criteria. Final claim decisions stay with the insurer.')
    if 'health-it-bridge' in k['services']: notes.append('Our clinical background informs workflow design. We do not provide clinical or medical advice.')
    if 'academic-development' in k['services']: notes.append('Academic support means editing, guidance and tutoring. We never write assessed work.')
    if 'regulatory-compliance-credentials' in k['services']: notes.append('Requirements and fees change, so we confirm current rules before quoting. Outcomes rest with the issuing authority.')
    set_html(one(legal, '.text-rich-text'),
             f'<h2 class="heading-style-h3">Overview</h2><p>{k["summary"]}</p>'
             f'<h2 class="heading-style-h3">What’s included</h2><ul>' + ''.join(f'<li>{x}</li>' for x in k['includes']) + '</ul>'
             f'<h2 class="heading-style-h3">Related services</h2><ul>{svc_links}</ul>'
             f'<h2 class="heading-style-h3">Where it is delivered</h2><p>{C.DELIVERY_NOTE}</p>' +
             (f'<h2 class="heading-style-h3">Good to know</h2><ul>' + ''.join(f'<li>{x}</li>' for x in notes) + '</ul>' if notes else '') +
             '<p><strong>Confidentiality is built into every engagement.</strong></p>')
    sec = import_section('contact.html', '.section-contact-form')
    sec['id'] = 'apply'; sec['data-apply-panel'] = ''
    for el in sec.find_all(['img', 'a']):
        for attr in ('src', 'href'):
            v = el.get(attr)
            if v and not v.startswith(('http', '#', 'mailto', 'tel', '/', '../')): el[attr] = '../' + v
    h = one(sec, 'h1'); h.name = 'h2'; heading(h, 'Enquire about', k['name'])
    sec.find(string=lambda t: t and 'Lorem' in t).replace_with(NavigableString(
        'Tell us a little about your organisation and what you need. We will reply to arrange a short scoping call.'))
    items = sec.select('a.contact-icon')
    data = [(f'mailto:{C.EMAIL}', C.EMAIL, '651724b71411d7246d6469a2_envelope-simple.svg'), (f'tel:{C.PHONE_1[1]}', C.PHONE_1[0], '6517244478ac86ad30d73793_phone.svg')]
    for a, (href, label, icon) in zip(items, data):
        a['href'] = href; a.img['src'] = '../images/' + icon; a.img['alt'] = ''
        a.find_all('div', recursive=False)[-1].string = label
    for extra in items[len(data):]:
        extra.decompose()
    form = one(sec, 'form')
    for x in ('data-wf-page-id', 'data-wf-element-id'):
        if form.has_attr(x): del form[x]
    form['id'] = 'package-form'; form['name'] = 'package-form'; form['data-name'] = 'Package Enquiry'; form['method'] = 'post'
    form['action'] = '../api/contact.php'; form['data-endpoint'] = '../api/contact.php'; form['data-mailto'] = C.EMAIL
    cb_label = form.find('input', attrs={'type': 'checkbox'}).find_parent('label')
    cb_input = cb_label.find('input'); cb_input['name'] = 'consent'; cb_input['id'] = 'pkg-consent'; cb_input['data-name'] = 'consent'; cb_input['required'] = ''
    cb_input['style'] = 'opacity:0;position:absolute;z-index:-1'
    span = cb_label.find('span'); span['for'] = 'pkg-consent'
    set_html(span, 'I agree to the <a href="../privacy-policy.html">Privacy Policy</a> and to my details being used to respond to this enquiry')
    submit = form.find('input', attrs={'type': 'submit'}); submit['value'] = 'Send enquiry'; submit['data-wait'] = 'Sending…'
    cb_wrap, submit_el = copy.copy(cb_label), copy.copy(submit)
    if submit_el.has_attr('id'): del submit_el['id']
    form.clear()
    seg_opts = ''.join(f'<option value="{x}">{x}</option>' for x in C.PACKAGE_SEGMENTS)
    fields = f'''<div class="form-field-wrapper"><label for="pkg-first" class="form-label">First name</label><input class="form-input w-input" type="text" id="pkg-first" name="First-Name" maxlength="80" autocomplete="given-name" required/></div>
<div class="form-field-wrapper"><label for="pkg-last" class="form-label">Last name</label><input class="form-input w-input" type="text" id="pkg-last" name="Last-Name" maxlength="80" autocomplete="family-name" required/></div>
<div class="form-field-wrapper"><label for="pkg-email" class="form-label">Email address</label><input class="form-input w-input" type="email" id="pkg-email" name="Email" maxlength="254" autocomplete="email" required/></div>
<div class="form-field-wrapper"><label for="pkg-phone" class="form-label">Phone / WhatsApp (optional)</label><input class="form-input w-input" type="tel" id="pkg-phone" name="Phone" maxlength="40" autocomplete="tel" placeholder="+211 or +254 ..."/></div>
<div class="form-field-wrapper"><label for="pkg-org" class="form-label">Organisation (optional)</label><input class="form-input w-input" type="text" id="pkg-org" name="Organisation" maxlength="120" autocomplete="organization"/></div>
<div class="form-field-wrapper"><label for="pkg-seg" class="form-label">Which best describes you?</label><select class="form-input w-select" id="pkg-seg" name="Segment" required><option value="">Select one...</option>{seg_opts}</select></div>
<div class="form-field-wrapper apply-span"><label for="pkg-msg" class="form-label">What do you need?</label><textarea class="form-input is-text-area w-input" id="pkg-msg" name="Message" maxlength="4000" placeholder="A few lines about your organisation, timing and goals."></textarea></div>
<input type="hidden" name="Service" value="{k['form']}"/><input type="hidden" name="Page" value="{path}"/>
<div class="hp-field" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"/></label></div>'''
    for n_ in frag(fields): form.append(n_)
    wrap_cb = BeautifulSoup('<div class="apply-span"></div>', 'html.parser').div; wrap_cb.append(cb_wrap); form.append(wrap_cb)
    wrap_btn = BeautifulSoup('<div class="apply-span"></div>', 'html.parser').div; wrap_btn.append(submit_el); form.append(wrap_btn)
    form['class'] = form.get('class', []) + ['apply-form']
    one(sec, '.success-text').string = 'Thank you! Your enquiry has been received. We will reply to arrange a short scoping call.'
    one(sec, '.error-text').string = f'Sorry, your enquiry could not be sent. Please try again, email {C.EMAIL} or message us on WhatsApp.'
    soup.select_one('.section-legal')['class'] = soup.select_one('.section-legal')['class'] + ['is-job']
    soup.select_one('.section-legal').insert_after(sec)
    build_cta(soup, p)
    finish(soup, path, '0.7')


# ============================================================================ static files
def copy_brand_assets():
    import brand_assets
    brand_assets.run()

def write_css():
    """Brand colours swapped into the template's own palette slots; logo sizing for the wider lockup."""
    css = TEMPLATE_CSS
    css = re.sub('#f2ca80', '#D9A520', css, flags=re.I)        # template accent  -> Danhier gold
    css = re.sub('#192e40', '#0B2D5B', css, flags=re.I)        # template navy    -> Danhier navy
    css = css.replace('rgba(25, 46, 64', 'rgba(11, 45, 91')
    css += '''

/* ---- Danhier & Co. additions (kept minimal; template styles above are unchanged) ---- */
/* Typography: Author stays for headings; body/UI text uses the brand body font Nunito Sans (self-hosted,
   SIL Open Font Licence) at regular weight instead of Author Light, for clearer on-screen reading. */
@font-face { font-family: 'Nunito Sans'; src: url('../fonts/NunitoSans-Variable-latin.woff2') format('woff2'); font-weight: 200 1000; font-style: normal; font-display: swap; }
@font-face { font-family: 'Nunito Sans'; src: url('../fonts/NunitoSans-Italic-Variable-latin.woff2') format('woff2'); font-weight: 200 1000; font-style: italic; font-display: swap; }
body { font-family: 'Nunito Sans', Arial, sans-serif; font-weight: 400; color: #16212e; line-height: 1.5; -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility; }
h1, h2, h3, h4, h5, h6, .heading-style-h1, .heading-style-h2, .heading-style-h3, .heading-style-h4, .heading-style-h4-2, .heading-style-h5, .heading-style-h6, .impact-number {
  font-family: Author, 'Nunito Sans', sans-serif; font-weight: 500; color: inherit; letter-spacing: -.01em; }
h1, h2 { line-height: 1.08; }
.text-color-white { color: #fff; }
p, .text-size-medium, .text-size-regular { line-height: 1.6; }
.text-size-small { font-size: .9375rem; line-height: 1.55; }
.text-weight-medium { font-weight: 600; }
.navbar-link, .navbar-dropdown-toggle, .button, .arrow-link, .form-label { font-weight: 600; }
.footer-link { font-size: .9375rem; font-weight: 500; }
.navbar-dropdown-links .text-size-small { color: #4a5868; }
.form-input { color: #16212e; }
.text-rich-text p, .text-rich-text li { font-size: 1.0625rem; line-height: 1.7; }
.navbar-logo { width: 10.5rem; height: auto; }
.footer-logo { height: 2.875rem; width: auto; }
.footer-address { margin-top: 0; font-style: normal; color: inherit; }
.industry-name { text-align: center; color: #0B2D5B; white-space: nowrap; }
.testimonial-image.is-brand-badge { object-fit: contain; background-color: #fff; padding: .35rem; }
.text-rich-text h2.heading-style-h3 { margin-top: 2rem; margin-bottom: 1rem; }
.form-input:focus-visible, .button:focus-visible, a:focus-visible { outline: 2px solid #1F6E6C; outline-offset: 2px; }
.skip-link { position: absolute; left: -999px; top: .5rem; z-index: 9999; background: #0B2D5B; color: #fff; padding: .5rem 1rem; border-radius: .4rem; }
.skip-link:focus { left: .5rem; }
/* jobs */
.jobs-filter { display: grid; grid-template-columns: 1.4fr 1fr 1fr; gap: 1rem; max-width: 56rem; }
.jobs-filter .form-field-wrapper { margin-bottom: 0; }
.jobs-empty { display: none; margin-top: 2rem; }
.job-deadline { color: #1F6E6C; font-weight: 500; }
.job-facts { display: grid; grid-template-columns: repeat(5, auto); gap: 1rem 2.5rem; justify-content: start; padding: 1.5rem; background-color: #fafafa; border-radius: .4rem; }
.job-closed-notice { display: none; margin-top: 1.5rem; }
.latest-jobs-intro { margin-top: 1rem; max-width: 40rem; }
.load-more-wrapper { display: flex; justify-content: center; }
.text-rich-text ul { margin-bottom: 1rem; padding-left: 1.25rem; }
/* partner logos: heading + one continuously scrolling row of full-colour logo cards */
.section-logos.is-partners .padding-section-small { padding-top: 4rem; padding-bottom: 3rem; }
.logo-component.is-partners { overflow: hidden; display: block; -webkit-mask-image: linear-gradient(90deg, transparent 0, #000 6%, #000 94%, transparent 100%); mask-image: linear-gradient(90deg, transparent 0, #000 6%, #000 94%, transparent 100%); }
.partners-heading { text-align: center; max-width: 40rem; margin: 0 auto 2.5rem; }
.partners-heading p { color: #4a5868; }
.logo-list.partners-track { display: flex; flex-wrap: nowrap; gap: 0 1.25rem; width: max-content; align-items: stretch; animation: partners-scroll 70s linear infinite; padding: .25rem 0; }
.logo-list.partners-track:hover { animation-play-state: paused; }
.partners-track .logo-item { flex: none; display: flex; align-items: center; justify-content: center; width: 11rem; height: 5.5rem; padding: 1rem 1.5rem; background-color: #fff; border: 1px solid #e3eaf2; border-radius: .4rem; transition: border-color .3s, box-shadow .3s; }
.partners-track .logo-item:hover { border-color: #D9A520; box-shadow: 0 6px 18px rgba(11, 45, 91, .08); }
.partner-logo.logo-image { max-height: 3.25rem; max-width: 100%; width: auto; height: auto; object-fit: contain; }
/* impact in numbers */
.impact-header { text-align: center; max-width: 40rem; margin: 0 auto 2.5rem; }
.impact-header p { color: #4a5868; }
.impact-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.5rem; }
.page-wrapper { overflow-x: clip; }
.impact-card { background-color: #0B2D5B; color: #fff; border-radius: .4rem; padding: 2.5rem 2rem; display: flex; flex-direction: column; align-items: flex-start; }
.impact-icon { width: 3.5rem; height: 3.5rem; border-radius: 10rem; background-color: #D9A520; display: flex; align-items: center; justify-content: center; margin-bottom: 2rem; }
.impact-icon .icon-1x1-small { width: 1.75rem; height: 1.75rem; }
.section-home-services.is-latest-jobs > .padding-global > .container-large > .padding-section-large { padding-top: 3rem; }
.impact-number { font-size: 4rem; line-height: 1; color: #fff; font-variant-numeric: tabular-nums; }
.impact-label { margin-top: .75rem; font-size: 1.125rem; font-weight: 600; color: #DCE9F6; }
/* jobs search on the home page */
.jobs-filter.is-home { grid-template-columns: 1.4fr 1fr 1fr auto; max-width: none; align-items: end; padding: 1.5rem; background-color: #fafafa; border-radius: .4rem; }
.jobs-filter-action .button { min-height: 3rem; width: 100%; }
@keyframes partners-scroll { from { transform: translateX(0); } to { transform: translateX(-50%); } }
@media (prefers-reduced-motion: reduce) { .logo-list.partners-track { animation: none; flex-wrap: wrap; width: auto; justify-content: center; gap: 1.5rem 2.5rem; } .partners-track [aria-hidden="true"] { display: none; } }
@media screen and (max-width: 991px) {
  .job-facts { grid-template-columns: repeat(3, auto); }
  .jobs-filter.is-home { grid-template-columns: 1fr 1fr; }
  .impact-number { font-size: 3.25rem; }
  .impact-card { padding: 2rem 1.5rem; }
}
@media screen and (min-width: 768px) and (max-width: 991px) {
  .home-services-component { grid-template-columns: 1fr 1fr; }
  .approach-list { grid-template-columns: 1fr 1fr; }
}
@media screen and (max-width: 767px) {
  .jobs-filter, .jobs-filter.is-home { grid-template-columns: 1fr; padding: 1.25rem; }
  .job-facts { grid-template-columns: 1fr 1fr; padding: 1.25rem; }
  .impact-grid { grid-template-columns: minmax(0, 1fr); gap: 1rem; }
  .impact-card { flex-direction: row; align-items: center; gap: 1.25rem; padding: 1.5rem; }
  .impact-icon { margin-bottom: 0; flex: none; }
  .impact-number { font-size: 2.5rem; }
  .impact-label { margin-top: .25rem; font-size: 1rem; }
  .partners-track .logo-item { width: 9rem; height: 4.5rem; padding: .75rem 1rem; }
  .partner-logo.logo-image { max-height: 2.5rem; }
  .section-logos.is-partners .padding-section-small { padding-top: 3rem; padding-bottom: 2rem; }
  .button-row { flex-wrap: wrap; }
  .text-rich-text p, .text-rich-text li { font-size: 1rem; }
}
@media screen and (max-width: 479px) {
  .job-facts { grid-template-columns: 1fr; }
  .button-row .button { flex: 1 1 100%; }
  .impact-card { gap: 1rem; padding: 1.25rem; }
  .impact-icon { width: 3rem; height: 3rem; }
  .impact-number { font-size: 2rem; }
  .impact-label { font-size: .9375rem; min-width: 0; }
  .footer-bottom-component { gap: 1rem; }
}
.navbar-button-wrapper .button { white-space: nowrap; }
@media screen and (min-width: 992px) and (max-width: 1199px) { .navbar-button-wrapper .button.is-secondary { display: none; } .navbar-link { padding-left: .7rem; padding-right: .7rem; } .navbar-dropdown-toggle { padding-left: .7rem; padding-right: 2.2rem; } }
@media screen and (max-width: 991px) { .navbar-logo { width: 9.5rem; } .footer-logo { height: 2.5rem; } }
@media screen and (max-width: 479px) { .navbar-logo { width: 8.75rem; } }
/* utilities */
.sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }
.hp-field { position: absolute; left: -9999px; width: 1px; height: 1px; overflow: hidden; }
/* tighter vertical rhythm between sections */
.padding-section-large { padding-top: 4.5rem; padding-bottom: 4.5rem; }
.padding-section-medium { padding-top: 3.5rem; padding-bottom: 3.5rem; }
.section-impact .padding-section-medium { padding-top: 2rem; padding-bottom: 1rem; }
.section-logos.is-partners .padding-section-small { padding-top: 3.5rem; padding-bottom: 1.5rem; }
.section-home-services.is-latest-jobs > .padding-global > .container-large > .padding-section-large { padding-top: 3rem; padding-bottom: 3rem; }
.section-cta { padding-bottom: 3rem; }
/* footer: three columns, compact, no empty band below */
.footer .padding-section-medium { padding-top: 3.5rem; padding-bottom: 1.75rem; }
.footer .padding-bottom.padding-large { padding-bottom: 2rem; }
.footer .margin-top.margin-medium { margin-top: 0; }
.footer-bottom-component { border-top: 1px solid #e3eaf2; padding-top: 1.5rem; }
.footer-menu-wrapper.is-three { grid-template-columns: repeat(3, max-content); column-gap: 4rem; justify-content: end; }
.page-wrapper, .main-wrapper { min-height: 0; }
/* desktop services dropdown: two compact columns, never taller than the screen; also opens on hover */
@media screen and (min-width: 992px) {
  .navbar-dropdown-list.w--open, .navbar-dropdown-link:hover .navbar-dropdown-list { width: 38rem; padding: 1rem; }
  .navbar-dropdown-link:hover .navbar-dropdown-list { display: block; }
  .navbar-dropdown-list { max-height: calc(100vh - 5.5rem); overflow-y: auto; background-color: #fafafa; border-radius: 1rem; box-shadow: 0 18px 40px rgba(11, 45, 91, .12); }
  .navbar-dropdown-link-list { grid-template-columns: 1fr 1fr; grid-row-gap: .25rem; column-gap: .5rem; padding: 0; }
  .navbar-dropdown-links { padding: .75rem; border-radius: .6rem; transition: background-color .2s; }
  .navbar-dropdown-links:hover, .navbar-dropdown-links:focus-visible { background-color: #fff; }
  .navbar-dropdown-links .text-size-small { font-size: .875rem; line-height: 1.4; }
}
/* jobs page: toolbar + list / grid */
.jobs-toolbar { display: flex; justify-content: space-between; align-items: center; gap: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap; }
.jobs-count { font-weight: 600; margin: 0; }
.view-toggle { display: inline-flex; background-color: #fafafa; border: 1px solid #e3eaf2; border-radius: 10rem; padding: .25rem; }
.view-toggle-button { display: inline-flex; align-items: center; gap: .5rem; border: 0; background: transparent; padding: .5rem 1.1rem; border-radius: 10rem; font: inherit; font-weight: 600; color: #0B2D5B; cursor: pointer; }
.view-toggle-button img { width: 1.15rem; height: 1.15rem; }
.view-toggle-button.is-active { background-color: #fff; box-shadow: 0 2px 8px rgba(11, 45, 91, .12); }
.view-toggle-button:focus-visible { outline: 2px solid #1F6E6C; outline-offset: 2px; }
.services-component.is-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.services-component.is-grid .services-item { display: flex; flex-direction: column; gap: 1.25rem; padding: 2rem; }
.services-component.is-grid .services-item h2 { font-size: 1.5rem; }
/* job application form */
#apply.section-contact-form { display: block; min-height: 0; scroll-margin-top: 5rem; }
#apply .padding-section-large { padding-top: 1.5rem; }
.section-legal.is-job .padding-section-large { padding-bottom: 2rem; }
.apply-form { display: grid; grid-template-columns: 1fr 1fr; gap: 1.25rem; }
.apply-form .apply-span { grid-column: 1 / -1; }
.apply-form .form-field-wrapper { margin-bottom: 0; }
.cv-upload-input { position: absolute; width: 1px; height: 1px; opacity: 0; }
.cv-upload { display: flex; align-items: center; gap: 1rem; padding: 1.25rem 1.5rem; background-color: #fff; border: 2px dashed #b9cde3; border-radius: .6rem; cursor: pointer; transition: border-color .2s, background-color .2s; margin: 0; }
.cv-upload:hover, .cv-upload.is-drag { border-color: #D9A520; background-color: #F4F8FC; }
.cv-upload.has-file { border-style: solid; border-color: #D9A520; }
.cv-upload-input:focus-visible + .cv-upload, .cv-upload:focus-within { outline: 2px solid #1F6E6C; outline-offset: 2px; }
.cv-upload-icon { width: 2rem; height: 2rem; flex: none; }
.cv-upload-text { display: flex; flex-direction: column; min-width: 0; }
.cv-upload-name { font-weight: 600; overflow-wrap: anywhere; }
.cv-upload-hint { font-size: .875rem; color: #5B6B7D; }
.apply-form .button { width: 100%; }
/* newsletter in the "Looking for your next role?" banner */
.newsletter-block { max-width: 36rem; }
.newsletter-title { display: flex; align-items: center; gap: .6rem; font-weight: 700; font-size: 1.125rem; margin-bottom: .75rem; }
.newsletter-icon { width: 1.5rem; height: 1.5rem; }
.newsletter-form { display: flex; gap: .75rem; }
.newsletter-input { flex: 1; min-width: 0; border: 0; margin: 0; }
.newsletter-status { margin-top: .6rem; opacity: .85; }
.newsletter-status.is-error { opacity: 1; color: #ffd6d6; font-weight: 600; }
.cta-content .newsletter-block + .margin-top .button { margin-top: .25rem; }
/* blog share bar */
.share-bar { display: flex; align-items: center; flex-wrap: wrap; gap: .75rem 1rem; }
.share-label { font-weight: 600; font-size: .9375rem; color: #0B2D5B; }
.share-buttons { display: flex; flex-wrap: wrap; gap: .5rem; }
.share-button { width: 2.75rem; height: 2.75rem; border-radius: 10rem; background-color: #0B2D5B; border: 0; display: inline-flex; align-items: center; justify-content: center; cursor: pointer; transition: background-color .2s, transform .2s; padding: 0; }
.share-button img { width: 1.35rem; height: 1.35rem; }
.share-button:hover, .share-button:focus-visible { background-color: #D9A520; transform: translateY(-2px); }
.share-copied { font-size: .875rem; color: #1F6E6C; font-weight: 600; min-height: 1em; }
/* mobile / tablet navigation: centred menu */
@media screen and (max-width: 991px) {
  .navbar-menu-wrapper { text-align: center; }
  .navbar-menu { display: flex; flex-direction: column; align-items: center; width: 100%; }
  .navbar-link { text-align: center; width: 100%; }
  .navbar-dropdown-link { display: flex; flex-direction: column; align-items: center; text-align: center; }
  .navbar-dropdown-toggle { display: inline-flex; justify-content: center; position: relative; }
  .navbar-dropdown-list { width: 100%; }
  .navbar-dropdown-link-list { justify-items: start; width: max-content; max-width: 100%; margin: 0 auto; }
  .navbar-dropdown-links { grid-template-columns: max-content max-content; align-items: center; }
  .navbar-dropdown-content-wrapper { align-items: flex-start; text-align: left; }
  .navbar-button-wrapper { width: 100%; max-width: 22rem; margin-left: auto; margin-right: auto; align-items: stretch; }
  .padding-section-large { padding-top: 3.5rem; padding-bottom: 3.5rem; }
  .padding-section-medium { padding-top: 3rem; padding-bottom: 3rem; }
  .services-component.is-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .footer-menu-wrapper.is-three { column-gap: 2.5rem; }
}
@media screen and (max-width: 767px) {
  .padding-section-large { padding-top: 3rem; padding-bottom: 3rem; }
  .padding-section-medium { padding-top: 2.5rem; padding-bottom: 2.5rem; }
  .services-component.is-grid { grid-template-columns: minmax(0, 1fr); }
  .apply-form { grid-template-columns: 1fr; }
  .newsletter-form { flex-direction: column; }
  .footer-menu-wrapper.is-three { grid-template-columns: 1fr; justify-content: stretch; }
  .footer .padding-section-medium { padding-top: 2.5rem; padding-bottom: 1.5rem; }
  .jobs-toolbar { margin-bottom: 1rem; }
}
/* ===== Responsive & UI refinement pass ===== */
/* Typography: balanced headings, no orphans in paragraphs, long words never overflow on small screens */
h1, h2, h3, .heading-style-h3, .heading-style-h4-2, .heading-style-h5 { text-wrap: balance; overflow-wrap: break-word; }
p, li { text-wrap: pretty; }
/* Long-form content (articles, job descriptions, legal pages): readable measure and consistent lists */
.legal-content { max-width: 52rem; }
.legal-content .text-rich-text, .blog-post-content .text-rich-text { max-width: 46rem; }
.text-rich-text > :first-child { margin-top: 0; }
.text-rich-text h2, .text-rich-text h3 { margin-top: 2.25rem; margin-bottom: .75rem; }
.text-rich-text h2 + h3 { margin-top: 1rem; }
.text-rich-text p { margin-bottom: 1rem; }
.text-rich-text ul, .text-rich-text ol { padding-left: 1.4rem; margin: .25rem 0 1.5rem; }
.text-rich-text li { margin-bottom: .55rem; padding-left: .3rem; }
.text-rich-text li:last-child { margin-bottom: 0; }
.text-rich-text li::marker { color: #1F6E6C; font-weight: 600; }
.text-rich-text ul ul, .text-rich-text ol ol { margin-top: .5rem; margin-bottom: .5rem; }
.services-content-wrapper p { max-width: 46rem; }
/* Cards: equal-height rows with actions aligned along the bottom */
.home-services-item { display: flex; height: 100%; }
.home-services-item > .margin-top { margin-top: auto; padding-top: 1.5rem; }
.home-services-component { align-items: stretch; }
.blog-title-link h3, .blog-title-link h2 { text-wrap: balance; }
/* FAQ: square icon that never stretches; easier to tap */
.faq-icon { width: 1.5rem; height: 1.5rem; flex: none; object-fit: contain; margin-left: 1rem; }
.faq-question { min-height: 3.5rem; gap: .5rem; }
/* Job application panel: hidden until "Apply now" (id-level rule so it outranks the layout rule) */
.w-mod-js #apply[data-apply-panel]:not(.is-open) { display: none; }
/* Images: always scale proportionally inside their containers */
img { max-width: 100%; height: auto; }
.info-image-wrapper, .trust-image-wrapper, .story-lightbox-wrapper, .story-lightbox-wrapper > .lightbox { width: 100%; }  /* reserve space before photos load */
.image, .lightbox-image, .blog-image, .blog-featured-image, .blog-post-image { object-fit: cover; }
/* Small laptops / tablet landscape */
@media screen and (min-width: 992px) and (max-width: 1279px) {
  .approach-list { grid-template-columns: 1fr; grid-row-gap: 1.5rem; }
  .approach-component { grid-column-gap: 3.5rem; }
  .home-header-component { padding: 3rem; }
  .info-component, .story-component, .why-component, .trust-component { grid-column-gap: 3.5rem; }
}
/* Tablets */
@media screen and (max-width: 991px) {
  .section-contact-form { min-height: 0; align-items: flex-start; padding-top: 2rem; }
  .blog-post-header { grid-row-gap: 2rem; }
  .legal-content { max-width: none; }
}
/* Phones */
@media screen and (max-width: 767px) {
  .blog-featured-item { grid-template-columns: 1fr; }
  .blog-featured-content-wrapper { padding: 1.5rem 0 0; }
  .blog-featured-image-wrapper { aspect-ratio: 3 / 2; }
  .blog-featured-image { height: 100%; }
  /* comfortable touch targets */
  .footer-link { display: inline-flex; align-items: center; min-height: 44px; padding-top: 0; padding-bottom: 0; }
  .footer-link-list { row-gap: 0; }
  .arrow-link { min-height: 44px; align-items: center; align-content: center; }
  .navbar-link, .navbar-dropdown-toggle { min-height: 48px; }
  .navbar-dropdown-links { min-height: 48px; }
  .button { min-height: 48px; display: inline-flex; align-items: center; justify-content: center; }
  .form-input { min-height: 48px; font-size: 1rem; }
  .home-services-item > .margin-top { padding-top: 1rem; }
  .text-rich-text h2, .text-rich-text h3 { margin-top: 1.75rem; }
}
@media screen and (max-width: 374px) {
  .padding-global { padding-left: 1rem; padding-right: 1rem; }
  .home-header-component { padding: 3rem 1.25rem 1.75rem; }
  .button { padding-left: 1.25rem; padding-right: 1.25rem; }
  .services-item, .home-services-item { padding-left: 1.25rem; padding-right: 1.25rem; }
  .partners-track .logo-item { width: 8rem; }
}
/* Large desktops and 27–32" monitors: wider canvas and proportionally larger type (everything is rem-based) */
@media screen and (min-width: 1680px) {
  html { font-size: 17px; }
  .container-large { max-width: 84rem; }
}
@media screen and (min-width: 2200px) {
  html { font-size: 18px; }
}

/* Danhier: logo, map, sticky mobile CTA, WhatsApp button, cookie notice */
.navbar-logo { width: 13.5rem; }
.footer-logo { height: 3rem; }
.map-embed { margin-top: 1.5rem; border-radius: .4rem; overflow: hidden; aspect-ratio: 16 / 10; background: #eef2f7; }
.map-embed iframe { width: 100%; height: 100%; border: 0; display: block; }
.contact-extras p { margin-top: .75rem; }
.contact-extras a { color: #1F6E6C; font-weight: 600; }
.share-bar .button-row { display: flex; flex-wrap: wrap; gap: .75rem; }
.text-rich-text a { color: #1F6E6C; }
body { padding-bottom: 3.5rem; }
.cta-bar { position: fixed; left: 0; right: 0; bottom: 0; z-index: 900; display: grid; grid-template-columns: repeat(3, 1fr); background: #071E3D; border-top: 2px solid #D9A520; }
.cta-bar a { color: #fff; text-decoration: none; text-align: center; font-weight: 600; font-size: .9rem; min-height: 3.5rem; display: flex; align-items: center; justify-content: center; }
.cta-bar a:last-child { background: #D9A520; color: #071E3D; }
.wa-float { display: none; }
@media (min-width: 992px) {
  body { padding-bottom: 0; }
  .cta-bar { display: none; }
  .wa-float { display: flex; position: fixed; right: 1.5rem; bottom: 1.5rem; z-index: 900; width: 3.5rem; height: 3.5rem; border-radius: 50%; background: #1F7A4D; color: #fff; align-items: center; justify-content: center; box-shadow: 0 8px 24px rgba(11, 45, 91, .25); }
}
.cookie-notice { position: fixed; left: .75rem; right: .75rem; bottom: 4.25rem; z-index: 950; background: #fff; border: 1px solid #dde2e9; border-radius: .5rem; box-shadow: 0 8px 28px rgba(11, 45, 91, .15); padding: 1rem 1.25rem; }
.cookie-notice[hidden] { display: none; }
.cookie-notice .button-row { display: flex; flex-wrap: wrap; gap: .5rem; margin-top: .75rem; }
.cookie-notice .button { padding: .6rem 1rem; font-size: .9rem; }
@media (min-width: 992px) { .cookie-notice { left: 1.5rem; right: auto; bottom: 1.5rem; max-width: 26rem; } }
'''
    with open(os.path.join(OUT, 'css', 'belgrade.css'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(css)

FMC_JS = r'''/* Danhier & Co. – small site helpers (no dependencies). */
(function () {
  // Forms (contact, job application, newsletter) are sent to the PHP handlers in /api.
  // The contact form falls back to the visitor's email app if the handler cannot be reached.
  var mailtoFallback = function (form, data) {
    var lines = [];
    data.forEach(function (v, k) { if (typeof v === 'string' && v && ['Checkbox', 'website'].indexOf(k) < 0) lines.push(k.replace(/-/g, ' ') + ': ' + v); });
    var subject = 'Website enquiry' + (data.get('Service') ? ' – ' + data.get('Service') : '');
    window.location.href = 'mailto:' + form.getAttribute('data-mailto') + '?subject=' + encodeURIComponent(subject) +
      '&body=' + encodeURIComponent(lines.join('\n'));
  };
  Array.prototype.forEach.call(document.querySelectorAll('form[data-endpoint]'), function (form) {
    form.setAttribute('novalidate', '');
    form.addEventListener('submit', function (e) {
      e.preventDefault(); e.stopImmediatePropagation();
      var newsletter = form.hasAttribute('data-newsletter');
      var status = newsletter ? form.parentNode.querySelector('.newsletter-status') : null;
      var wrap = form.parentNode, done = wrap.querySelector('.w-form-done'), fail = wrap.querySelector('.w-form-fail');
      var failText = fail ? fail.querySelector('div') : null, failDefault = failText ? (failText.getAttribute('data-default') || failText.textContent) : '';
      if (failText) failText.setAttribute('data-default', failDefault);
      var showError = function (msg) {
        if (newsletter && status) { status.textContent = msg; status.classList.add('is-error'); return; }
        if (fail) { if (failText) failText.textContent = msg || failDefault; fail.style.display = 'block'; fail.setAttribute('role', 'alert'); }
      };
      if (fail) fail.style.display = 'none';
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var file = form.querySelector('input[type=file]'), max = parseInt(form.getAttribute('data-max-file') || '0', 10);
      if (file && file.files[0]) {
        if (max && file.files[0].size > max) { showError('Your CV is too large. The maximum size is 5 MB.'); return; }
        if (!/\.(pdf|docx?)$/i.test(file.files[0].name)) { showError('Please upload your CV as a PDF, DOC or DOCX file.'); return; }
      }
      var btn = form.querySelector('[type=submit]'), label = btn ? (btn.value || btn.textContent) : '';
      var busy = function (on) { if (!btn) return; btn.disabled = on; if (btn.tagName === 'INPUT') btn.value = on ? (btn.getAttribute('data-wait') || 'Sending…') : label; else btn.textContent = on ? 'Sending…' : label; };
      var data = new FormData(form);
      busy(true);
      fetch(form.getAttribute('data-endpoint'), { method: 'POST', body: data, headers: { 'Accept': 'application/json' } })
        .then(function (r) { return r.json().catch(function () { return { ok: false, unavailable: true }; }).then(function (j) { j.status = r.status; return j; }); })
        .then(function (j) {
          busy(false);
          if (j.ok) {
            if (newsletter) { form.reset(); if (status) { status.classList.remove('is-error'); status.textContent = j.already ? 'You are already subscribed. Thank you!' : 'Thank you! You are now subscribed to job alerts.'; } return; }
            form.style.display = 'none'; if (done) { done.style.display = 'block'; done.setAttribute('role', 'status'); done.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
            return;
          }
          if ((j.unavailable || j.status === 404 || j.status === 405) && form.hasAttribute('data-mailto')) { mailtoFallback(form, data); return; }
          showError(j.error);
        })
        .catch(function () {
          busy(false);
          if (form.hasAttribute('data-mailto')) { mailtoFallback(form, data); return; }
          showError('');
        });
    }, true);
  });

  // CV upload: show the chosen file name; support drag and drop onto the upload box.
  Array.prototype.forEach.call(document.querySelectorAll('.cv-upload-input'), function (input) {
    var box = document.querySelector('label.cv-upload[for="' + input.id + '"]'), name = box && box.querySelector('[data-cv-name]');
    var update = function () { if (name) name.textContent = input.files[0] ? input.files[0].name : 'Choose a file or drag it here'; if (box) box.classList.toggle('has-file', !!input.files[0]); };
    input.addEventListener('change', update);
    if (box) {
      ['dragenter', 'dragover'].forEach(function (ev) { box.addEventListener(ev, function (e) { e.preventDefault(); box.classList.add('is-drag'); }); });
      ['dragleave', 'drop'].forEach(function (ev) { box.addEventListener(ev, function (e) { e.preventDefault(); box.classList.remove('is-drag'); }); });
      box.addEventListener('drop', function (e) { if (e.dataTransfer && e.dataTransfer.files.length) { input.files = e.dataTransfer.files; update(); } });
    }
  });

  // Job pages: "Apply now" reveals the application form.
  var panel = document.querySelector('[data-apply-panel]');
  var openApply = function (focus) {
    if (!panel) return;
    panel.classList.add('is-open');
    var nav = document.querySelector('.navbar'), offset = (nav ? nav.getBoundingClientRect().height : 0) + 8;
    window.scrollTo({ top: panel.getBoundingClientRect().top + window.pageYOffset - offset, behavior: 'smooth' });
    if (focus) { var first = panel.querySelector('input:not([type=hidden])'); if (first) setTimeout(function () { first.focus({ preventScroll: true }); }, 500); }
  };
  Array.prototype.forEach.call(document.querySelectorAll('[data-apply-open]'), function (a) {
    // capture phase + stopPropagation: Webflow's own same-page anchor scrolling would otherwise override the offset
    a.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); openApply(true); if (history.replaceState) history.replaceState(null, '', '#apply'); }, true);
  });
  if (panel && window.location.hash === '#apply') openApply(false);

  // Contact page: preselect the topic from ?topic=post-a-job
  var qs = new URLSearchParams(window.location.search), svc = document.getElementById('Service'), segSel = document.getElementById('Segment');
  if (svc && qs.get('topic')) svc.value = qs.get('topic');
  if (segSel && qs.get('segment')) { var o = segSel.querySelector('option[data-slug="' + qs.get('segment') + '"]'); if (o) segSel.value = o.value; }

  // WhatsApp click-to-chat with a message prefilled for the current page.
  var h1 = document.querySelector('h1'), pageName = h1 ? h1.textContent.replace(/\s+/g, ' ').trim() : document.title;
  var waText = 'Hello Danhier & Co., I found your website (' + pageName + ') and would like to know more.';
  Array.prototype.forEach.call(document.querySelectorAll('[data-wa-link]'), function (a) {
    var base = a.getAttribute('href').split('?')[0];
    a.setAttribute('href', base + '?text=' + encodeURIComponent(waText)); a.setAttribute('target', '_blank'); a.setAttribute('rel', 'noopener');
  });

  // Cookie notice: analytics load only after consent.
  var loadAnalytics = function () { /* [ANALYTICS: paste the GA4 or Plausible loader here] */ };
  var notice = document.getElementById('cookie-notice'), consent = null;
  try { consent = localStorage.getItem('dc-consent'); } catch (err) {}
  if (notice && !consent) notice.hidden = false;
  if (consent === 'yes') loadAnalytics();
  Array.prototype.forEach.call(document.querySelectorAll('[data-consent]'), function (btn) {
    btn.addEventListener('click', function () {
      var v = btn.getAttribute('data-consent'); try { localStorage.setItem('dc-consent', v); } catch (err) {}
      if (notice) notice.hidden = true; if (v === 'yes') loadAnalytics();
    });
  });

  // Blog posts: copy the article link.
  Array.prototype.forEach.call(document.querySelectorAll('[data-copy-link]'), function (b) {
    b.addEventListener('click', function () {
      var msg = document.querySelector('[data-copied]'), url = b.getAttribute('data-copy-link');
      var done = function () { if (msg) { msg.textContent = 'Link copied'; setTimeout(function () { msg.textContent = ''; }, 2500); } };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { window.prompt('Copy this link:', url); });
      else window.prompt('Copy this link:', url);
    });
  });

  // Jobs page: list / grid view (remembered on this device).
  var jobsList = document.getElementById('jobs-list');
  var setView = function (v) {
    if (!jobsList) return;
    jobsList.classList.toggle('is-grid', v === 'grid');
    Array.prototype.forEach.call(document.querySelectorAll('[data-view]'), function (b) {
      var on = b.getAttribute('data-view') === v; b.classList.toggle('is-active', on); b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    try { localStorage.setItem('dc-view', v); } catch (err) {}
  };
  Array.prototype.forEach.call(document.querySelectorAll('[data-view]'), function (b) {
    b.addEventListener('click', function () { setView(b.getAttribute('data-view')); });
  });
  if (jobsList) { var saved = null; try { saved = localStorage.getItem('dc-view'); } catch (err) {} setView(saved === 'grid' ? 'grid' : 'list'); }

  // Vacancies: hide jobs whose closing date has passed; filters on the jobs page; closed notice on job pages.
  var today = new Date(); today.setHours(0, 0, 0, 0);
  var expired = function (iso) { if (!iso) return false; return new Date(iso + 'T23:59:59') < today; };
  Array.prototype.forEach.call(document.querySelectorAll('[data-job]'), function (el) {
    if (expired(el.getAttribute('data-deadline'))) { el.setAttribute('data-expired', ''); el.style.display = 'none'; }
  });
  var refreshEmpty = function () {
    Array.prototype.forEach.call(document.querySelectorAll('[data-jobs-list]'), function (list) {
      var visible = list.querySelectorAll('[data-job]:not([data-expired]):not([data-filtered])').length;
      var empty = document.querySelector(list.getAttribute('data-jobs-list'));
      if (empty) empty.style.display = visible ? 'none' : 'block';
      var count = document.querySelector('[data-jobs-count]');
      if (count && list.id === 'jobs-list') { var noun = count.getAttribute('data-noun') || 'item'; count.textContent = visible + ' ' + noun + (visible === 1 ? '' : 's'); }
    });
  };
  var fType = document.getElementById('job-type-filter'), fInd = document.getElementById('job-industry-filter'), fKey = document.getElementById('job-keyword-filter');
  var applyFilters = function () {
    var t = fType ? fType.value : '', i = fInd ? fInd.value : '', k = fKey ? fKey.value.trim().toLowerCase() : '';
    Array.prototype.forEach.call(document.querySelectorAll('[data-job]'), function (el) {
      var ok = (!t || el.getAttribute('data-type') === t) && (!i || (el.getAttribute('data-industry') || '').split('|').indexOf(i) > -1) &&
               (!k || el.textContent.toLowerCase().indexOf(k) > -1);
      if (ok) { el.removeAttribute('data-filtered'); if (!el.hasAttribute('data-expired')) el.style.display = ''; }
      else { el.setAttribute('data-filtered', ''); el.style.display = 'none'; }
    });
    refreshEmpty();
  };
  [fType, fInd].forEach(function (f) { if (f) f.addEventListener('change', applyFilters); });
  if (fKey) fKey.addEventListener('input', applyFilters);
  var params = new URLSearchParams(window.location.search);
  if (fKey && params.get('q')) fKey.value = params.get('q');
  if (fType && params.get('type')) fType.value = params.get('type');
  if (fInd && params.get('industry')) fInd.value = params.get('industry');
  if (document.getElementById('job-filters') && (params.get('q') || params.get('type') || params.get('industry'))) applyFilters();
  var filterForm = document.getElementById('job-filters');
  if (filterForm) filterForm.addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); applyFilters(); }, true);
  refreshEmpty();
  var detail = document.querySelector('[data-job-detail]');
  if (detail && expired(detail.getAttribute('data-deadline'))) {
    Array.prototype.forEach.call(document.querySelectorAll('[data-job-closed]'), function (n) { n.style.display = 'block'; });
    Array.prototype.forEach.call(document.querySelectorAll('[data-job-open]'), function (n) { n.style.display = 'none'; });
  }

  // Impact numbers: live count of open vacancies, and a short count-up when the numbers come into view.
  Array.prototype.forEach.call(document.querySelectorAll('[data-live-jobs]'), function (el) {
    var open = el.getAttribute('data-live-jobs').split(',').filter(function (d) { return d && !expired(d); }).length;
    if (open > 0) el.setAttribute('data-count', String(open));
  });
  var counters = document.querySelectorAll('[data-count]');
  var fmt = function (n) { return n.toLocaleString('en-GB') + '+'; };
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  Array.prototype.forEach.call(counters, function (el) { el.textContent = fmt(parseInt(el.getAttribute('data-count'), 10)); });
  if (counters.length && 'IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        var el = en.target, target = parseInt(el.getAttribute('data-count'), 10), t0 = null;
        var step = function (ts) {
          if (!t0) t0 = ts;
          var k = Math.min((ts - t0) / 1400, 1), eased = 1 - Math.pow(1 - k, 3);
          el.textContent = fmt(Math.round(target * eased));
          if (k < 1) window.requestAnimationFrame(step);
        };
        window.requestAnimationFrame(step);
      });
    }, { threshold: 0.4 });
    Array.prototype.forEach.call(counters, function (el) { io.observe(el); });
  }

  // Safety net: a Webflow entrance animation that has not run after an element has been on screen
  // for 1.2 s (e.g. sections close to the bottom of the page) is completed so content is never hidden.
  if ('IntersectionObserver' in window) {
    var hidden = Array.prototype.filter.call(document.querySelectorAll('[data-w-id]'), function (el) { return !el.closest('.navbar'); });
    var watch = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        setTimeout(function () {
          if (parseFloat(getComputedStyle(el).opacity) < 0.1) { el.style.transition = 'opacity .6s ease, transform .6s ease'; el.style.opacity = '1'; el.style.transform = 'none'; }
          watch.unobserve(el);
        }, 1200);
      });
    }, { threshold: 0.05 });
    hidden.forEach(function (el) { watch.observe(el); });
  }

  // Insights: show articles in pages of N with a "Load more" button.
  Array.prototype.forEach.call(document.querySelectorAll('[data-paginate]'), function (list) {
    var n = parseInt(list.getAttribute('data-paginate'), 10), items = list.children, btn = document.querySelector('[data-load-more]');
    var shown = n;
    var render = function () {
      for (var j = 0; j < items.length; j++) items[j].style.display = j < shown ? '' : 'none';
      if (btn) btn.parentNode.style.display = shown >= items.length ? 'none' : '';
    };
    if (btn) btn.addEventListener('click', function () { shown += n; render(); });
    render();
  });
})();
'''


def write_static():
    with open(os.path.join(OUT, 'js', 'fmc.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(FMC_JS)
    urls = '\n'.join(
        f'  <url><loc>{C.SITE_URL}/{"" if pth == "index.html" else pth}</loc><lastmod>2026-11-17</lastmod><priority>{pr}</priority></url>'
        for pth, pr in WRITTEN if pr)
    with open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    with open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'User-agent: *\nAllow: /\nDisallow: /404.html\nDisallow: /_site_tools/\nDisallow: /api/\n\nSitemap: {C.SITE_URL}/sitemap.xml\n')

def clean_template_leftovers():
    for rel in ['blog.html', '401.html', 'post', 'service', 'resources']:
        pth = os.path.join(OUT, rel)
        if os.path.isdir(pth): shutil.rmtree(pth)
        elif os.path.exists(pth): os.remove(pth)
    img = os.path.join(OUT, 'images')
    for f in os.listdir(img):
        if 'pexels-' in f or 'belgrade' in f.lower() or 'loremIpsum' in f:
            os.remove(os.path.join(img, f))

def add_skip_links():
    for pth, _ in WRITTEN:
        full = os.path.join(OUT, pth)
        html = open(full, encoding='utf-8').read()
        if 'skip-link' in html or '<main class="main-wrapper">' not in html:
            continue
        html = html.replace('<body>', '<body><a class="skip-link" href="#main-content">Skip to main content</a>', 1)
        # the first section after the navbar is the main content target
        html = re.sub(r'(</div></div></div>)(<(header|section|div) class="(section-[a-z-]+))', r'\1<span id="main-content"></span>\2', html, count=1)
        open(full, 'w', encoding='utf-8', newline='\n').write(html)

if __name__ == '__main__':
    for d in ('jobs', 'insights', 'packages', 'who-we-serve'):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
    for f in ('careers.html', 'jobs.html', 'insights.html', 'api/apply.php', 'api/subscribe.php'):
        if os.path.exists(os.path.join(OUT, f)): os.remove(os.path.join(OUT, f))
    shutil.rmtree(os.path.join(OUT, 'images', 'partners'), ignore_errors=True)
    for f in os.listdir(os.path.join(OUT, 'images')):
        if f.startswith(('fmc-', 'frank-')): os.remove(os.path.join(OUT, 'images', f))
    old = os.path.join(OUT, 'services')
    for f in os.listdir(old): os.remove(os.path.join(old, f))
    copy_brand_assets()
    write_icons()
    write_css()
    build_home(); build_about(); build_services()
    for slug in C.SERVICES: build_service(slug)
    build_segments()
    for i in range(len(C.SEGMENTS)): build_segment(i)
    build_packages()
    for k in C.PACKAGES: build_package(k)
    build_contact()
    build_legal('privacy-policy.html', 'Privacy & Data Protection', f'How {C.COMPANY} collects, uses and protects personal data in South Sudan and Kenya.', PRIVACY)
    build_legal('terms-of-service.html', 'Terms of Service', f'Terms of use for the {C.COMPANY} website.', TERMS)
    build_404()
    clean_template_leftovers()
    write_static()
    print('done:', len(WRITTEN), 'pages')
