"""C01 static artifact checks; not browser, visual or accessibility qualification."""
from html.parser import HTMLParser
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
class Scan(HTMLParser):
    def __init__(self):super().__init__();self.ids=set();self.pages=set();self.external=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids,a['id']
            self.ids.add(a['id'])
        if 'data-page' in a:self.pages.add(a['data-page'])
        for key in ('src','href'):
            if a.get(key,'').startswith(('https:','http:','//')):self.external.append(a[key])
def main():
    html=(ROOT/'prototype/index.html').read_text(encoding='utf-8')
    p=Scan();p.feed(html)
    assert p.pages=={'nation','council','election'} and p.pages<=p.ids
    assert not p.external,p.external
    t=json.loads((ROOT/'tokens.json').read_text())
    assert all(v in html for v in t['colors'].values() if v!='#88b4cc' or v in html)
    a=json.loads((ROOT/'asset-register.json').read_text())
    assert all((ROOT/v['path'].split('#')[0]).is_file() and not v['final'] for v in a['assets'])
    assert 'prefers-reduced-motion' in html and 'aria-live' in html
    print('C01 editable concept inventory verified, not accepted')
if __name__=='__main__':main()
