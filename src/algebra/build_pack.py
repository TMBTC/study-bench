"""Rebuild src/algebra/pack.json (idempotent). Test 1 comes from pack_base.json + bank.json + lessons_algebra.json (never regenerated here);
Test 2 is added on top from bank2_*.json, lessons2_*.json and extra2.py."""
import json, os, glob, hashlib
here = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(os.path.join(here, n), encoding='utf-8'))
import sys; sys.path.insert(0, here)
import extra2
pack = J('pack_base.json')
pack['bank'] = J('bank.json'); pack['lessons'] = J('lessons_algebra.json')
t1_fingerprint = hashlib.sha1(json.dumps(pack['bank'], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:10]
for c in pack['concepts']: c.pop('bx', None)          # book quotes are never shipped
# ---- Test 2
order = ['11.2', '11.3', '11.4', '11.5', '12.1', '12.2', '12.3', '12.4', '17.5']
bank2 = {}
for fn in sorted(glob.glob(os.path.join(here, 'bank2_*.json'))):
    for s in json.load(open(fn, encoding='utf-8')): bank2[s['sec']] = s
pack['bank'] += [bank2[s] for s in order if s in bank2]
loaded = [s['sec'] for s in pack['bank']]
for fn in sorted(glob.glob(os.path.join(here, 'lessons2_*.json'))): pack['lessons'] += J(os.path.basename(fn))
pack['concepts'] += [c for c in extra2.CONCEPTS if c['sec'] in loaded]
pack['teach'] += extra2.TEACH
pack['book'].update({k: v for k, v in extra2.BOOK.items() if k in loaded})
pack['tests'].update({k: 2 for k in loaded if k in extra2.SECTEST})
for row in pack['plan']:
    if row['d'] in extra2.PLAN_S: row['s'] = [s for s in extra2.PLAN_S[row['d']] if s in loaded]
for c in pack['concepts']: c.pop('bx', None)
assert t1_fingerprint == hashlib.sha1(json.dumps(J('bank.json'), ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:10]
json.dump(pack, open(os.path.join(here, 'pack.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('pack: items', sum(len(s['bank'] if False else s['items']) for s in pack['bank']), '| sections', len(pack['bank']), '| lessons', len(pack['lessons']), '| concepts', len(pack['concepts']), '| teach', len(pack['teach']), '| test-1 bank fingerprint', t1_fingerprint)
