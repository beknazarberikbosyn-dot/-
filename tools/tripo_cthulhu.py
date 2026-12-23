"""Tripo-модель Ктулху -> скелет + веса -> JSON для игры (src/models.html, ключ 'cth_full').

Запуск внутри Blender (модель Tripo уже импортирована, объект 'tripo_node_...'):
    exec(open('<repo>/tools/tripo_cthulhu.py').read()); prepare(); rig(); export('<out.json>')
Потом: python3 tools/addmodel.py <out.json>   (вливает модель в src/models.html)

Оси Blender: Z вверх, морда смотрит в -Y. В игре: Y вверх, морда в -Z (как у старого рига Ктулху).
Суставы заданы в «клетках» сетки: 1 клетка = 0.05 м Blender = 5 игровых единиц, отсчёт от центра модели C.
"""
import bpy, bmesh, math, json, base64, struct, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

C = Vector((-0.8693, -0.01, -0.3255))  # центр рамки модели после поворота и упрощения
G = 0.05                               # клетка сетки, м
GAME = 100.0                           # игровых единиц на метр Blender
DARK = 0.72                            # затемнение цветов текстуры под ночную сцену
TRIS = 0.019                           # доля треугольников после Decimate (4.7M -> ~90k)

def g(x, y, z): return C + Vector((x, y, z))*G

# кость: имя, родитель, голова, хвост (в клетках). имена L/R — по знаку игрового x
def bones():
    B = [('hips', None, (0, 1.5, -1.2), (0, 1.5, 2.5)),
         ('spine', 'hips', (0, 1.5, 2.5), (0, 1.0, 5.2)),
         ('head', 'spine', (0, 0.5, 6.0), (0, -0.5, 9.4)),
         ('tent1', 'head', (0, -2.8, 5.6), (0, -3.4, 1.0)),
         ('tent2', 'tent1', (0, -3.4, 1.0), (0, -3.4, -3.4)),
         ('tent3', 'tent2', (0, -3.4, -3.4), (0, -3.0, -6.6))]
    for s, n in ((1, 'L'), (-1, 'R')):   # 'L' = игровая сторона x<0 (s=-1 в старом риге)
        B += [('uarm_'+n, 'spine', (s*3.2, 0.5, 5.3), (s*4.7, 0.0, 3.0)),
              ('farm_'+n, 'uarm_'+n, (s*4.7, 0.0, 3.0), (s*4.0, -3.0, 2.2)),
              ('hand_'+n, 'farm_'+n, (s*4.0, -3.0, 2.2), (s*3.6, -4.9, 1.4)),
              ('thigh_'+n, 'hips', (s*2.0, 1.5, -0.6), (s*4.2, 0.5, -2.9)),
              ('shin_'+n, 'thigh_'+n, (s*4.2, 0.5, -2.9), (s*3.2, 3.0, -5.8)),
              ('foot_'+n, 'shin_'+n, (s*3.2, 3.0, -5.8), (s*3.1, 1.5, -8.6)),
              ('wing1_'+n, 'spine', (s*2.4, 3.4, 5.4), (s*6.3, 3.6, 7.8)),
              ('wing2_'+n, 'wing1_'+n, (s*6.3, 3.6, 7.8), (s*8.6, 3.2, 2.0)),
              ('wing3_'+n, 'wing2_'+n, (s*8.6, 3.2, 2.0), (s*6.0, 2.6, -4.6))]
    return B

