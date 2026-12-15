"""Lists visible text in the built site that is identical to text in the original template."""
import glob, os, re
from bs4 import BeautifulSoup
HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, HERE)
from paths import SITE
def texts(f):
    s = BeautifulSoup(open(f, encoding='utf-8', errors='replace').read(), 'html.parser')
    for t in s(['script', 'style']): t.decompose()
    out = {x.strip() for x in s.find_all(string=True) if len(x.strip()) > 3}
    for el in s.find_all(['img']): out.add('ALT:' + (el.get('alt') or ''))
    out.add('TITLE:' + (s.title.string if s.title else ''))
    return out
tpl = set()
for f in glob.glob(os.path.join(HERE, 'template_original', '**', '*.html'), recursive=True): tpl |= texts(f)
allowed = {'Get in touch', 'Read more', 'View all', 'Services', 'Contact us', 'Explore', 'Privacy Policy', 'Send message',
           'Select one...', 'Related Articles', 'More Services', 'Our Services', 'Mission and Values', 'Page Not Found', 'About us',
           'Contact', 'Careers', 'Insights', 'Terms of Service', 'Your email', 'Your phone number', 'Your first name', 'ALT:'}
for f in sorted(p for p in glob.glob(os.path.join(SITE, '**', '*.html'), recursive=True) if '_site_tools' not in p):
    same = sorted((texts(f) & tpl) - allowed)
    if same: print(os.path.relpath(f, os.path.join(HERE, '..')), same)
print('scan done')
