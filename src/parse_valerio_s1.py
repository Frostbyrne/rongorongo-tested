"""Parse the night-name tables of Valerio, Tamburini & Corazza (PLOS ONE 2026,
e0353287) S1 Appendix (pdftotext -layout text) into per-list rows aligned
with the S2 Dataset normalized forms.

usage: python3 -I parse_valerio_s1.py S1.txt S2_Dataset.csv out.json
Anchoring: within each list's table, a line whose last cell equals the next
expected S2 normalized form is that night's row ('-' rows = dropped nights).
Unanchored lines are merged into the nearest anchor; ties are resolved toward
the anchor whose own line has an empty cell at that column, else reported.
"""
import csv, json, re, sys

txt = open(sys.argv[1], encoding='utf-8').read().split('\n')
rows = list(csv.reader(open(sys.argv[2], encoding='utf-8-sig')))
labels = rows[0][1:]
norm = {lab: [r[j + 1] for r in rows[1:] if r[j + 1].strip()] for j, lab in enumerate(labels)}
starts = [i for i, l in enumerate(txt) if re.match(r'^\f?List \d+: ', l)]
starts.append(next(i for i, l in enumerate(txt) if 'S1B. Index of forms' in l))

def cells(line):
    return [(m.start(), m.group()) for m in re.finditer(r'\S+(?: {1,2}\S+)*', line.replace('\f', ' '))]

out, issues = [], []
for si in range(len(starts) - 1):
    sec = txt[starts[si]:starts[si + 1]]
    head = sec[0].replace('\f', '')
    short = re.search(r'List (\d+): (\S+)', head).group(2).rstrip(':')
    full = [l for l in labels if l == short or l.startswith(short + '_')]
    lab = full[0]; exp = norm[lab]
    # table start: the last anchor search; find line where exp[0] is last cell
    anchors, i = [], 0
    lines = [cells(l) for l in sec]
    for k, c in enumerate(lines):
        if not c: continue
        if i < len(exp) and c[-1][1] == exp[i] and c[-1][0] > 25:
            anchors.append((k, i)); i += 1
        elif i < len(exp) and anchors and re.fullmatch(str(i + 1), c[0][1]) and c[0][0] < 25 and len(c) >= 3 and c[-1][1] != '-':
            issues.append(f'{lab}: night {i+1} S1 normalized {c[-1][1]!r} != S2 {exp[i]!r} (accepted by row number)')
            anchors.append((k, i)); i += 1
        elif c[-1][1] == '-' and anchors and c[-1][0] > 25:
            anchors.append((k, None))
    if i != len(exp):
        issues.append(f'{lab}: anchored {i}/{len(exp)}; stuck at {exp[i]!r}')
    if not anchors: continue
    k0, k1 = anchors[0][0], anchors[-1][0]
    akeys = [a[0] for a in anchors]
    recs = {k: {'idx': ix, 'parts': [(k, p, t) for p, t in lines[k][:-1]]} for k, ix in anchors}
    # unanchored lines in [k0-3, k1+3]
    for k in range(max(0, k0 - 3), min(len(lines), k1 + 4)):
        if k in recs or not lines[k]: continue
        c = lines[k]
        if len(c) == 1 and re.fullmatch(r'\d+', c[0][1]) and c[0][0] > 20: continue  # page number
        if k < k0 and k0 - k > 1: continue
        if re.search(r'Original|Normali[sz]ed|Reconstructed|Phonological|Interpretation|Elbert|Langlas|\(1[89]\d\d\)', sec[k]): continue
        if k > k1 and k - k1 > 1: continue
        d = sorted(akeys, key=lambda a: abs(a - k))
        cand = [a for a in d if abs(a - k) == abs(d[0] - k)]
        if len(cand) == 2:
            def empty_at(a):
                return all(not any(abs(p - pp) < 10 for _, pp, _ in recs[a]['parts']) for p, _ in c)
            e = [a for a in cand if empty_at(a)]
            if len(e) == 1: tgt = e[0]
            else:
                tgt = min(cand); issues.append(f'{lab}: tie "{sec[k].strip()}" -> attached above')
        else:
            tgt = cand[0]
        recs[tgt]['parts'] += [(k, p, t) for p, t in c]
    lst = []
    for k, ix in anchors:
        parts = recs[k]['parts']
        # drop leading row-number cell
        parts = [x for x in parts if not (x[1] < 25 and re.fullmatch(r'\(?\d+\)?(-\d+)?|\(1-\)2', x[2]))]
        cols = []
        for kk, p, t in sorted(parts, key=lambda x: x[0]):
            for col in cols:
                if abs(col['x'] - p) < 14 or abs(col['xe'] - (p + len(t))) < 6 or abs((col['x'] + col['xe']) / 2 - (p + len(t) / 2)) < 8:
                    col['t'].append(t); break
            else:
                cols.append({'x': p, 'xe': p + len(t), 't': [t]})
        cols.sort(key=lambda c: c['x'])
        lst.append({'night_index': None if ix is None else ix + 1,
                    'normalized': None if ix is None else exp[ix],
                    'cols': [' '.join(c['t']) for c in cols]})
    out.append({'label': lab, 'header': head, 'rows': lst})

json.dump({'lists': out, 'issues': issues}, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'lists;', len(issues), 'issues')
for x in issues: print(' ', x)
for L in out:
    nc = [len(r['cols']) for r in L['rows']]
    if len(set(nc)) > 1: print('  colcount varies', L['label'], nc)
