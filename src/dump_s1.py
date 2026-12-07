import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8'))
for L in d['lists']:
    print('##', L['label'], '|', L['header'][:110])
    print(' ; '.join(f"{r['night_index']}:" + ' | '.join(r['cols']) for r in L['rows']))
