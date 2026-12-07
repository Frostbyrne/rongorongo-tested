"""Build data/lunar_calendars.json from the parsed Valerio et al. S1 tables
(parse_valerio_s1.py output) + S2 normalized forms.

usage: python3 -I build_lunar_calendars.py s1parsed.json out.json
nights          = authors' corrected/phonological transcription (last text column of S1)
nights_original = spelling as printed in the primary source (first S1 column)
normalized      = S2 Dataset forms (the analysis coding), same order
Rows the authors excluded ('-' in S1, absent from S2) are dropped.
"""
import json, re, sys

d = json.load(open(sys.argv[1], encoding='utf-8'))
CULT = {'AUSTR': 'Raivavae (Austral Is.)', 'HAW': 'Hawaiian', 'MAO': 'Maori (Aotearoa/NZ)', 'MGV': 'Mangarevan',
        'MORI': 'Moriori (Chatham Is.)', 'MRQ': 'Marquesan', 'NCOOK': 'Northern Cook Is.', 'SCOOK': 'Southern Cook Is.',
        'RPN': 'Rapanui', 'TAH': 'Tahitian (Society Is.)', 'TUA': 'Tuamotuan'}
PREFIX = re.compile(r'^(\(manuscript forms\)\s*)?(\(according to Hiroa 1932\)\s*)?(\(This paper\)\s*)?(transcription\s+)?')
FIX = {  # manual corrections of PDF-layout merges, checked against S1.txt
    ('AUSTR_RAI', 22): 'Haʔaoti o Te ʔOre ʔOre', ('AUSTR_RAI', 23): 'Tangaroa Tahi / Mua Tangaroa',
    ('SCOOK_RARO1', 29): 'O Mutu', ('SCOOK_RARO1', 30): 'Otireo / Otire o [ʔ]Avaiki',
    ('RPN3', 1): '(Oari?)', ('RPN3', 2): 'Ohiro (new moon)',
}
URL = 'https://doi.org/10.1371/journal.pone.0353287'
out = []
for L in d['lists']:
    lab = L['label']
    rows = [r for r in L['rows'] if r['night_index'] is not None]
    nights, orig = [], []
    for r in rows:
        cols = [PREFIX.sub('', c).strip() for c in r['cols']]
        n = FIX.get((lab, r['night_index']), cols[-1] if cols else '')
        o = cols[0] if cols else ''
        if (lab, r['night_index']) in FIX and len(cols) <= 1: o = n
        nights.append(n); orig.append(o)
    hdr = re.sub(r'^List \d+: ', '', L['header']).strip()
    out.append({
        'culture': CULT[re.match(r'[A-Z]+', lab).group()],
        'label': lab,
        'source': f'Valerio, Tamburini & Corazza 2026, PLOS ONE 21(7) e0353287, S1 Appendix list "{lab}": {hdr} [S1 header text truncated; full citation in S1 Appendix]',
        'url': URL,
        'data_url': 'https://zenodo.org/records/20702913 (POLYLUNAR.zip, EPolyCal_dataset.csv = S2 Dataset)',
        'nights': nights,
        'nights_original': orig,
        'normalized': [r['normalized'] for r in rows],
    })
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for e in out:
    print(f"{e['label']:22s} {len(e['nights']):2d}  {' / '.join(e['nights'][:3])} ... {e['nights'][-1]}")
