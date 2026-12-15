"""Checks every local href/src/srcset in the site resolves to a file, and flags leftovers."""
import re, os, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import SITE
os.chdir(SITE)
bad = []; ext = set()
for f in sorted(p for p in glob.glob('**/*.html', recursive=True) if not p.replace(os.sep, '/').startswith('_site_tools/')):
    t = open(f, encoding='utf-8').read()
    base = os.path.dirname(f)
    for attr, val in re.findall(r'\s(href|src|srcset)="([^"]*)"', t):
        parts = [x.strip().split(' ')[0] for x in val.split(',')] if attr == 'srcset' else [val]
        for u in parts:
            if not u or u.startswith(('mailto:', 'tel:', 'data:', 'javascript:')): continue
            if u.startswith('http'): ext.add(u.split('?')[0]); continue
            if u.startswith('#'):
                if u != '#' and f'id="{u[1:]}"' not in t: bad.append((f, 'missing anchor', u))
                if u == '#': bad.append((f, 'dead # link', u))
                continue
            path = u.split('#')[0].split('?')[0]
            p = os.path.normpath(path.lstrip('/') if path.startswith('/') else os.path.join(base, path))
            if not os.path.exists(p): bad.append((f, 'missing', u))
    for word in ['Belgrade', 'Lorem', 'lorem ipsum', 'Acme', 'John Doe', 'Lisa Berger', '+1 234', 'hello@', 'facebbok', '�']:
        if word in t: bad.append((f, 'leftover', word))
for b in bad: print(*b)
print('problems:', len(bad))
print('external:', *sorted(ext), sep='\n  ')
