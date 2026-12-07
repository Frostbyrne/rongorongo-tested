"""RR1: parallel passages between Rongorongo texts, with a shuffle null (independent replication of the
families reported by Pozdniakov 1996, Sproat 2003, Horley 2021 and rochal/rongorongo 2026).

Statistic: for every pair of texts, the number of glyph tokens of text A covered by exact shared
substrings of length >= L (L = 6 by default; Barthel base numbers, lacunae break runs).
Null: each text's glyph tokens shuffled within the text (unigram composition kept), R reps; the same
statistic per pair.  A pair 'shares text' if its coverage exceeds every null replicate (p < 1/(R+1)),
Bonferroni across pairs.  Reports the family graph.
"""
import sys, os, json, random, collections, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rr

L = int(os.environ.get('L', 6))
R = int(os.environ.get('R', 50))
SEED = 20261207


def grams(segs, L):
    g = collections.defaultdict(set)
    for si, seg in enumerate(segs):
        for i in range(len(seg) - L + 1):
            g[tuple(seg[i:i + L])].add((si, i))
    return g


def coverage(segA, gB):
    """number of tokens in A covered by some L-gram that also occurs in B"""
    cov = 0
    for seg in segA:
        mark = [0] * len(seg)
        for i in range(len(seg) - L + 1):
            if tuple(seg[i:i + L]) in gB:
                for j in range(i, i + L): mark[j] = 1
        cov += sum(mark)
    return cov


def main():
    rng = random.Random(SEED)
    texts = {}
    for t, lid, s, seg in rr.segments(minlen=1):
        texts.setdefault(t, []).append(seg)
    names = sorted(t for t in texts if sum(map(len, texts[t])) >= 50)
    gr = {t: set(grams(texts[t], L)) for t in names}
    obs = {}
    for a, b in itertools.permutations(names, 2):
        obs[(a, b)] = coverage(texts[a], gr[b])
    ge = collections.Counter(); nmax = collections.defaultdict(int)
    for _ in range(R):
        sh = {}
        for t in names:
            toks = [x for seg in texts[t] for x in seg]; rng.shuffle(toks)
            out, k = [], 0
            for seg in texts[t]: out.append(toks[k:k + len(seg)]); k += len(seg)
            sh[t] = out
        gsh = {t: set(grams(sh[t], L)) for t in names}
        for a, b in itertools.permutations(names, 2):
            c = coverage(sh[a], gsh[b])
            nmax[(a, b)] = max(nmax[(a, b)], c)
            if c >= obs[(a, b)]: ge[(a, b)] += 1
    npairs = len(obs)
    rows = []
    for (a, b), c in sorted(obs.items(), key=lambda kv: -kv[1]):
        p = (ge[(a, b)] + 1) / (R + 1)
        rows.append({'a': a, 'b': b, 'covered_tokens_in_a': c, 'tokens_a': sum(map(len, texts[a])),
                     'share': c / sum(map(len, texts[a])), 'null_max': nmax[(a, b)], 'p': p,
                     'exceeds_all_null': c > nmax[(a, b)]})
    sig = [r for r in rows if r['exceeds_all_null'] and r['covered_tokens_in_a'] >= 2 * L]
    res = {'L': L, 'R': R, 'texts': names, 'pairs_exceeding_null': [(r['a'], r['b'], r['covered_tokens_in_a'], round(r['share'], 3), r['null_max']) for r in sig], 'rows': rows}
    json.dump(res, open(os.path.join(rr.ROOT, 'results', 'rr1_parallels.json'), 'w'), indent=1)
    for r in sig: print(r['a'], '->', r['b'], r['covered_tokens_in_a'], f"{r['share']:.2f}", 'null max', r['null_max'])


if __name__ == '__main__':
    main()
