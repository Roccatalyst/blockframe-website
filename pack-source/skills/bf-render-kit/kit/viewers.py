"""Blind test of titles and openings with five viewers.   python3 viewers.py make ideas.json   |   python3 viewers.py score ideas.json answers.json
ideas.json: {"titles": {"N1": "new title", "H1": "a real hit from outside", "F1": "an old flop of ours", ...}, "openings": {"N1": ["first words", "first picture"], ...}}   (first letter = group)
answers.json: {"1": {"taps": [title numbers, best first], "pull": [0-10 for every title in order], "openings": {"A": [stayed 1/0, percent watched], ...}, "best": "B"}, "2": ...}"""
import json, os, random, statistics as S, sys
m, f = sys.argv[1], sys.argv[2]; Q = json.load(open(f)); T, O = Q['titles'], Q.get('openings', {}); d = os.path.join(os.path.dirname(os.path.abspath(f)), 'viewers'); os.makedirs(d, exist_ok=True)
def order(v): r = random.Random(100 + v); a, b = list(T), list(O); r.shuffle(a); r.shuffle(b); return a, b   # every viewer gets another order
if m == 'make':
    for v in range(1, 6):
        a, b = order(v); open(f'{d}/viewer{v}.txt', 'w').write('Titles in your Shorts shelf:\n\n' + '\n'.join(f'{i + 1}. {T[k]}' for i, k in enumerate(a)) + '\n\nThese Shorts start playing. For each: the first words you hear and the first picture you see.\n\n' + '\n\n'.join(f"{'ABCDEFGH'[i]}. WORDS: {O[k][0]}\n   PICTURE: {O[k][1]}" for i, k in enumerate(b)) + '\n')
    print('wrote', d + '/viewer1.txt ... viewer5.txt; give each viewer only its own sheet, never the groups')
else:
    V = json.load(open(sys.argv[3])); R = {k: dict(taps=0, top=0, pull=[], stay=0, fin=[], best=0) for k in T}
    for v, A in V.items():
        a, b = order(int(v))
        for i, n in enumerate(A['taps']): R[a[n - 1]]['taps'] += 1; R[a[n - 1]]['top'] += i == 0
        for i, s in enumerate(A['pull']): R[a[i]]['pull'].append(s)
        for L, (st, p) in A.get('openings', {}).items(): k = b['ABCDEFGH'.index(L)]; R[k]['stay'] += st; R[k]['fin'].append(p)
        if A.get('best'): R[b['ABCDEFGH'.index(A['best'])]]['best'] += 1
    n = len(V)
    for k, r in sorted(R.items(), key=lambda t: (-t[1]['taps'], -S.mean(t[1]['pull']))): print(f"{k:3} taps {r['taps']}/{n} first {r['top']} pull {S.mean(r['pull']):.1f}" + (f" | stay {r['stay']}/{n} watch {S.mean(r['fin']):.0f}% best {r['best']}" if r['fin'] else '') + f' | {T[k]}')
    for g in sorted({k[0] for k in T}): print('group', g, 'mean pull', round(S.mean(s for k, r in R.items() if k[0] == g for s in r['pull']), 2))
