#!/usr/bin/env python3
"""Влить модели из JSON (от tools/zov_v2.py или tools/tripo_cthulhu.py) в src/models.html, заменив одноимённые.
    python3 tools/addmodel.py ~/zov-iz-tumana-assets/cthulhu_tripo.json
    python3 tools/addmodel.py --rm имя имя      — удалить модели
Каждая модель — одна строка: <script type="m" id="m-имя">{...}</script>. Игра читает её, только когда модель понадобилась.
Сжатие без потерь (распаковка — getModel в src/1-engine.js): p, i — разности соседних чисел переменной длины, c, t — повторы."""
import base64, json, os, re, sys
import numpy as np

here = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(here, '..', 'src', 'models.html')
LINE = re.compile(r'<script type="m" id="m-([^"]+)">(.*)</script>$')

def varint(v):
    v = np.asarray(v, dtype=np.uint64); n = np.ones(len(v), int)
    for k in range(1, 5): n += v >= (1 << 7*k)
    at = np.concatenate([[0], np.cumsum(n)]); o = np.zeros(at[-1], np.uint8)
    for k in range(5):
        m = n > k; o[at[:-1][m]+k] = ((v[m] >> np.uint64(7*k)) & np.uint64(127)).astype(np.uint8) | np.where(n[m] > k+1, 128, 0).astype(np.uint8)
    return o.tobytes()

def delta(a):
    d = np.diff(a.astype(np.int64), prepend=0); return varint(np.where(d < 0, -2*d-1, 2*d))

def runs(a):  # повторы: длины, затем значения
    if not len(a): return b''
    s = np.flatnonzero(np.concatenate([[True], a[1:] != a[:-1]])); n = np.diff(np.append(s, len(a)))
    return varint(np.concatenate([[len(s)], n]))+a[s].tobytes()

def pack(D):
    raw = lambda k, t: np.frombuffer(base64.b64decode(D[k]), t); b = lambda x: base64.b64encode(x).decode(); D = dict(D)
    p = raw('p', '<i2').reshape(-1, 3); i = raw('i', '<u4' if len(p) > 65535 else '<u2')
    D['p'] = b(delta(np.concatenate([p[:, 0], p[:, 1], p[:, 2]]))); D['i'] = b(delta(i)); D['c'] = b(runs(raw('c', np.uint8)))
    if D.get('t'): D['t'] = b(runs(raw('t', np.uint8).reshape(-1, 3).T.reshape(-1)))
    return D

def load():
    return dict(LINE.match(l).groups() for l in open(OUT).read().splitlines() if l)

def save(M):
    with open(OUT, 'w') as f:
        for n, d in M.items(): f.write('<script type="m" id="m-%s">%s</script>\n' % (n, d))
    print(len(M), 'моделей ->', OUT, os.path.getsize(OUT), 'байт')

if __name__ == '__main__':
    M = load(); a = sys.argv[1:]
    if a[:1] == ['--rm']:
        for n in a[1:]: del M[n]
    else:
        for fn in a:
            add = json.load(open(fn)); M.update((n, json.dumps(pack(d), separators=(',', ':'), ensure_ascii=False)) for n, d in add.items()); print('+', ', '.join(add), 'из', fn)
    save(M)
