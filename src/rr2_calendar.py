"""RR2: Is the Mamari 'lunar calendar' (Ca6-Ca9) specifically RAPANUI?  A 48-calendar calibration.

Mamari structure (rochal/rongorongo sec. 21, from the CEIPP transliteration): marker groups split the
crescent passage into 7 runs.  Rule C (30 nights): runs 3,6,4,4,5,3,5.  Rule A (crescents only, 26):
2,6,3,2,5,3,5.  Rule B (31): every unit in a run - not used separately (it differs from C by one unit).

Calendars: 48 East Polynesian night-name lists (Valerio, Tamburini & Corazza 2026, PLOS ONE e0353287;
Zenodo 20702913, CC-BY-4.0), coded names.  A name GROUP is a maximal run of consecutive nights sharing a
root (numeral words ignored: kokore-tahi ... kokore-ono is one group; ro'o / ro'o-taane is one group).
Group EDGES = boundaries adjacent to a group of >= 2 nights (as tested by rochal for Rapanui).

Score(calendar) = max over cyclic offsets of |Mamari run boundaries  ∩  calendar group edges|, Mamari's
run lengths laid out cyclically on the calendar's n nights.  p(calendar) = share of random placements of
the same number of boundaries (same procedure, best offset) scoring >= the observed score.
Question: do the 4 Rapanui lists fit better than the 44 other Polynesian lists (rank test)?  If Mamari
encodes the Rapanui month, Rapanui should stand out; if not, Rapanui sits inside the panel.
"""
import os, json, random, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261207
NMC = int(os.environ.get('NMC', 20000))
RULES = {'C': [3, 6, 4, 4, 5, 3, 5], 'A': [2, 6, 3, 2, 5, 3, 5]}
NUM = {'tahi', 'rua', 'toru', 'faa', 'fa', 'rima', 'ono', 'fitu', 'waru', 'iwa', 'hiwa', 'ʔiwa', 'ŋahuru', 'tasi', 'lua', 'ha', 'ʔono', 'ʔiva', 'iva', 'hitu', 'vau', 'ʔiti', 'iti', 'nui', 'mua', 'roto', 'muri'}
ARTICLES = {'ko', 'so', 'a', 'te', 'o', 'ʔo', 'ho', 'he', 'e'}


def root(code):
    toks = [t for t in code.split('_') if t.rstrip('0123456789') not in NUM] or code.split('_')
    t = toks[0].split('/')[0]
    if '#' in t:
        first = t.split('#')[0]
        t = t if first in ARTICLES else first
    return t.rstrip('0123456789')


def edges(codes):
    n = len(codes); r = [root(c) for c in codes]
    runs = []; i = 0
    while i < n:
        j = i
        while j + 1 < n and r[j + 1] == r[i]: j += 1
        runs.append((i, j)); i = j + 1
    E = set()
    for a, b in runs:
        if b > a:                       # group of >= 2 nights: its two edges (boundary k = between night k and k+1, cyclic)
            E.add((a - 1) % n); E.add(b % n)
    return E


def best(bounds_rel, E, n):
    return max(len({(b + o) % n for b in bounds_rel} & E) for o in range(n))


def mamari_bounds(runs, n):
    pos, out = -1, []
    for L in runs:
        pos += L; out.append(pos % n)
    return set(out)


def main():
    rng = random.Random(SEED)
    cals = json.load(open(os.path.join(ROOT, 'data', 'lunar_calendars.json')))
    res = {'rules': RULES, 'calendars': []}
    for rule, runs in RULES.items():
        for c in cals:
            n = len(c['normalized']); E = edges(c['normalized'])
            M = mamari_bounds(runs, n); k = len(M)
            obs = best(M, E, n)
            ge = sum(best(set(rng.sample(range(n), k)), E, n) >= obs for _ in range(NMC // 10))
            res['calendars'].append({'rule': rule, 'label': c['label'], 'culture': c['culture'], 'n': n, 'n_edges': len(E),
                                     'score': obs, 'k': k, 'p': (ge + 1) / (NMC // 10 + 1)})
    out = {}
    for rule in RULES:
        rows = [r for r in res['calendars'] if r['rule'] == rule]
        rows.sort(key=lambda r: r['p'])
        rpn = [r for r in rows if r['culture'] == 'Rapanui']
        ranks = [rows.index(r) + 1 for r in rpn]
        # permutation test: mean rank of 4 random lists vs Rapanui mean rank
        obs_mr = sum(ranks) / len(ranks)
        null = [sum(rng.sample(range(1, len(rows) + 1), len(rpn))) / len(rpn) for _ in range(NMC)]
        out[rule] = {'rapanui': [(r['label'], r['score'], r['n_edges'], round(r['p'], 3), rows.index(r) + 1) for r in rpn],
                     'rapanui_mean_rank': obs_mr, 'n_lists': len(rows),
                     'p_rapanui_better_than_panel': (sum(1 for x in null if x <= obs_mr) + 1) / (NMC + 1),
                     'best_fitting_lists': [(r['label'], r['score'], r['n_edges'], round(r['p'], 3)) for r in rows[:6]],
                     'lists_with_p_below_0.05': sum(r['p'] < 0.05 for r in rows)}
        print(rule, json.dumps(out[rule], ensure_ascii=False))
    res['summary'] = out
    json.dump(res, open(os.path.join(ROOT, 'results', 'rr2_calendar.json'), 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__' and not os.environ.get('PLANTED'):
    main()


def planted():
    """Positive control: replace Mamari's runs with runs cut at a Rapanui list's own group edges
    (7 boundaries, optionally perturbing j of them by +-1) and check whether the Rapanui lists rank first."""
    rng = random.Random(SEED + 1)
    cals = json.load(open(os.path.join(ROOT, 'data', 'lunar_calendars.json')))
    src = next(c for c in cals if c['label'] == 'RPN2')
    E = sorted(edges(src['normalized'])); n = len(src['normalized'])
    out = {}
    for jitter in [0, 2, 4]:
        hits = []
        for rep in range(20):
            Eb = sorted({(e + rng.choice([-1, 1])) % n if i < jitter else e for i, e in enumerate(rng.sample(E, len(E)))})
            runs = [(Eb[(i + 1) % len(Eb)] - Eb[i]) % n or n for i in range(len(Eb))]
            rows = []
            for c in cals:
                m = len(c['normalized']); EE = edges(c['normalized']); M = mamari_bounds(runs, m)
                obs = best(M, EE, m)
                ge = sum(best(set(rng.sample(range(m), len(M))), EE, m) >= obs for _ in range(300))
                rows.append(((ge + 1) / 301, c['culture'], c['label']))
            rows.sort()
            ranks = [i + 1 for i, r in enumerate(rows) if r[1] == 'Rapanui' and r[2] != 'RPN2']
            hits.append(sum(ranks) / len(ranks))
        out[jitter] = {'mean_rank_other_rapanui_lists': sum(hits) / len(hits)}
    print('planted control (RPN1/3/4 ranks when boundaries come from RPN2):', out)
    return out


if __name__ == '__main__' and os.environ.get('PLANTED'):
    r = json.load(open(os.path.join(ROOT, 'results', 'rr2_calendar.json')))
    r['planted_control'] = planted()
    json.dump(r, open(os.path.join(ROOT, 'results', 'rr2_calendar.json'), 'w'), indent=1, ensure_ascii=False)
