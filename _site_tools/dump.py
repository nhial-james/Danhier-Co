import sys
from bs4 import BeautifulSoup
for f in sys.argv[1:]:
    s=BeautifulSoup(open(f,encoding='utf-8').read(),'html.parser')
    print('#####',f, '| title:',s.title.string)
    main=s.find('main')
    for nav in main.select('.navbar, .footer'): nav.decompose()
    def walk(el,d=0):
        for c in el.children:
            if getattr(c,'name',None) is None:
                t=c.strip()
                if t: print('  '*min(d,6)+'"'+t[:90]+'"')
                continue
            if c.name in('script','style'):continue
            cls='.'.join(c.get('class',[]))
            ex=''
            if c.name=='img': ex=' '+c.get('src','')[7:40]
            if c.name=='a': ex=' ->'+str(c.get('href'))
            if c.name=='input': ex=f" name={c.get('name')} type={c.get('type')} ph={c.get('placeholder')}"
            if c.name in('img','a','h1','h2','h3','h4','form','input','textarea','select','section','header') or c.name=='section':
                print('  '*min(d,6)+f'<{c.name} {cls}{ex}>')
            walk(c,d+1)
    walk(main)