def prepare():
    """Копия модели Tripo: поворот на место, Decimate, плоские грани."""
    src = next(o for o in bpy.data.objects if o.name.startswith('tripo_node'))
    if 'cth_tripo' in bpy.data.objects: return bpy.data.objects['cth_tripo']
    src.rotation_mode = 'XYZ'; src.rotation_euler = (0, 0, -math.pi/2)
    bpy.context.view_layer.update()
    me = src.data.copy(); o = bpy.data.objects.new('cth_tripo', me); bpy.context.scene.collection.objects.link(o)
    o.matrix_world = src.matrix_world.copy(); src.hide_set(True); src.hide_render = True
    # сетка Tripo разрезана по швам развёртки (вершины продублированы): без склейки швы расходятся трещинами
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(me); bm.free(); me.update()
    m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = TRIS; m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = o
    for ob in bpy.context.selected_objects: ob.select_set(False)
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier='dec'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # мягкое выравнивание: убирает рябь и острые заусенцы после Decimate, силуэт не меняет
    m = o.modifiers.new('sm', 'SMOOTH'); m.factor = 0.5; m.iterations = 3
    bpy.ops.object.modifier_apply(modifier='sm')
    co = [v.co for v in o.data.vertices]   # центр рамки -> C, чтобы суставы совпадали, где бы ни стоял импорт
    mid = Vector([(min(c[i] for c in co)+max(c[i] for c in co))/2 for i in range(3)])
    o.data.transform(Matrix.Translation(C-mid)); o.data.update()
    for p in o.data.polygons: p.use_smooth = True
    return o

