#!/usr/bin/env python3
"""Влить модели из JSON (формат MODELS, напр. от tools/tripo_cthulhu.py) в src/models.js, заменив одноимённые.
    python3 tools/addmodel.py ~/zov-iz-tumana-assets/cthulhu_tripo.json"""
import json, sys, os
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, '..', 'src', 'models.js')
s = open(out).read(); head = s[:s.index('const MODELS=')]
models = json.loads(s[s.index('const MODELS=')+len('const MODELS='):s.rindex(';')])
for fn in sys.argv[1:]:
    add = json.load(open(fn)); models.update(add); print('+', ', '.join(add), 'from', fn)
with open(out, 'w') as f:
    f.write(head+'const MODELS='+json.dumps(models, separators=(',', ':'), ensure_ascii=False)+';\n')
print(len(models), 'models ->', out, os.path.getsize(out), 'bytes')
