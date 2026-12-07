"""Shared Rongorongo corpus loader.  Glyph tokens are Barthel base numbers (3 digits, variant letters
stripped); lost/illegible glyphs become '?' (breaks), so no n-gram spans a lacuna."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = json.load(open(os.path.join(ROOT, 'data', 'corpus.json')))
# texts that are near-copies of each other (H, P, Q share one text) - flagged for dependence control
COPY_GROUPS = [{'H', 'P', 'Q'}]


def lines(texts=None, keep_uncertain=True):
    """Yield (text, line_id, [tokens]) with '?' for lacunae."""
    for t, v in CORPUS.items():
        if texts and t not in texts: continue
        for l in v['lines']:
            toks = []
            for g in l['glyphs']:
                if g['base'] is None or (g['uncertain'] and not keep_uncertain):
                    toks.append('?')
                else:
                    toks.append(g['base'])
            yield t, l['id'], toks


def segments(texts=None, minlen=1):
    """Contiguous lacuna-free runs of tokens, with (text, line_id, start)."""
    for t, lid, toks in lines(texts):
        cur, start = [], 0
        for i, x in enumerate(toks + ['?']):
            if x == '?':
                if len(cur) >= minlen: yield t, lid, start, cur
                cur, start = [], i + 1
            else:
                cur.append(x)