def rig():
    """Арматура 'cth_rig' по таблице bones(), привязка с автоматическими весами."""
    o = bpy.data.objects['cth_tripo']
    old = bpy.data.objects.get('cth_rig')
    if old: bpy.data.objects.remove(old)
    o.vertex_groups.clear()
    for md in list(o.modifiers): o.modifiers.remove(md)
    o.parent = None
    ad = bpy.data.armatures.new('cth_rig'); ar = bpy.data.objects.new('cth_rig', ad); bpy.context.scene.collection.objects.link(ar)
    ad.display_type = 'STICK'; ar.show_in_front = True
    bpy.context.view_layer.objects.active = ar
    for ob in bpy.context.selected_objects: ob.select_set(False)
    ar.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    E = ad.edit_bones
    for nm, par, h, t in bones():
        b = E.new(nm); b.head = g(*h); b.tail = g(*t)
        if par:
            b.parent = E[par]; b.use_connect = (E[par].tail - b.head).length < 1e-4
    bpy.ops.object.mode_set(mode='OBJECT')
    # bone heat не решается на плотной сетке: веса считаем на облегчённой копии (~24k) и переносим на ближайшие вершины
    lo = o.copy(); lo.data = o.data.copy(); lo.name = 'cth_proxy'; bpy.context.scene.collection.objects.link(lo)
    for ob in bpy.context.selected_objects: ob.select_set(False)
    lo.select_set(True); bpy.context.view_layer.objects.active = lo
    m = lo.modifiers.new('dec', 'DECIMATE'); m.ratio = min(1.0, 23600/max(1, len(lo.data.polygons))); bpy.ops.object.modifier_apply(modifier='dec')
    # в масштабе 1 м решатель не сходится: копию сетки и арматуры увеличиваем в 100 раз и сшиваем почти совпавшие вершины
    K = 100.0
    bm = bmesh.new(); bm.from_mesh(lo.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bmesh.ops.dissolve_degenerate(bm, dist=0.001, edges=bm.edges); bm.to_mesh(lo.data); bm.free()
    big = ar.copy(); big.data = ar.data.copy(); bpy.context.scene.collection.objects.link(big)
    lo.data.transform(Matrix.Scale(K, 4)); big.data.transform(Matrix.Scale(K, 4))
    lo.select_set(True); big.select_set(True); bpy.context.view_layer.objects.active = big
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    heat_missed = sum(1 for v in lo.data.vertices if not v.groups)
    kd = KDTree(len(lo.data.vertices))
    for v in lo.data.vertices:
        if v.groups: kd.insert(v.co, v.index)
    kd.balance()
    names = {g_.index: g_.name for g_ in lo.vertex_groups}
    for b in ad.bones: o.vertex_groups.new(name=b.name)
    for v in o.data.vertices:
        co, i, dist = kd.find(v.co*K)
        if i is None: continue
        for x in lo.data.vertices[i].groups:
            if x.weight > 1e-4: o.vertex_groups[names[x.group]].add([v.index], x.weight, 'REPLACE')
    bpy.data.objects.remove(lo); bpy.data.objects.remove(big)
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = ar; o.parent = ar; o.matrix_parent_inverse = ar.matrix_world.inverted()
    unw = sum(1 for v in o.data.vertices if not v.groups)
    return {'bones': len(ad.bones), 'unweighted': unw, 'heat_missed': heat_missed, 'verts': len(o.data.vertices)}

def fill_weights(iters=30):
    """Вершины без весов (тонкие перепонки, где не сработал bone heat) берут веса соседей."""
    o = bpy.data.objects['cth_tripo']; me = o.data
    nb = [[] for _ in me.vertices]
    for e in me.edges: a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    W = [{vg.group: vg.weight for vg in v.groups if vg.weight > 1e-4} for v in me.vertices]
    for _ in range(iters):
        todo = [i for i, w in enumerate(W) if not w]
        if not todo: break
        for i in todo:
            acc = {}
            for j in nb[i]:
                for k, w in W[j].items(): acc[k] = acc.get(k, 0)+w
            if acc: W[i] = acc
    left = [i for i, w in enumerate(W) if not w]
    if left:  # отдельные островки без соседей — ближайшая кость
        ar = bpy.data.objects['cth_rig']; segs = [(o.vertex_groups[b.name].index, b.head_local, b.tail_local) for b in ar.data.bones]
        for i in left:
            p = me.vertices[i].co; best = None
            for gi, h, t in segs:
                d = t-h; u = max(0, min(1, (p-h).dot(d)/d.length_squared)); dist = (h+d*u-p).length
                if best is None or dist < best[0]: best = (dist, gi)
            W[i] = {best[1]: 1.0}
    for i, w in enumerate(W):
        for k, x in w.items(): o.vertex_groups[k].add([i], x, 'REPLACE')
    return {'filled_left': len(left)}

def face_colors():
    """Цвет каждой грани — среднее текстуры Tripo по трём точкам грани."""
    import numpy as np
    o = bpy.data.objects['cth_tripo']; me = o.data
    img = next(i for i in bpy.data.images if i.name.startswith('Color_'))
    W_, H_ = img.size; px = np.empty(W_*H_*4, dtype=np.float32); img.pixels.foreach_get(px); px = px.reshape(H_, W_, 4)
    uv = me.uv_layers.active.data; out = []
    for p in me.polygons:
        us = [uv[li].uv for li in p.loop_indices]; cu = sum(us, Vector((0, 0)))/len(us)
        acc = np.zeros(3)
        for q in us+[cu, cu]:
            q = (q+cu)/2; x = int(q.x % 1*(W_-1)); y = int(q.y % 1*(H_-1)); acc += px[y, x, :3]
        out.append(acc/(len(us)+2))
    return np.array(out)

def palette(cols, k=40, it=12):
    """k-средних по цветам граней: палитра модели (до 255 цветов, у нас 40)."""
    import numpy as np
    rng = np.random.default_rng(3); cen = cols[rng.choice(len(cols), k, replace=False)]
    for _ in range(it):
        d = ((cols[:, None, :]-cen[None, :, :])**2).sum(-1); lab = d.argmin(1)
        for j in range(k):
            m = lab == j
            if m.any(): cen[j] = cols[m].mean(0)
    d = ((cols[:, None, :]-cen[None, :, :])**2).sum(-1); return cen, d.argmin(1)

def vertex_colors(smooth=0):
    """Цвет каждой вершины из текстуры (плавные переходы вместо одноцветных треугольников)."""
    import numpy as np
    o = bpy.data.objects['cth_tripo']; me = o.data
    img = next(i for i in bpy.data.images if i.name.startswith('Color_'))
    W_, H_ = img.size; px = np.empty(W_*H_*4, dtype=np.float32); img.pixels.foreach_get(px)
    px = px.reshape(H_, W_, 4)[:, :, :3]
    px = px[:H_//4*4, :W_//4*4].reshape(H_//4, 4, W_//4, 4, 3).mean((1, 3))   # 1024x1024: без зерна
    h, w = px.shape[:2]; uv = me.uv_layers.active.data
    acc = np.zeros((len(me.vertices), 3)); cnt = np.zeros(len(me.vertices))
    for lp in me.loops:
        u = uv[lp.index].uv; acc[lp.vertex_index] += px[int(u.y % 1*(h-1)), int(u.x % 1*(w-1))]; cnt[lp.vertex_index] += 1
    col = acc/np.maximum(cnt, 1)[:, None]
    e = np.array([ed.vertices[:] for ed in me.edges])
    for _ in range(smooth):
        s = col*2; n = np.full(len(col), 2.0)
        for a, b in ((0, 1), (1, 0)): np.add.at(s, e[:, a], col[e[:, b]]); np.add.at(n, e[:, a], 1)
        col = s/n[:, None]
    return col

def bake_ao(verts, faces, rays=40):
    vs = [Vector(p) for p in verts]; tree = BVHTree.FromPolygons(vs, faces, epsilon=0.0)
    nrm = [Vector() for _ in vs]
    for f in faces:
        a, b, c = (vs[i] for i in f); n = (b-a).cross(c-a)
        for i in f: nrm[i] += n
    rr = random.Random(3); dirs = []
    for i in range(rays):
        u1 = (i+.5)/rays; u2 = rr.random(); r = math.sqrt(u1); th = 2*math.pi*u2
        dirs.append(Vector((r*math.cos(th), r*math.sin(th), math.sqrt(max(0, 1-u1)))))
    D = 0.12; out = []
    for p, n in zip(vs, nrm):
        n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
        t = (Vector((1, 0, 0)) if abs(n.x) < .9 else Vector((0, 1, 0))).cross(n).normalized(); b = n.cross(t)
        o = p+n*D*.02; hit = 0.0
        for d in dirs:
            loc, nn, idx, dist = tree.ray_cast(o, t*d.x+b*d.y+n*d.z, D)
            if loc is not None: hit += 1.0-(dist/D)*.5
        out.append(max(0, min(255, int(round((1-min(1.0, hit/rays*1.25)*.85)*255)))))
    return out

def export(path, root=(0, 1.5, -1.2)):
    """JSON в формате MODELS + веса 'w' (3 кости на вершину) и кости 'b' (в игровых координатах)."""
    o = bpy.data.objects['cth_tripo']; me = o.data; ar = bpy.data.objects['cth_rig']
    R = g(*root)
    def game(p): q = (p-R)*GAME; return (-q.x, q.z, q.y)   # поворот на 180° вокруг вертикали: морда в -Z
    pts = [game(v.co) for v in me.vertices]
    faces = [tuple(p.vertices) for p in me.polygons]
    cen, lab = palette(face_colors())
    ao = bake_ao([v.co for v in me.vertices], faces)
    names = [b.name for b in ar.data.bones]; gi = {vg.index: names.index(vg.name) for vg in o.vertex_groups if vg.name in names}
    wb = []
    for v in me.vertices:
        ws = sorted(((x.weight, gi[x.group]) for x in v.groups if x.group in gi and x.weight > 1e-4), reverse=True)[:3]
        while len(ws) < 3: ws.append((0.0, ws[0][1] if ws else 0))
        s = sum(w for w, _ in ws) or 1.0; q = [int(round(w/s*255)) for w, _ in ws]; q[0] = 255-q[1]-q[2]
        wb += [ws[0][1], ws[1][1], ws[2][1]]+q
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    oc = [(lo[i]+hi[i])/2 for i in range(3)]; s = max(max(hi[i]-lo[i] for i in range(3))/2, 1e-6)
    qv = [int(round((p[i]-oc[i])/s*32767)) for p in pts for i in range(3)]
    idx = [i for f in faces for i in f]; nv = len(pts)
    ib = struct.pack(('<%dI' if nv > 65535 else '<%dH') % len(idx), *idx)
    pal = [[round(float(c[i])*DARK, 3) for i in range(3)]+[0] for c in cen]   # пиксели текстуры уже в sRGB; ночь — темнее
    bo = {}
    for b in ar.data.bones:
        bo[b.name] = {'p': b.parent.name if b.parent else None, 'h': [round(x, 3) for x in game(b.head_local)], 't': [round(x, 3) for x in game(b.tail_local)]}
    D = {'p': base64.b64encode(struct.pack('<%dh' % len(qv), *qv)).decode(), 's': [round(s, 5)]+[round(c, 5) for c in oc],
         'i': base64.b64encode(ib).decode(), 'c': base64.b64encode(bytes(int(x) for x in lab)).decode(),
         'a': base64.b64encode(bytes(ao)).decode(), 'pal': pal, 'n': ['tripo%02d' % i for i in range(len(pal))],
         'w': base64.b64encode(bytes(wb)).decode(), 'b': bo, 'bn': names,
         'vc': base64.b64encode(bytes(max(0, min(255, int(round(float(x)*DARK*255)))) for c in vertex_colors() for x in c)).decode()}
    json.dump({'cth_full': D}, open(path, 'w'), separators=(',', ':'))
    return {'verts': nv, 'tris': len(faces), 'bytes': len(json.dumps(D))}

def tentacle_fix(xb=2.8):
    """Лицевые щупальца висят перед грудью и между ног — автоматика цепляет их к рукам и бёдрам.
    Всё, что в «объёме щупалец» перед телом, получает веса цепочки head -> tent1 -> tent2 -> tent3 по высоте."""
    o = bpy.data.objects['cth_tripo']; me = o.data; vg = o.vertex_groups
    chain = [('head', 99, 5.0), ('tent1', 5.0, 1.0), ('tent2', 1.0, -3.4), ('tent3', -3.4, -99)]
    mid = [5.0, 1.0, -3.4]   # границы между костями (плавный переход ±0.8 клетки)
    n = 0
    for v in me.vertices:
        q = (v.co-C)/G
        if abs(q.x) > xb or q.z > 7.6: continue
        if q.y > (-1.0 if q.z > -1 else -1.6): continue
        w = {}
        z = q.z
        for i, (nm, hi, lo) in enumerate(chain):
            if lo <= z < hi: w[nm] = 1.0
        for i, b in enumerate(mid):
            t = (z-b)/0.8
            if abs(t) < 1:
                up, dn = chain[i][0], chain[i+1][0]; k = .5+.5*t
                w = {up: k, dn: 1-k}
        for g_ in list(v.groups): vg[g_.group].remove([v.index])
        for nm, x in w.items():
            if x > 1e-3: vg[nm].add([v.index], x, 'REPLACE')
        n += 1
    return {'tentacle_verts': n}

def region(q):
    """Область вершины (в клетках): 'tent' — лицевые щупальца, 'wL'/'wR' — крыло, 'body' — остальное."""
    if abs(q.x) <= 2.8 and q.z <= 7.6 and q.y <= (-1.0 if q.z > -1 else -1.6): return 'tent'
    if (q.y > 1.6 and abs(q.x) > 2.6) or (abs(q.x) > 6.2) or (q.z > 6.8 and abs(q.x) > 3.4):
        return 'wL' if q.x > 0 else 'wR'   # Blender x>0 — игровая сторона L
    return 'body'

def weights_dist(p=4.0, smooth=6, keep=4):
    """Веса по расстоянию до костей своей области + сглаживание по рёбрам внутри области.
    Тонкие перепонки и рваные края модели Tripo с этим тянутся, а не рвутся."""
    o = bpy.data.objects['cth_tripo']; me = o.data; ar = bpy.data.objects['cth_rig']
    B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in ar.data.bones}
    allow = {'tent': ['head', 'tent1', 'tent2', 'tent3'],
             'wL': ['spine', 'wing1_L', 'wing2_L', 'wing3_L'], 'wR': ['spine', 'wing1_R', 'wing2_R', 'wing3_R'],
             'body': [n for n in B if not n.startswith(('wing', 'tent'))]}
    def dseg(pt, h, t):
        d = t-h; u = max(0.0, min(1.0, (pt-h).dot(d)/d.length_squared)); return (h+d*u-pt).length
    reg = []; W = []
    for v in me.vertices:
        q = (v.co-C)/G; r = region(q); reg.append(r)
        if r == 'tent':   # цепочка по высоте, как в tentacle_fix
            z = q.z; w = {}
            for nm, lo, hi in (('head', 5.0, 99), ('tent1', 1.0, 5.0), ('tent2', -3.4, 1.0), ('tent3', -99, -3.4)):
                if lo <= z < hi: w[nm] = 1.0
            for up, dn, b in (('head', 'tent1', 5.0), ('tent1', 'tent2', 1.0), ('tent2', 'tent3', -3.4)):
                t = (z-b)/0.8
                if abs(t) < 1: k = .5+.5*t; w = {up: k, dn: 1-k}
            W.append(w); continue
        ds = {n: dseg(v.co, *B[n]) for n in allow[r]}
        w = {n: 1.0/(d/G+0.35)**p for n, d in ds.items()}
        s = sum(w.values()); W.append({n: x/s for n, x in w.items()})
    nb = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        if reg[a] == reg[b]: nb[a].append(b); nb[b].append(a)
    for _ in range(smooth):
        W2 = []
        for i, w in enumerate(W):
            if not nb[i] or reg[i] == 'tent': W2.append(w); continue
            acc = dict((k, x*2) for k, x in w.items()); tot = 2.0
            for j in nb[i]:
                for k, x in W[j].items(): acc[k] = acc.get(k, 0)+x
                tot += 1
            W2.append({k: x/tot for k, x in acc.items()})
        W = W2
    o.vertex_groups.clear()
    for n in B: o.vertex_groups.new(name=n)
    vg = o.vertex_groups
    for i, w in enumerate(W):
        top = sorted(w.items(), key=lambda kv: -kv[1])[:keep]; s = sum(x for _, x in top) or 1
        for n, x in top:
            if x/s > 1e-3: vg[n].add([i], x/s, 'REPLACE')
    return {r: reg.count(r) for r in set(reg)}

def weights_hybrid(p=4.0, smooth=24, keep=4):
    """Тело — веса bone heat из rig() (без костей крыльев и щупалец), крылья — по расстоянию до своей цепочки,
    щупальца — цепочка по высоте; потом сглаживание по всем рёбрам, чтобы на стыках сетка тянулась, а не рвалась."""
    o = bpy.data.objects['cth_tripo']; me = o.data; ar = bpy.data.objects['cth_rig']
    B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in ar.data.bones}
    names = {vg.index: vg.name for vg in o.vertex_groups}
    body = [n for n in B if not n.startswith(('wing', 'tent'))]
    def dseg(pt, h, t):
        d = t-h; u = max(0.0, min(1.0, (pt-h).dot(d)/d.length_squared)); return (h+d*u-pt).length
    W = []; reg = []
    for v in me.vertices:
        q = (v.co-C)/G; r = region(q); reg.append(r)
        if r == 'tent':
            z = q.z; w = {}
            for nm, lo, hi in (('head', 5.0, 99), ('tent1', 1.0, 5.0), ('tent2', -3.4, 1.0), ('tent3', -99, -3.4)):
                if lo <= z < hi: w[nm] = 1.0
            for up, dn, b in (('head', 'tent1', 5.0), ('tent1', 'tent2', 1.0), ('tent2', 'tent3', -3.4)):
                t = (z-b)/0.8
                if abs(t) < 1: k = .5+.5*t; w = {up: k, dn: 1-k}
            W.append(w); continue
        if r == 'body':
            w = {names[x.group]: x.weight for x in v.groups if names[x.group] in body and x.weight > 1e-4}
            if not w: w = {n: 1.0/(dseg(v.co, *B[n])/G+0.35)**p for n in body}
        else:
            sd = r[1]; ch = ['spine', 'wing1_'+sd, 'wing2_'+sd, 'wing3_'+sd]
            w = {n: 1.0/(dseg(v.co, *B[n])/G+0.35)**p for n in ch}
        s = sum(w.values()); W.append({n: x/s for n, x in w.items()})
    nb = [[] for _ in me.vertices]
    for e in me.edges: a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    for _ in range(smooth):
        W2 = []
        for i, w in enumerate(W):
            if not nb[i]: W2.append(w); continue
            acc = dict((k, x*2) for k, x in w.items()); tot = 2.0
            for j in nb[i]:
                for k, x in W[j].items(): acc[k] = acc.get(k, 0)+x
                tot += 1
            W2.append({k: x/tot for k, x in acc.items()})
        W = W2
    o.vertex_groups.clear()
    for n in B: o.vertex_groups.new(name=n)
    vg = o.vertex_groups
    for i, w in enumerate(W):
        top = sorted(w.items(), key=lambda kv: -kv[1])[:keep]; s = sum(x for _, x in top) or 1
        for n, x in top:
            if x/s > 1e-3: vg[n].add([i], x/s, 'REPLACE')
    return {r: reg.count(r) for r in set(reg)}
