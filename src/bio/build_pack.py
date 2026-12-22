"""Rebuild src/bio/pack.json: adds the lessons (lessons.json) to the verified content. Quotes are never shipped."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
pack = json.load(open(os.path.join(here, 'pack.json'), encoding='utf-8'))
pack['lessons'] = json.load(open(os.path.join(here, 'lessons.json'), encoding='utf-8'))
def strip(o):
    if isinstance(o, dict): return {k: ('' if k == 'ex' else strip(v)) for k, v in o.items()}
    if isinstance(o, list): return [strip(v) for v in o]
    return o
json.dump(strip(pack), open(os.path.join(here, 'pack.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('bio pack: lessons', len(pack['lessons']), '| Q', len(pack['Q']))
