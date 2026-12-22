"""Rebuild src/algebra/pack.json from bank.json (gen.py), lessons_algebra.json (lessons_algebra.py) and the existing extras."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
pack = json.load(open(os.path.join(here, 'pack.json'), encoding='utf-8'))
pack['bank'] = json.load(open(os.path.join(here, 'bank.json'), encoding='utf-8'))
pack['lessons'] = json.load(open(os.path.join(here, 'lessons_algebra.json'), encoding='utf-8'))
for c in pack['concepts']: c.pop('bx', None)          # book quotes are never shipped
json.dump(pack, open(os.path.join(here, 'pack.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('pack: items', sum(len(s['items']) for s in pack['bank']), '| lessons', len(pack['lessons']))
