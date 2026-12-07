"""Parse kohaumotu.org Rongorongo XML (Barthel/CEIPP codes) into data/corpus.json.
Each glyph: code as given (e.g. '602s?', '090'), base = 3-digit Barthel number, link to the next glyph
('-' separate, '.' ligature/joined, ':' stacked/other), uncertain flag."""
import sys, os, re, json
import xml.etree.ElementTree as ET
raw, out = sys.argv[1], sys.argv[2]
corpus = {}
for f in sorted(os.listdir(raw)):
    if not f.endswith('.xml'): continue
    try: root = ET.parse(os.path.join(raw, f)).getroot()
    except ET.ParseError as e:
        print('skip', f, e); continue
    for tab in root.iter('tablet'):
        code = tab.findtext('tablet-code'); name = tab.findtext('tablet-name')
        lines = []
        for side in tab.iter('side'):
            sc = side.findtext('side-code') or ''
            for line in side.iter('line'):
                gl = []
                for g in line.iter('glyph'):
                    c = (g.findtext('code/ceipp') or '').strip()
                    m = re.match(r'(\d{3})', c)
                    gl.append({'code': c, 'base': m.group(1) if m else None, 'link': (g.findtext('link') or '').strip(),
                               'uncertain': '?' in c})
                lines.append({'id': f'{code}{sc}{line.findtext("line-code")}', 'glyphs': gl})
        corpus[code] = {'name': name, 'lines': lines}
json.dump(corpus, open(out, 'w'), indent=0)
for k, v in corpus.items():
    n = sum(len(l['glyphs']) for l in v['lines'])
    print(k, v['name'], len(v['lines']), n)
