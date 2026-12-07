"""Parse Table 1 (raw night names, 4 lists) from the arXiv 2512.17525v1 HTML."""
import sys, json
from html.parser import HTMLParser

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.tables=[]; s.depth=0; s.row=None; s.cell=None
    def handle_starttag(s,t,a):
        if t=='table': s.depth+=1; s.tables.append([])
        elif t=='tr' and s.depth: s.row=[]
        elif t in('td','th') and s.row is not None: s.cell=''
    def handle_endtag(s,t):
        if t=='table': s.depth-=1
        elif t=='tr' and s.row is not None: s.tables[-1].append(s.row); s.row=None
        elif t in('td','th') and s.cell is not None: s.row.append(' '.join(s.cell.split())); s.cell=None
    def handle_data(s,d):
        if s.cell is not None: s.cell+=d

p=P(); p.feed(open(sys.argv[1],encoding='utf-8').read())
for i,t in enumerate(p.tables):
    if any('Tireo' in c for r in t for c in r):
        json.dump(t,sys.stdout,ensure_ascii=False,indent=0); break
