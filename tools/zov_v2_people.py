# zov_v2_people.py — люди второй редакции. Головы, кисти и обувь лепятся полями расстояний (numpy) и превращаются в сетку «марширующими кубами»
# (scikit-image), затем прореживаются в Blender. Исполняется из zov_v2.py. Параметры лиц — прежние таблицы HEADS / TOWNSFOLK из zov_lib.py.
import numpy as np
try: from skimage.measure import marching_cubes
except ImportError: marching_cubes = None

# ---------------------------------------------------------------- экспорт с оттенком вершин: a.tint(point) -> (r, g, b), множитель цвета (1 = без изменений)
if not hasattr(Z, '_export0'): Z._export0 = Z.export_asset; Z._final0 = Z.finalize
def _final(a):
    bm = Z._final0(a); a._co = [v.co.copy() for v in bm.verts]; a._no = [v.normal.copy() for v in bm.verts]
    if getattr(a, 'tint', None) or getattr(a, 'nfn', None):
        mi = {}
        for f in bm.faces:
            for v in f.verts: mi.setdefault(v.index, a.ml[f.material_index][0])
        a._mi = [mi.get(i, '') for i in range(len(a._co))]
    return bm
def _export(a, store):
    r = Z._export0(a, store)
    if getattr(a, 'tint', None):
        o = bytearray()
        for p, m in zip(a._co, a._mi):
            for c in a.tint(p, m): o.append(max(0, min(255, int(round(c*128)))))
        store[a.name]['t'] = base64.b64encode(bytes(o)).decode()
    if getattr(a, 'nfn', None):              # гладкие нормали прямо из поля: шов челюсти и прореживание не видны в освещении
        o = []
        for n in a.nfn(a._co, a._no, a._mi):
            x, y, z = n
            if a.flip: x, y = -x, -y
            o += [max(-127, min(127, int(round(c*127)))) for c in (x, z, -y)]
        store[a.name]['m'] = base64.b64encode(struct.pack('<%db' % len(o), *o)).decode()
    return r
Z.finalize = _final; Z.export_asset = _export

# ---------------------------------------------------------------- поля расстояний
class F:                                     # точки сетки: x (>= 0 при симметрии), y, z
    def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(p, c, r):
    x, y, z = (p.x-c[0])/r[0], (p.y-c[1])/r[1], (p.z-c[2])/r[2]; k0 = np.sqrt(x*x+y*y+z*z); k1 = np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2)+1e-9; return k0*(k0-1)/k1
def cap(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb; d = [b[i]-a[i] for i in range(3)]; L = sum(q*q for q in d) or 1e-9; px, py, pz = p.x-a[0], p.y-a[1], p.z-a[2]; t = np.clip((px*d[0]+py*d[1]+pz*d[2])/L, 0, 1)
    return np.sqrt((px-d[0]*t)**2+(py-d[1]*t)**2+(pz-d[2]*t)**2)-(ra+(rb-ra)*t)
def chain(p, pts, rs, k=.004):
    r = None
    for i in range(len(pts)-1): d = cap(p, pts[i], pts[i+1], rs[i], rs[i+1]); r = d if r is None else (smin(r, d, k) if k else np.minimum(r, d))
    return r
def rbx(p, c, h, r): qx, qy, qz = np.abs(p.x-c[0])-h[0]+r, np.abs(p.y-c[1])-h[1]+r, np.abs(p.z-c[2])-h[2]+r; return np.sqrt(np.maximum(qx, 0)**2+np.maximum(qy, 0)**2+np.maximum(qz, 0)**2)+np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0)-r
def gs(v, s): return np.exp(-(v/s)**2)
def sst(a, b, v): t = np.clip((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mesh_sdf(fn, lo, hi, h, sym=False, tris=4000, keep=None, smooth=0):
    """поле → сетка Blender: marching cubes, прореживание до tris; sym — считается половина x >= 0"""
    ax = [np.arange(lo[i], hi[i]+h, h) for i in range(3)]
    if sym: nx = int(math.ceil(hi[0]/h)); ax[0] = np.arange(0, nx+1)*h
    X, Y, Z_ = np.meshgrid(*ax, indexing='ij'); D = fn(F(X, Y, Z_)); x0 = ax[0][0]
    if sym: D = np.concatenate([D[:0:-1], D], 0); x0 = -ax[0][-1]
    D = np.pad(D.astype(np.float32), 1, constant_values=1.0); vs, fs, _, _ = marching_cubes(D, 0.0, spacing=(h, h, h)); vs = vs-h+np.array([x0, ax[1][0], ax[2][0]])
    me = bpy.data.meshes.new('t'); me.from_pydata(vs.tolist(), [], fs.tolist()); ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
    if smooth: md = ob.modifiers.new('s', 'SMOOTH'); md.factor = .5; md.iterations = smooth
    if tris and len(fs) > tris: md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = tris/len(fs); md.use_symmetry = bool(sym); md.symmetry_axis = 'X'
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); bm.from_object(ob, dg); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    bmesh.ops.beautify_fill(bm, faces=bm.faces, edges=bm.edges, method='ANGLE')
    bm.normal_update(); vol = bm.calc_volume(signed=True)
    if vol < 0: bmesh.ops.reverse_faces(bm, faces=list(bm.faces)); bm.normal_update()
    return bm
def P1(v): return F(np.array([v[0]]), np.array([v[1]]), np.array([v[2]]))

# ---------------------------------------------------------------- голова: канонические метры, центр — точка C (глаза чуть выше нуля), лицо в −Y
class Hd:
    def __init__(s, st):
        g = st.get; s.st = st; s.age = g('age', .2); s.kid = 1 if g('nl', 1.) < .72 else 0; s.fem = 1 if g('_f') else 0
        s.ex = .0318*(g('es', .04)/.04)**.7; s.ez = .017+(.004 if s.kid else 0)*0; ek = g('ew', .021)/.021; s.big = g('eyes') == 'bulge'; s.glow = g('eyes') == 'glow'
        shp = {'almond': (1.04, .95, .1, 0.), 'round': (.98, 1.18, 0., 0.), 'narrow': (1.06, .74, .06, .1), 'wide': (1.08, 1.2, .03, -.05), 'droop': (1.0, .92, -.2, .12), 'hooded': (1.02, .88, -.03, .22)}.get(g('eshape'), (1, 1, .03, 0.))
        s.ew = .0162*ek*shp[0]*(1.08 if s.kid or s.fem else 1.); s.eh = .0071*(g('eh', .0108)/.0108)**.8*shp[1]*(1.12 if s.kid or s.fem else 1.); s.tilt = g('tilt', .04)*.8+shp[2]*.8
        s.lid = max(0, min(.6, g('lid', .2)*.6+shp[3])) if not s.big else 0; s.R = .0132*(1.18 if s.big else 1.08 if s.kid else 1.); s.ey = -.0668+(.0 if not s.big else -.004)+(.0022 if g('eyes') == 'sunken' else 0)
        nl = 1+(g('nl', 1.)-1)*.8; s.nb = -.0275*nl; s.np = .0125+(g('np', .021)-.012)*.95; s.nw = .0108+(g('nw', .014)-.010)*.75; s.tipz = s.nb+.0062+g('nup', 0.)*.0028; s.hump = g('hump', 0.)*.9
        s.mz = -.0545-(nl-1)*.012; s.mw = .0212*(g('mw', .02)/.02)**.8; s.lu = .0042*(g('lu', .004)/.004)**.8; s.ll = .0056*(g('ll', .0055)/.0055)**.8; s.sm = g('smile', 0.)*1.3-(.0012 if s.age > .8 else 0)
        s.fat = g('fat', 0.); s.jw = g('jw', 1.); s.k = {'x': g('hw', 1.), 'y': g('hd', 1.), 'fl': g('fl', 1.), 'cr': g('cr', 1.)}; s.S = .97 if s.kid else (1.02 if s.fem else 1.06)
    def warp(s, C):
        k = s.k; hw = 1+(k['x']-1)*.9; fl = 1+(k['fl']-1)*.95; sd = s.st.get('_sd', 0)*1.7
        return lambda v: V((C[0]+s.S*(v[0]*hw+.0016*sin(v[2]*22+sd)), C[1]+s.S*v[1]*k['y'], C[2]+s.S*(.017+(v[2]-.017)*(fl if v[2] < .017 else k['cr'])+.0012*v[0]*sin(sd)*12)))
    def unwarp(s, C):
        k = s.k; hw = 1+(k['x']-1)*.9; fl = 1+(k['fl']-1)*.95; sd = s.st.get('_sd', 0)*1.7
        def f(p):
            z = (p[2]-C[2])/s.S-.017; z = .017+z/(fl if z < 0 else k['cr']); return ((p[0]-C[0])/s.S-.0016*sin(z*22+sd))/hw, (p[1]-C[1])/s.S/k['y'], z
        return f
    # раскрыв глаза: < 0 внутри миндалевидного окна
    def eye(s, p, grow=0.0, lid=None):
        u = (p.x-s.ex)/(s.ew+grow); v = p.z-s.ez-s.tilt*(p.x-s.ex)*.6; q = np.clip(1-u*u, 0, 1); l_ = s.lid if lid is None else lid; hu = s.eh*(1-l_)*q**.62*(1-.12*u)+grow; hl = s.eh*.74*q**.8*(1+.15*u)+grow
        return np.maximum(np.maximum(v-hu, -v-hl), (np.abs(u)-1)*s.ew)
    def mline(s, x): return s.mz+s.sm*(x/s.mw)**2+.0011*gs(x, .005)-.0009*gs(np.abs(x)-s.mw*.5, s.mw*.3)
    def base(s, p, ears=True):
        """лицо целиком, рот закрыт"""
        g = s.st.get; x, y, z = p.x, p.y, p.z; ck, ho, chn, br, jc = g('cheek', .4), g('hollow', 0.), g('chin', 0.), g('brow_r', .5), g('jc', .5); fat, age = s.fat, s.age; f_ = s.fem or s.kid
        d = ell(p, (0, .020, .054), (.0735, .0925, .086)); d = smin(d, ell(p, (0, -.030, .058), (.060, .053, .054)), .03); d = smin(d, ell(p, (0, -.026, -.012), (.0605+fat*.004, .055, .074)), .034)
        d = smin(d, ell(p, (0, -.030, -.052), ((.0455 if f_ else .0500)+fat*.004, .0500, .0500)), .030)
        jx = (.0385 if f_ else .0425)*(1+(s.jw-1)*.7)+fat*.004; cy = -.066-chn*.007+(.004 if f_ else 0); cx = (.0105 if not f_ else .006)+(s.jw-1)*.02+fat*.004
        d = smin(d, cap(p, (jx, .008, -.040), (jx*.86, -.018, -.076), .0125+jc*.002), .030); d = smin(d, cap(p, (jx*.86, -.018, -.076), (cx, cy+.004, -.096), .0125, .0150), .028); d = smin(d, ell(p, (0, cy, -.096), (.0165+cx*.35, .0165, .0150)), .024)
        d = smin(d, ell(p, (.0455, -.047, -.004), (.022, .021+ck*.003, .0135)), .024)-.0
        d = d-ck*.0028*gs(p.x-.047, .016)*gs(z+.004, .013)*gs(y+.06, .03)+ho*.0036*gs(x-.045, .017)*gs(z+.042, .018)*gs(y+.05, .04)
        if fat: d = d-fat*(.007*gs(x-.04, .024)*gs(z+.048, .026)*gs(y+.05, .05)+.010*gs(z+.108, .02)*gs(y+.035, .035)*gs(x, .045))
        # шея с кивательными мышцами
        nr = .0385 if s.fem else .036 if s.kid else .0465; nr += fat*.006; nk = cap(p, (0, .016, -.045), (0, .026, -.150), nr*.97, nr*1.04); nk = smin(nk, cap(p, (.046, .020, -.030), (.014, -.020, -.150), .007, .009), .018); nk = nk-(0 if f_ else .0045*gs(x, .009)*gs(z+.118, .010)*gs(y+.032, .02)); d = smin(d, nk, .018)
        # надбровья, переносица, нос
        d = smin(d, cap(p, (.013, -.0805-br*.002*(0 if f_ else 1), .0315), (.050, -.0645, .0330), .0075, .0065), .016)
        d = smax(d, -ell(p, (s.ex-.001, -.0905, s.ez-.001), (.0205, .0165+.003*g('socket', 1.)*.6, .0125+g('socket', 1.)*.0012)), .014)
        ty = -.0835-s.np; n_ = chain(p, [(0, -.0815, .024), (0, -.0855-s.np*.42-s.hump, s.nb*.32+.006), (0, ty+.002, s.tipz)], [.0062, .0068, .0082], .006)
        n_ = smin(n_, ell(p, (0, ty+.001, s.tipz), (.0088, .0092, .0084)), .006); n_ = smin(n_, ell(p, (s.nw, -.0835-s.np*.36, s.nb+.0032), (.0058, .0092, .0068)), .0065); d = smin(d, n_, .010)
        d = smax(d, -ell(p, (.0056, -.0835-s.np*.52, s.nb-.0028), (.0034, .0062, .0052)), .0025); d = d+.0016*gs(np.hypot(x-s.nw-.0068, z-s.nb-.004), .0045)*gs(y+.085, .02)
        # губы, носогубный желобок, складка под губой
        ml = s.mline(x); my = -.0862; u = np.clip(1-(x/(s.mw*1.05))**2, 0, 1); d = smin(d, ell(p, (0, -.070, s.mz), (.027, .0185, .021)), .016)
        up = ell(p, (.0062, my-.0006, s.mz+s.lu*.55+.0006), (s.mw*.72, .0072, s.lu)); up = np.minimum(up, ell(p, (0, my-.0004, s.mz+s.lu*.42), (s.mw*.95, .0058, s.lu*.72))); lo = ell(p, (0, my+.0006, s.mz-s.ll*.72), (s.mw*.80, .0078, s.ll)); d = smin(d, up, .005); d = smin(d, lo, .005)
        d = d+.0034*np.exp(-((z-ml)/.0014)**2)*sst(s.mw*1.12, s.mw*.8, x)*gs(y+.088, .016); d = d+.0022*gs(np.hypot(x-s.mw*1.02, z-ml), .0036)*gs(y+.08, .02)
        d = d+.0016*gs(x, .0034)*gs(z-(s.mz+s.nb)/2-.001, .006)*gs(y+.09, .014)+.0030*gs(z-s.mz+s.ll*2+.0042, .0045)*gs(x, .017)*gs(y+.085, .016)
        # веки: оболочка вокруг глазного яблока с миндалевидным разрезом
        c = (s.ex, s.ey, s.ez); sp = np.sqrt((x-c[0])**2+(y-c[1])**2+(z-c[2])**2); d = smin(d, sp-s.R-.0021, .0055); op = s.eye(p); fr = sst(-.052, -.060, y)
        d = d+.0016*np.exp(-((z-s.ez-s.tilt*(x-s.ex)*.6-s.eh*(1.75 if s.lid < .3 else 1.45)-.0012)/.0016)**2)*gs(x-s.ex, s.ew*.95)*fr   # складка верхнего века
        d = np.minimum(d, sp-s.R-.0015)                                  # складка не прорезает веко насквозь
        d = smax(d, -np.maximum(op, y+.056), .0009); d = np.maximum(d, -np.maximum(sp-s.R+.0020, y+.058))
        # возраст: мешки, носогубные складки, лоб, «гусиные лапки», межбровье
        w = max(0, age-.25)/.75
        if w:
            sg = lambda ax, az, bx, bz: np.hypot(x-ax-(bx-ax)*np.clip(((x-ax)*(bx-ax)+(z-az)*(bz-az))/((bx-ax)**2+(bz-az)**2), 0, 1), z-az-(bz-az)*np.clip(((x-ax)*(bx-ax)+(z-az)*(bz-az))/((bx-ax)**2+(bz-az)**2), 0, 1)); ff = sst(-.03, -.055, y)
            nlb = sg(s.nw+.0085, s.nb+.007, s.mw+.0085, s.mz-.002); s_ = np.where(x > (s.nw+.0085)+(s.nb+.007-z)*.55, 1, 0); d = d+w*ff*(.0024*gs(nlb, .0030)-.0020*gs(nlb-.006, .006)*s_)
            d = d-w*ff*.0016*gs(sg(s.ex-.009, s.ez-.0125, s.ex+.008, s.ez-.0122), .0042)+w*ff*.0015*gs(sg(s.ex-.012, s.ez-.0165, s.ex+.012, s.ez-.0172), .0022)
            for k_, zz in enumerate((.058, .068, .078)): d = d+w*.0011*gs(z-zz-.002*np.cos(x*70), .0022)*sst(.046, .030, x)*ff
            for k_ in (-1, 0, 1): d = d+w*.0011*gs(sg(s.ex+s.ew+.004, s.ez+k_*.0025, s.ex+s.ew+.016, s.ez+k_*.0085), .0017)*ff
            d = d+w*.0014*gs(x-.0055, .0018)*gs(z-.034, .007)*ff+w*.0012*gs(sg(s.mw+.004, s.mz-.004, s.mw+.0065, s.mz-.022), .0024)*ff
        d = np.minimum(d, np.maximum(np.maximum(sp-s.R-.0015, -np.maximum(op, y+.056)), -(sp-s.R+.0020)))   # и морщины не рвут веко
        if g('gills'): d = d+sum(.0030*gs(z+.092+k_*.0105+(y-.0)*.35, .0022) for k_ in range(3))*gs(y-.012, .022)*sst(.025, .04, x)
        if g('scar'): pass
        if ears and g('ears', True) and not g('hood') and g('hair_style') != 'kerchief':
            e = s.st.get('ear', 1.); eo = .16+s.st.get('eo', 0.)*16; X0 = .0705; q = F((x-X0)*cos(eo)-(y-.012)*sin(eo), (x-X0)*sin(eo)+(y-.012)*cos(eo), z-.006); q.y = q.y-.006
            o = ell(q, (.0062, .004, .004), (.0052, .0175*e, .0285*e)); rim = np.abs(np.hypot((q.y-.004)/(.0148*e), (q.z-.005)/(.0245*e))-1)*.0185*e; o = smax(o, -(ell(q, (.0125, .000, .001), (.0072, .0100*e, .0165*e))), .003); o = smin(o, np.maximum(np.hypot(rim, q.x-.0095)-.0024, -(q.z+.012+.4*(-.004-q.y))), .003); o = smin(o, ell(q, (.0075, -.004, -.0205*e), (.0038, .0062, .0072)), .004); d = smin(d, o, .006)
        return d
    def jawreg(s, p):  # < 0: нижняя губа, подбородок
        x = p.x; top = p.z-np.where(x < s.mw, s.mline(x), s.mz+s.sm-(x-s.mw)*.55); return np.maximum(np.maximum(top, (p.y+.030)*.8+(x*.40)), -(p.z+.112)*.9+(p.y+.055)*.5)
    def head(s, p):
        d = s.base(p); d = smax(d, p.z-.112, .01) if s.st.get('hat') else d; r = s.jawreg(p); d = d+.0022*sst(.0010, -.008, r); cav = ell(p, (0, -.064, s.mz-.005), (s.mw*.98, .024, .0095)); return smax(d, -cav, .0016)
    def jaw(s, p):
        d = s.base(p, False); r = s.jawreg(p); e = sst(-.014, .0005, r); lip = sst(s.mw*1.15, s.mw*.9, p.x)*sst(-.012, -.003, p.z-s.mz+.0)*0+sst(s.mw*1.2, s.mw*.92, p.x)*sst(s.mz-.010, s.mz-.003, p.z); d = d+.0013*e*(1-lip); return np.maximum(smax(d, r-.0002, .0012), -(d+.0105))
def nrm(fn, v, e=.0012):
    q = F(np.array([v[0]+e, v[0]-e, v[0], v[0], v[0], v[0]]), np.array([v[1], v[1], v[1]+e, v[1]-e, v[1], v[1]]), np.array([v[2], v[2], v[2], v[2], v[2]+e, v[2]-e])); q.x = np.abs(q.x); d = fn(q); n = V((d[0]-d[1], d[2]-d[3], d[4]-d[5])); return n.normalized() if n.length > 1e-9 else V((0, 0, 1))
def d1(fn, v): return float(fn(F(np.abs(np.array([v[0]])), np.array([v[1]]), np.array([v[2]])))[0])
def onto(fn, v, h=0.0, it=5):
    v = V(v)
    for _ in range(it): v = v-nrm(fn, v)*(d1(fn, v)-h)
    return v
def ribbon(pts, nrms, w, arch=.55):
    """прядь: выгнутая лента из трёх рядов вершин, сужается к концу"""
    bm = bmesh.new(); R_ = []; n = len(pts)
    for i, p in enumerate(pts):
        t = i/(n-1); d = (pts[min(i+1, n-1)]-pts[max(i-1, 0)]).normalized(); s = d.cross(nrms[i]); s = s.normalized() if s.length > 1e-6 else V((1, 0, 0)); ww = w*(min(1, .45+t*2.2))*(1-t**3*.94); R_.append([bm.verts.new(p-s*ww-nrms[i]*ww*arch*.6), bm.verts.new(p+nrms[i]*ww*arch), bm.verts.new(p+s*ww-nrms[i]*ww*arch*.6)])
    for a_, b_ in zip(R_, R_[1:]):
        for j in (0, 1): bm.faces.new((a_[j+1], b_[j+1], b_[j], a_[j]))
    return bm
def grow_lock(fn, p0, flow, L, steps, h0, h1, rr, grav=0.0, free=1.1, curl=0.0):
    """путь пряди вдоль поверхности fn: направление flow, высота h0→h1; после доли free прядь свисает свободно"""
    p = onto(fn, p0, h0); P_, N_ = [p], [nrm(fn, p)]; ph = rr.uniform(0, 6.28)
    for i in range(1, steps+1):
        t = i/steps; n = N_[-1]; d = flow(p, t)+V((0, 0, -grav*t)); 
        if t < free: d = d-n*d.dot(n)
        d = d.normalized() if d.length > 1e-6 else V((0, 0, -1)); q = p+d*(L/steps)
        if curl: s = d.cross(n); q = q+s*sin(ph+t*9)*curl+n*cos(ph+t*9)*curl*.5
        dd = d1(fn, q); hh = h0+(h1-h0)*t
        if t < free: q = q-nrm(fn, q)*(dd-hh)
        elif dd < h0: q = q+nrm(fn, q)*(h0-dd)
        n2 = nrm(fn, q); P_.append(q); N_.append(n2); p = q
    return P_, N_
HAIRW = {'short': .0068, 'side': .0080, 'slick': .0072, 'tousled': .0085, 'fringe': .0062, 'curly': .0062, 'bun': .0070, 'tightbun': .0062, 'ponytail': .0072, 'wavy': .0090, 'long': .0085, 'braids': .0072}
def hairline(H_, st):
    hs = st.get('hair_style', 'short'); rec = st.get('recede', 0.); f_ = H_.fem or H_.kid
    xs = [0, .5, .85, 1.15, 1.42, 1.62, 1.85, 2.3, pi]; zs = [.092+rec*.030, .090+rec*.036, .070+rec*.02, .042, .004 if not f_ else .018, .036, -.004, -.050, -.060]
    if hs in ('bun', 'tightbun', 'ponytail', 'braids'): zs[-2:] = [-.040, -.052]
    def lim(x, y): at = np.arctan2(np.abs(x), -(y-.012)); return np.interp(at, xs, zs)+.0016*np.sin(np.abs(x)*330)*(at < 1)
    def reg(p):
        r = lim(p.x, p.y)-p.z; at = np.arctan2(np.abs(p.x), -(p.y-.012))
        if hs == 'fringe': r = np.maximum(r, np.maximum(p.z-.074, (1.22-at)*.07))
        if st.get('hat'): r = np.maximum(r, p.z-.070)
        return r
    return reg
def hair(a, H_, W_, st, m, m2):
    hs = st.get('hair_style', 'short')
    if hs in ('none', 'kerchief') or st.get('hood'): return
    rr = random.Random(int(st.get('_sd', 1)*10)+3); fn = lambda p: H_.base(p, False); reg = hairline(H_, st); part = st.get('part', 0.); px = .024*(1 if part > 0 else -1 if part < 0 else 0); hat = st.get('hat'); tie = hs in ('bun', 'tightbun', 'ponytail', 'braids'); th = .0042 if hs in ('slick', 'fringe') or tie else .0075
    def add(bm, mm): [setattr(v, 'co', W_(v.co)) for v in bm.verts]; a.add(bm, mm)
    add(mesh_sdf(lambda p: smax(H_.base(p, False)-th, reg(p)+.0035, .006), (0, -.105, -.075), (.098, .135, .160), .0036, True, 1300), m)
    bun = V((0, .108, .060)) if hs != 'tightbun' else V((0, .098, .104)); crown = V((px*.6, .052, .142))
    def flow(p, t):
        if hs in ('bun', 'tightbun', 'ponytail'): return (bun if hs != 'ponytail' else V((0, .112, .030)))-p
        if hs == 'braids': return V((copysign(.082, p.x), .012, -.020))-p if abs(p.x) > .003 else V((.4, .1, -1))
        if hs == 'slick': return V((p.x*2, 1, -.12-max(0, p.y)*9))
        if hs == 'fringe': return V((0, .55, -1))
        if hs in ('side', 'long', 'wavy') or part:
            s = 1 if p.x > px else -1; return V((s*1.0, .30 if p.y < .03 else .15, -.25-abs(p.x)*16)) if p.z > .03 else V((0, .22 if hs == 'side' else .05, -1))
        d = p-crown; return V((d.x, d.y*.9, -.35-max(0, .1-p.z)*9))+V((0, -.02, 0))
    n = {'short': 210, 'side': 170, 'slick': 110, 'tousled': 210, 'fringe': 90, 'curly': 230, 'bun': 110, 'tightbun': 110, 'ponytail': 110, 'wavy': 120, 'long': 120, 'braids': 110}.get(hs, 130); L = {'short': .034, 'side': .066, 'slick': .085, 'tousled': .040, 'fringe': .032, 'curly': .026, 'bun': .075, 'tightbun': .075, 'ponytail': .078, 'wavy': .10, 'long': .11, 'braids': .07}.get(hs, .04); w = HAIRW.get(hs, .007)
    k = 0; tr = 0; gold = 2.399963
    while k < n and tr < n*9:      # равномерно по сфере черепа (спираль Фибоначчи со сдвигом)
        z = 1-2*((tr*.7548776662+.13) % 1); g = ((tr*.5698402910+.37) % 1)*6.28318; tr += 1; q = V((sqrt(1-z*z)*cos(g)*.074, .02+sqrt(1-z*z)*sin(g)*.094, .045+z*.092))
        if q.z < -.07: continue
        q = onto(fn, q, .004); at = atan2(abs(q.x), -(q.y-.012)); e = float(reg(P1((abs(q.x), q.y, q.z)))[0])
        if e > -.0025: continue
        k += 1; ed = max(0, 1+e/.02); ll = L*rr.uniform(.75, 1.25)*(1-.35*ed); free = 1.1; grav = 0; h0, h1 = th*.8, th+(rr.uniform(.0022, .0075) if not tie and hs != 'slick' else rr.uniform(.0012, .0026)); cu = 0
        if hs in ('long', 'wavy') and not hat or hs == 'long':
            if q.z < .055 or q.y > .02: free = .45; grav = .9; ll = rr.uniform(.12, .17) if hs == 'long' else rr.uniform(.13, .20)
            if hs == 'wavy': cu = .0035
        if hs == 'tousled' or st.get('tousle'): h1 += rr.uniform(.002, .010)*(st.get('tousle', 1.)); free = .75
        if hs == 'curly': cu = .0065; h1 = th+rr.uniform(.002, .009); free = 2
        steps = 7 if hs in ('long', 'wavy') else 6 if hs == 'curly' else 5; jx = V((rr.uniform(-.25, .25), rr.uniform(-.2, .2), 0)); P_, N_ = grow_lock(fn, q, lambda p, t: flow(p, t).normalized()+jx*(0 if tie else 1), ll, steps, h0, h1, rr, grav, free, cu)
        if hat and max(p.z for p in P_) > .082: continue
        add(ribbon(P_, N_, w*rr.uniform(.55, 1.1)), m if rr.random() < .62 else m2)
    if hs in ('bun', 'tightbun'):
        r0 = .030 if hs == 'bun' else .025; c = bun+V((0, .012, .004 if hs == 'bun' else .010)); add(sph(r0, r0*.8, r0, at=c, seg=16, rings=10), m2)
        for j in range(16):     # витки пучка
            t0 = j/16*6.283; P_ = []; N_ = []
            for i in range(8): t = i/7; r = r0*(1.06-.75*t); g = t0+t*2.4; o = V((cos(g)*r, sqrt(max(0, 1-(r/r0/1.08)**2))*r0*.86+.0015, sin(g)*r)); P_.append(c+o); N_.append(o.normalized())
            add(ribbon(P_, N_, .0062), m if j % 3 else m2)
    if hs in ('ponytail', 'braids'):
        ends = [(V((0, .108, .028)), V((0, .5, -1)))] if hs == 'ponytail' else [(V((s*.078, .018, -.030)), V((s*.25, -.1, -1))) for s in (-1, 1)]
        for c, dr in ends:
            add(tube([c+V((cos(t)*.0135, -.002, sin(t)*.0135)) if hs == 'ponytail' else c+V((cos(t)*.012, sin(t)*.012, -.012)) for t in [i/12*6.283 for i in range(13)]], .0042, 6, False, False), a.m('ribbon', st.get('ribbon', '#7a2a2a')))
            if hs == 'ponytail':
                for j in range(26):
                    g = j*gold; r = .013*sqrt((j+.5)/26); P_, N_ = [], []
                    for i in range(8): t = i/7; o = V((cos(g)*r*(1+1.3*sin(t*2.6)), 0, 0)); p = c+V((0, .030*sin(min(1, t*1.6)*1.57)+sin(g)*r*(1+1.2*sin(t*2.6)), -.21*t**1.25*(.8+.2*cos(j)))); P_.append(p+o); N_.append(V((cos(g), sin(g)+.35, .1)).normalized())
                    add(ribbon(P_, N_, .0075), m if j % 3 else m2)
            else:
                sx = copysign(1, c.x)
                for i in range(8):   # коса: перехлёстывающие дольки
                    for q_ in (-1, 1): z0 = -.014-i*.021; b = c+V((sx*.006*sin(i*.8), -.012*i/8, z0)); r = .0125*(1-i*.05); add(tube([b+V((q_*r*.9, -.004, .008)), b+V((q_*r*.55, -.008, -.004)), b+V((-q_*r*.25, -.004, -.017))], [r*.45, r*.72, r*.3], 7), m if (i+q_) % 2 else m2)
                b = c+V((sx*.004, -.012, -.186)); add(tube([b+V((cos(t)*.0062, sin(t)*.0062, 0)) for t in [i/10*6.283 for i in range(11)]], .0032, 5, False, False), a.m('ribbon', st.get('ribbon', '#7a2a2a'))); add(tube([b, b+V((0, -.002, -.02)), b+V((0, 0, -.036))], [.006, .009, .001], 7), m)
def beard_reg(H_, st, kind):
    mz, mw, ll = H_.mz, H_.mw, H_.ll
    if kind == 'full': xs, zs, lo = [0, .3, .62, .95, 1.25, 1.5, 1.7], [mz-ll*2.4, mz-ll*2.2, mz-.002, -.020, .002, .030, .034], -.135
    elif kind == 'goatee': xs, zs, lo = [0, .3, .5, .56, 3], [mz-ll*2.4, mz-ll*2.2, mz-.012, -.09, -.2], -.125
    elif kind == 'chops': xs, zs, lo = [0, .85, .95, 1.2, 1.7], [-.2, -.2, -.052, -.012, .034], -.092
    else: xs, zs, lo = [0, .35, .7, 1.05, 1.4, 1.7], [-.078, -.074, -.056, -.034, .0, .034], -.125
    def reg(p):
        at = np.arctan2(p.x, -(p.y-.0)); return np.maximum(np.maximum(p.z-np.interp(at, xs, zs), lo-p.z), (at-1.62)*.07)
    return reg
def beard(a, H_, W_, st, m, m2):
    k_ = st.get('beard')
    if k_ not in ('full', 'goatee', 'chops', 'chinstrap'): return
    rr = random.Random(int(st.get('_sd', 1)*7)+5); bl = st.get('blen', .03); reg = beard_reg(H_, st, k_); full = k_ in ('full', 'goatee'); th = .0062 if full else .0048; fn = lambda p: H_.base(p, False)
    dr = lambda p: th*sst(0, -.012, reg(p))+(bl*.42*gs(p.x, .034)*sst(-.075, -.105, p.z)*sst(.0, -.045, p.y) if full else 0)
    def add(bm, mm): [setattr(v, 'co', W_(v.co)) for v in bm.verts]; a.add(bm, mm)
    add(mesh_sdf(lambda p: smax(fn(p)-dr(p), reg(p), .004), (0, -.135, -.175), (.092, .045, .045), .0036, True, 900), m); n = {'full': 120, 'goatee': 44, 'chops': 60, 'chinstrap': 70}[k_]; k = tr = 0
    while k < n and tr < n*30:
        g = rr.uniform(-1.6, 1.6); z = rr.uniform(-.115, .034); tr += 1; q = onto(fn, V((sin(g)*.08, -cos(g)*.09, z)), .002)
        if float(reg(P1((abs(q.x), q.y, q.z)))[0]) > -.001: continue
        k += 1; c = max(0, 1-abs(g)/1.1); L = (.024+bl*(.5+.7*c)*(1 if z < -.06 else .45)) if full else .017; P_, N_ = grow_lock(fn, q, lambda p, t: V((p.x*(3 if not full else -2.5*t), -.10*c, -1)), L*rr.uniform(.8, 1.2), 5, th*.4, th+.004+(bl*.35*c if full else 0), rr, .4, .5 if full else 1.1); add(ribbon(P_, N_, rr.uniform(.0045, .0068)), m if rr.random() < .65 else m2)
def mustache(a, H_, W_, st, m, m2):
    b = st.get('beard'); kind = st.get('mus') or {'full': 'walrus', 'goatee': 'mustache', 'mustache': 'mustache', 'walrus': 'walrus', 'handlebar': 'handlebar', 'pencil': 'pencil', 'chevron': 'chevron'}.get(b)
    if not kind: return
    L, w, dz, up, n = {'mustache': (.022, .0036, -.35, 0, 13), 'walrus': (.026, .0052, -.95, 0, 17), 'handlebar': (.034, .0036, -.15, .016, 12), 'pencil': (.017, .0017, -.25, 0, 11), 'chevron': (.017, .0046, -.75, 0, 13)}[kind]; rr = random.Random(9); fn = lambda p: H_.base(p, False); z0 = (H_.mz+H_.lu*1.4+H_.nb)/2-(.002 if kind != 'pencil' else .003)
    for s in (-1, 1):
        for i in range(n):
            t = i/(n-1); x = .0012+t*(H_.mw*.92); z = z0+rr.uniform(-.0014, .0018)*(1 if kind != 'pencil' else .4)-(t*t*.004 if kind != 'handlebar' else 0); P_, N_ = grow_lock(fn, V((s*x, -.095, z)), lambda p, u: V((s*1.0, 0, dz-t*.4+(up*95*u*u if up else 0))), L*rr.uniform(.75, 1.1)*(1-.35*t), 4, .0012, .0036 if kind != 'pencil' else .0014, rr)
            bm = ribbon(P_, N_, w*rr.uniform(.8, 1.15)); [setattr(v, 'co', W_(v.co)) for v in bm.verts]; a.add(bm, m if rr.random() < .65 else m2)
def hatv2(a, H_, W_, st):
    hat = st.get('hat')
    if not hat: return
    hc = st.get('hat_col', '#4a3a2a'); m = a.m('hat' if hat not in ('straw', 'sunhat', 'beanie') else 'cloth_hat', hc); m2 = a.m('hat2', mix(hc, '#000000', .25)); mb = a.m('hatband', st.get('band', '#1e1a16')); sx, sy, cy = .0815, .1010, .016; N_ = 40; rr = random.Random(3)
    def shell_(prof, fx=None, dent=None, wob=.0):
        bm = bmesh.new(); R_ = []
        for r, z in prof:
            row = []
            for i in range(N_):
                g = i/N_*6.283; c, s = cos(g), sin(g); v = V((c*sx*r, cy+s*sy*r, z)); v = v+V((0, 0, wob*sin(g*5+z*90)*max(0, r-.4)))
                if fx: v = fx(v, r, g)
                if dent: v = dent(v, r)
                row.append(bm.verts.new(v))
            R_.append(row)
        for p, q in zip(R_, R_[1:]):
            for i in range(N_): j = (i+1) % N_; bm.faces.new((p[i], p[j], q[j], q[i]))
        t = bm.verts.new(sum((v.co for v in R_[-1]), V((0, 0, 0)))/N_); [bm.faces.new((R_[-1][i], R_[-1][(i+1) % N_], t)) for i in range(N_)]; bm.normal_update()
        if True:
            up = sum(1 for f in bm.faces if f.normal.dot(f.calc_center_median()-V((0, cy, .05))) > 0)
            if up < len(bm.faces)/2: bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
        [setattr(v, 'co', W_(v.co)) for v in bm.verts]; return bm
    def brim(r1, z, fx, t=.0030, r0=.98):
        bm = bmesh.new(); rs = [r0, (r0*2+r1)/3, (r0+r1*2)/3, r1, r1*1.012, r1, (r0+r1*2)/3, (r0*2+r1)/3, r0]; zz = [t]*4+[t/2]+[0]*4; R_ = [[bm.verts.new(fx(V((cos(i/N_*6.283)*sx*r, cy+sin(i/N_*6.283)*sy*r, z+q)), r, i/N_*6.283)) for i in range(N_)] for r, q in zip(rs, zz)]
        for p, q in zip(R_, R_[1:]):
            for i in range(N_): j = (i+1) % N_; bm.faces.new((p[i], q[i], q[j], p[j]))
        bm.normal_update(); [setattr(v, 'co', W_(v.co)) for v in bm.verts]; return bm
    band = lambda z0, z1, r0, r1, mm: a.add(shell_ring([(r0, z0), (r0+.012, z0+.0015), (r1+.012, z1-.0015), (r1, z1)]), mm)
    def shell_ring(prof):
        bm = bmesh.new(); R_ = [[bm.verts.new(W_(V((cos(i/N_*6.283)*sx*r, cy+sin(i/N_*6.283)*sy*r, z)))) for i in range(N_)] for r, z in prof]
        for p, q in zip(R_, R_[1:]):
            for i in range(N_): j = (i+1) % N_; bm.faces.new((p[i], p[j], q[j], q[i]))
        return bm
    if hat == 'fedora':
        fx = lambda v, r, g: v+V((0, 0, max(0, r-1)*(.050*abs(cos(g))**1.5-.030*max(0, -sin(g))-.004*max(0, sin(g))))); a.add(brim(1.56, .066, fx), m); dn = lambda v, r: v-V((0, 0, .020*gs1(v.x, .018)*max(0, min(1, (v.z-.115)/.03))*min(1, 1.25-r*.55)))-V((copysign(.010, v.x)*gs1(v.y+.055, .03)*max(0, min(1, (v.z-.105)/.03)) if abs(v.x) > .01 else 0, 0, 0))
        a.add(shell_([(1.0, .066), (1.02, .080), (1.0, .105), (.96, .130), (.88, .150), (.72, .160), (.45, .161), (.2, .160)], None, dn), m); band(.068, .090, 1.01, 1.015, mb); a.add(rbox(.007, .020, .018, W_(V((sx*1.045, cy+.006, .079))), .003), mb)
    elif hat == 'bowler': fx = lambda v, r, g: v+V((0, 0, max(0, r-1)*.050*abs(cos(g))**1.2-max(0, r-1)*.012*abs(sin(g)))); a.add(brim(1.34, .068, fx, .004), m); a.add(shell_([(1.0, .068), (1.02, .085), (1.01, .108), (.95, .130), (.82, .149), (.6, .162), (.32, .168), (.1, .170)]), m); band(.070, .086, 1.01, 1.02, mb)
    elif hat == 'beanie':
        rib = lambda v, r, g: V((v.x*(1+.012*sin(g*26)), cy+(v.y-cy)*(1+.012*sin(g*26)), v.z)); a.add(shell_([(1.02, .058), (1.05, .075), (1.03, .100), (.95, .125), (.78, .147), (.5, .163), (.2, .170)], lambda v, r, g: V((v.x*(1+.006*sin(g*20)), v.y+.10*max(0, v.z-.12), v.z)), None, .001), m)
        a.add(shell_ring_fx(W_, [(1.02, .046), (1.085, .048), (1.10, .062), (1.085, .078), (1.03, .080)], sx, sy, cy, 78, rib), mb)
    elif hat == 'flatcap': a.add(shell_([(1.02, .066), (1.08, .078), (1.12, .094), (1.06, .110), (.85, .121), (.5, .127), (.15, .128)], lambda v, r, g: v+V((0, -.016*max(0, (v.z-.066)/.06), .020*max(0, -v.y/.1)*-1*max(0, (v.z-.07)/.06)*.55))), m); visor(a, W_, m2, sx, sy, cy, .070, 1.34, .012); knob_ = W_(V((0, cy-.012, .129))); a.add(sph(.005, .005, .003, at=knob_, seg=8, rings=5), m2)
    elif hat == 'captain':
        a.add(shell_([(1.02, .064), (1.03, .088), (1.20, .108), (1.24, .114), (1.18, .120), (.8, .124), (.3, .125)], lambda v, r, g: v+V((0, 0, .014*max(0, -sin(g))*max(0, (v.z-.088)/.03)))), m); band(.064, .088, 1.03, 1.035, mb); visor(a, W_, mb, sx, sy, cy, .068, 1.36, .022); br = a.m('brass', '#a8873c'); c = W_(V((0, cy-sy*1.07, .082))); a.add(tube([c+V((cos(t)*.009, 0, sin(t)*.009)) for t in [i/12*6.283 for i in range(13)]], .002, 5, False, False), br); a.add(rbox(.003, .003, .022, c, .001), br); a.add(rbox(.013, .003, .003, c+V((0, 0, .006)), .001), br); a.add(tube([W_(V((cos(t)*sx*1.05, cy+sin(t)*sy*1.05, .0675))) for t in [pi+.25+i/12*(pi-.5) for i in range(13)]], .0028, 5), br)
    elif hat == 'souwester': fx = lambda v, r, g: v+V((0, .055*max(0, sin(g))**2*max(0, r-1), -max(0, r-1)*(.030+.085*max(0, sin(g))**2))); a.add(brim(1.46, .070, fx, .0035), m); a.add(shell_([(1.02, .070), (1.02, .090), (.96, .115), (.8, .138), (.55, .152), (.2, .158)], lambda v, r, g: V((v.x*(1+.018*cos(g*8)), cy+(v.y-cy)*(1+.018*cos(g*8)), v.z))), m); band(.070, .080, 1.01, 1.02, mb)
    elif hat in ('straw', 'sunhat'): wd_ = 1.62 if hat == 'straw' else 1.9; fx = lambda v, r, g: v+V((0, 0, max(0, r-1)*(.012*sin(g*3+1)-(.055 if hat == 'sunhat' else .008)))); a.add(brim(wd_, .072, fx, .0028), m); a.add(shell_([(1.0, .072), (1.02, .090), (.98, .112), (.9, .126), (.6, .131), (.2, .132)]), m); band(.074, .094, 1.01, 1.01, mb); a.add(tube([W_(V((sx*1.05, cy+.01, .084))), W_(V((sx*1.2, cy+.03, .080))), W_(V((sx*1.35, cy+.045, .070)))], [.006, .008, .001], 5), mb)
    elif hat == 'beret': a.add(shell_([(1.02, .066), (1.05, .074), (1.30, .086), (1.36, .098), (1.2, .110), (.8, .118), (.3, .121)], lambda v, r, g: v+V((.018*max(0, (v.z-.07)/.04), 0, -.10*max(0, v.x)*max(0, (v.z-.074)/.04)))), m); band(.062, .074, 1.03, 1.03, m2)
def gs1(v, s): return exp(-(v/s)**2)
def shell_ring_fx(W_, prof, sx, sy, cy, N_, fx):
    bm = bmesh.new(); R_ = [[bm.verts.new(W_(fx(V((cos(i/N_*6.283)*sx*r, cy+sin(i/N_*6.283)*sy*r, z)), r, i/N_*6.283))) for i in range(N_)] for r, z in prof]
    for p, q in zip(R_, R_[1:]):
        for i in range(N_): j = (i+1) % N_; bm.faces.new((p[i], p[j], q[j], q[i]))
    return bm
def visor(a, W_, m, sx, sy, cy, z, r1, drop):
    bm = bmesh.new(); R_ = []; n = 16
    for r, dz in ((1.0, .003), (1.18, 0), (r1, -.002), (r1*1.005, -.005), (1.18, -.0035), (1.0, -.001)):
        row = []
        for i in range(n+1): g = pi+.42+i/n*(pi-.84); e = 1-abs(i/n*2-1)**3; rr_ = 1+(r-1)*(.25+.75*e); row.append(bm.verts.new(W_(V((cos(g)*sx*rr_, cy+sin(g)*sy*rr_, z+dz-drop*(rr_-1)/.3)))))
        R_.append(row)
    for p, q in zip(R_, R_[1:]):
        for i in range(n): bm.faces.new((p[i], p[i+1], q[i+1], q[i]))
    face_away(bm, W_(V((0, cy-sy, z)))); a.add(bm, m)

def head2(a, C, skin, st, part, nm):
    st = dict(st); st['_sd'] = sum(map(ord, nm)) % 97; st['_f'] = nm.startswith(('wom', 'kid_body_1', 'kid_pale')); H_ = Hd(st); W_ = H_.warp(C); U_ = H_.unwarp(C); g = st.get; hc = g('hair', '#3a2a1e'); bc = g('beard_c', hc); sk = a.m('skin', skin); S_ = hx(skin)
    def put(bm, m): [setattr(v, 'co', W_(v.co)) for v in bm.verts]; a.add(bm, m)
    lip = hx(mix(skin, g('lip_c', '#9a4a42'), .60 if H_.fem else .34)); lipk = [min(1.4, lip[i]/max(.05, S_[i])) for i in range(3)]; stub = g('stubble', 0.); blush = g('blush', 0.)+(.12 if H_.kid else .05); age = H_.age; rv = random.Random(4); spots = [(rv.uniform(-.055, .055), rv.uniform(-.045, .08), rv.uniform(.0015, .0035)) for _ in range(26 if age > .7 else 0)]; frk = [(rv.gauss(0, .024), rv.gauss(-.012, .010), rv.uniform(.0010, .0018)) for _ in range(46)] if g('freckles') else []
    def tint(p, m):
        if m != 'skin': return (1, 1, 1)
        x, y, z = U_(p); X = abs(x); c = [1., 1., 1.]
        def mul(k, q): 
            for i in range(3): c[i] *= 1+(q[i]-1)*k
        fr = max(0, min(1, (-.03-y)/.03)); ml = H_.mz+H_.sm*(X/H_.mw)**2; u = X/(H_.mw*1.02)
        if u < 1.15 and y < -.05:
            q = max(0, 1-u*u); hu = H_.lu*(1.75*q**.55)*(1-.25*gs1(X, .004)); hl = H_.ll*1.75*q**.6; v = z-ml; e = (v/hu if v > 0 else -v/hl) if hu > 1e-5 and hl > 1e-5 else 9; mul(max(0, min(1, (1.18-e)/.3)), lipk); mul(.55*gs1(v, .0014)*(1 if u < 1.05 else 0), (.42, .30, .30))
            if y > -.0775 and X < H_.mw*1.0 and abs(v+.004) < .013: mul(1, (.20, .10, .10))   # полость рта
        mul((.14+blush*1.8)*gs1(X-.044, .017)*gs1(z+.014, .016)*fr, (1.06, .82, .78)); mul((.35+blush)*gs1(X, .012)*gs1(z-H_.tipz, .012)*fr, (1.05, .84, .80)); mul(.35*max(0, min(1, (X-.071)/.008)), (1.06, .80, .75))
        sk_ = (.20+.22*g('socket', 1.)*.7+.25*max(0, age-.3)); mul(sk_*gs1(X-H_.ex, .017)*gs1(z-H_.ez+.002, .0125)*fr, (.74, .64, .66)); w = max(0, age-.25)/.75
        if stub and fr > 0: r = float(beard_reg(H_, {**st}, 'full')(P1((X, y, z)))[0]); mul(stub*.85*max(0, min(1, -r/.012))*(1 if y < .03 else 0), (.62, .66, .70)); mul(stub*.7*gs1(X, .02)*gs1(z-(H_.mz+H_.nb)/2-.002, .006)*fr, (.64, .67, .70))
        for sx_, sz_, sr in spots: mul(.35*gs1(hypot(x-sx_, z-sz_), sr*1.6), (.78, .68, .60))
        for sx_, sz_, sr in frk: mul(.75*fr*gs1(hypot(x-sx_, z-sz_), sr*1.5), (.74, .58, .46))
        if g('scar'): e_ = g('scar'); t = max(0, min(1, (.045-z)/.095)); mul(.9*gs1(x-e_*(.034+.010*t), .0022)*fr*(1 if -.05 < z < .045 else 0), (1.22, .92, .90))
        if g('gills'): mul(.7*max(0, min(1, (X-.025)/.012))*sum(gs1(z+.092+k*.0105+y*.35, .0026) for k in range(3))*gs1(y-.012, .022), (.50, .36, .36))
        n_ = .5+.5*Z.nz(V((x, y, z)), 60, 2)*2 if hasattr(Z, 'nz') else .5; mul(.05*max(0, min(1, n_)), (.88, .80, .80)); return c
    a.tint = tint; k_ = H_.k; hw_ = 1+(k_['x']-1)*.9; fl_ = 1+(k_['fl']-1)*.95
    def nfn(co, no, mi):
        ix = [i for i, m in enumerate(mi) if m == 'skin']; out = [tuple(n) for n in no]
        if not ix: return out
        P = np.array([U_(co[i]) for i in ix]); N = np.array([out[i] for i in ix]); e = .0007; fn = (lambda p: H_.base(p, part == 'head')); ax = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        ev = lambda Q: fn(F(np.abs(Q[:, 0]), Q[:, 1], Q[:, 2])); d0 = ev(P); G = np.stack([(ev(P+np.array(q)*e)-ev(P-np.array(q)*e))/2/e for q in ax], 1); G[:, 0] /= hw_; G[:, 1] /= k_['y']; G[:, 2] /= np.where(P[:, 2] < .017, fl_, k_['cr']); G /= np.linalg.norm(G, axis=1)[:, None]+1e-9
        w = np.clip((.0034-np.abs(d0))/.0010, 0, 1)*np.clip(((G*N).sum(1)-.45)/.25, 0, 1); R = N*(1-w)[:, None]+G*w[:, None]; R /= np.linalg.norm(R, axis=1)[:, None]+1e-9
        for i, q in zip(ix, R): out[i] = tuple(q)
        return out
    a.nfn = nfn
    if part == 'lids':
        a.nfn = None
        if H_.glow: return a.add(mk_lid(H_, W_, C, 1), a.m('fd_hollow', '#0a0806')) or a.add(mk_lid(H_, W_, C, -1), a.m('fd_hollow', '#0a0806'))
        a.tint = a.nfn = None; m = a.m('fd_lidc', mix(skin, '#3a1c18', .12)); lk = a.m('fd_lash', mix(g('brow_c', hc), '#000000', .5))
        for s in (-1, 1): a.add(mk_lid(H_, W_, C, s), m); a.add(tube([W_(eyep(H_, s, u, -.55, .0030)) for u in [-1+i/5 for i in range(11)]], .0007, 3), lk)
        return
    if part == 'jaw':
        put(mesh_sdf(H_.jaw, (0, -.112, -.122), (.075, .01, H_.mz+.012), .0022, True, 1100), sk); m = a.m('beard', bc); beard(a, H_, W_, st, m, a.m('beard2', mix(bc, '#000000', .28))); return
    put(mesh_sdf(H_.head, (0, -.128, -.158), (.100, .122, .150), .0022, True, 6200), sk)
    # зубы
    if not st.get('hood'): put(tube([V((x, -.0785-.0045*(1-(x/H_.mw)**2), H_.mz+.0002)) for x in [H_.mw*.78*(i/6-1) for i in range(13)]], .0030, 5), a.m('fd_teeth', '#b9ae96'))
    # глазные яблоки: белок с розоватым краем, радужка с тёмным лимбом, зрачок, блик
    if H_.glow:
        for s in (-1, 1): put(sph(H_.R*.98, at=(s*H_.ex, H_.ey, H_.ez), seg=16, rings=10), a.m('fd_hollow', '#0a0806')); put(sph(.0040, .002, .0040, at=(s*H_.ex, H_.ey-H_.R, H_.ez), seg=10, rings=6), a.m('fd_glow', '#ffd27a', .8))
    else:
        ic = g('iris', '#3a2a1c'); mt_ = [a.m('fd_eyewhite', mix(g('white', '#cfc8b8'), '#ffffff', .05)), a.m('fd_iris', mix(ic, '#e8d8b0', .12)), a.m('fd_iris2', mix(ic, '#000000', .55)), a.m('fd_pupil', '#080605')]; mg = a.m('fd_glint', '#f4efe2', .35); ir = .0071*(1.12 if H_.kid or H_.fem else 1.)*(1.1 if H_.big else 1.)
        for s in (-1, 1):
            R = H_.R; bm = bmesh.new(); R_ = []; lk_ = V((s*.03+g('look', 0.)*.1, -1, -.02)).normalized(); u_ = lk_.cross(V((0, 0, 1))).normalized(); w_ = u_.cross(lk_); rs = [0, .42*ir, .84*ir, ir, ir*1.35, R*.8, R*.985]; n = 20; c = V((s*H_.ex, H_.ey, H_.ez))
            for r in rs[1:]: h = sqrt(max(0, R*R-r*r))+(.0006 if r < ir*1.01 else 0); R_.append([bm.verts.new(c+lk_*h+(u_*cos(i/n*6.283)+w_*sin(i/n*6.283))*r) for i in range(n)])
            o = bm.verts.new(c+lk_*(R+.0006)); fm = {}
            for i in range(n): fm[bm.faces.new((o, R_[0][i], R_[0][(i+1) % n]))] = 3
            for k in range(len(R_)-1):
                for i in range(n): fm[bm.faces.new((R_[k][i], R_[k+1][i], R_[k+1][(i+1) % n], R_[k][(i+1) % n]))] = (1, 2, 0, 0, 0)[k]
            bm.normal_update()
            if next(iter(fm)).normal.dot(lk_) < 0: [f.normal_flip() for f in bm.faces]
            bm.faces.index_update(); L_ = [mt_[fm[f]] for f in bm.faces]; [setattr(v, 'co', W_(v.co)) for v in bm.verts]; it = iter(L_); a.add(bm, lambda f: next(it)); gp = c+lk_*(R+.0009)+u_*.0022*(-1)+w_*.0024; put(sph(.00125, .0004, .00125, at=gp, seg=6, rings=4), mg)
            # ресницы по краю верхнего века
            lk = a.m('fd_lash', mix(g('brow_c', hc), '#000000', .55)); a.add(tube([W_(eyep(H_, s, u, 1.0, .0024)) for u in [-1.02+i/6*1.02 for i in range(13)]], [.0004+.0007*(1-abs(i/6-1)**2)*(1.35 if H_.fem else 1) for i in range(13)], 4), lk)
            if H_.fem: [a.add(tube([W_(eyep(H_, s, .35+.13*i, 1.0, .0024)), W_(eyep(H_, s, .40+.16*i, 1.22, .0058))], [.0005, .0001], 3), lk) for i in range(5)]
    # брови: короткие волоски, лежащие вдоль надбровья
    if g('brow', True):
        fn = lambda p: H_.base(p, False); bt = g('bt', .0045); by = .0165+(g('by', 1.9)-1.9)*.004+H_.eh*.35; m = a.m('fd_brow', g('brow_c', hc)); m2 = a.m('fd_brow2', mix(g('brow_c', hc), '#000000', .3)); rr = random.Random(6); n = int(13+bt*1500)
        for s in (-1, 1):
            for i in range(n): t = (i+.5)/n; x = .0095+t*.0385; z = H_.ez+by+g('barc', .3)*.012*(1-(t*2-1.25)**2)*.5-g('bang', 0.)*(t-.4)*.018+rr.uniform(-.5, .5)*bt*(1.15-.8*t); P_, N_ = grow_lock(fn, V((s*x, -.09, z)), lambda p, u, t=t: V((s*1., 0, .55-1.0*t)), .0098*rr.uniform(.8, 1.15), 2, .0005, .0016, rr); bm = ribbon(P_, N_, bt*.24*rr.uniform(.8, 1.2)); [setattr(v, 'co', W_(v.co)) for v in bm.verts]; a.add(bm, m if rr.random() < .7 else m2)
    hair(a, H_, W_, st, a.m('hair', hc), a.m('hair2', mix(hc, '#000000', .26))); mustache(a, H_, W_, st, a.m('beard', bc), a.m('beard2', mix(bc, '#000000', .28))); hatv2(a, H_, W_, st)
    if g('hair_style') == 'kerchief':
        sc = g('scarf', '#6a3a34'); m = a.m('kerchief', sc); m2 = a.m('kerchief2', mix(sc, '#000000', .25)); rg = lambda p: np.interp(np.arctan2(p.x, -(p.y-.012)), [0, .6, 1.0, 1.4, 2.2, pi], [.080, .070, .020, -.060, -.105, -.110])-p.z
        put(mesh_sdf(lambda p: np.maximum(smax(H_.base(p, False)-.0105-.0022*np.sin(p.z*60+p.y*90+p.x*40)-.006*sst(.05, .1, p.y), rg(p), .004), -(H_.base(p, False)-.001)), (0, -.11, -.125), (.105, .145, .172), .0034, True, 1700), m); a.add(tube([W_(V((sin(t)*.070, -.012-cos(t)*.055, -.062-.058*cos(t)))) for t in [-1.5+i/12*3 for i in range(13)]], .0075, 6), m2); k = W_(V((0, -.075, -.122))); a.add(sph(.012, .010, .010, at=k, seg=10, rings=7), m); [a.add(tube([k, k+V((s*.016, -.012, -.022)), k+V((s*.024, -.010, -.050))], [.006, .011, .002], 6), m) for s in (-1, 1)]
    if g('eyepatch'):
        e = g('eyepatch'); pm = a.m('leather', '#17120f'); bm = bmesh.new(); c = V((e*H_.ex, H_.ey-H_.R-.0045, H_.ez)); o = bm.verts.new(c+V((0, -.0028, 0))); R_ = [bm.verts.new(c+V((cos(t)*.0215, .0075*abs(cos(t))**2+(.004 if e*cos(t) > 0 else 0), sin(t)*(.0165 if sin(t) > 0 else .0205)))) for t in [i/20*6.283 for i in range(20)]]; [bm.faces.new((o, R_[(i+1) % 20], R_[i])) for i in range(20)]; face_away(bm, V((0, 0, .01))); put(bm, pm); fn = lambda p: H_.base(p, False)
        for sd in (-1, 1): P_ = [onto(fn, V((sin(t)*.078*sd, -cos(t)*.092+.012, .022+e*sd*sin(t)*.022+(.010*t*.3))), .0095 if t > .9 and g('hair_style') != 'none' else .0018) for t in [.12+i/9*3.0 for i in range(10)]]; a.add(tube([W_(p) for p in P_], .0019, 4), pm)
    if g('mole'): p = onto(lambda p: H_.base(p, False), V((.027*g('mole'), -.09, H_.mz+.007)), .0002); put(sph(.0022, .0014, .0021, at=p, seg=8, rings=5), a.m('fd_mole', mix(skin, '#2a1410', .7)))
    if g('earring'): gm = a.m('fd_gold', '#c89a3a'); [a.add(tube([W_(V((s*.0805, .006+sin(t)*.0062, -.0235+cos(t)*.0075))) for t in [k/12*6.283 for k in range(13)]], .0011, 5, False, False), gm) for s in (-1, 1)]
    if g('pipe'): w = a.m('pipewood', '#3a2418'); p = V((H_.mw*.62, -.088, H_.mz)); put(tube([p, p+V((.008, -.026, -.006)), p+V((.012, -.050, -.018))], [.0028, .0030, .0042], 7), w); put(lathe([(.0045, -.030), (.0105, -.026), (.0125, -.008), (.0115, .004), (.0085, .004), (.0085, -.006), (0, -.007)], 14, T=Tr(*(p+V((.013, -.055, 0))))), w)
    if g('glasses'):
        fr = a.m('fd_frames', g('frame_c', '#2a2622')); sq = g('glasses') == 'square'; lw = .0205 if not sq else .0215; lh = .0185 if not sq else .0135; y0 = H_.ey-H_.R-.0085
        for s in (-1, 1):
            e_ = 1. if not sq else .5; put(tube([V((s*H_.ex+copysign(abs(cos(t))**e_, cos(t))*lw, y0+.0040*(abs(cos(t)))*(1 if s*cos(t) > 0 else .3), H_.ez-.001+copysign(abs(sin(t))**e_, sin(t))*lh)) for t in [k/28*6.283 for k in range(29)]], .00115, 5, False, False), fr); x = H_.ex+lw; put(tube([V((s*x, y0+.004, H_.ez+.004)), V((s*(x+.010), y0+.010, H_.ez+.0045)), V((s*.0775, -.020, H_.ez+.004)), V((s*.0800, .008, H_.ez+.002)), V((s*.0785, .024, H_.ez-.012)), V((s*.0765, .030, H_.ez-.024))], .0011, 5), fr)
        put(tube([V(((H_.ex-lw)*(i/3-1), y0+.001-.002*(1-abs(i/3-1)), H_.ez+.003+.004*(1-abs(i/3-1)**2))) for i in range(7)], .0012, 5), fr)
    if st.get('hood'): hood2(a, H_, W_, C)
def eyep(H_, s, u, k, out):
    """точка на оболочке века: u — вдоль разреза, k = 1 верхний край, −1 нижний"""
    q = max(0, 1-u*u); hu = H_.eh*(1-H_.lid)*q**.62*(1-.12*u); hl = H_.eh*.74*q**.8*(1+.15*u); dx = u*H_.ew; dz = (hu if k > 0 else hl)*k+H_.tilt*dx*.6; R = H_.R+out; return V((s*(H_.ex+dx), H_.ey-sqrt(max(1e-8, R*R-dx*dx-dz*dz)), H_.ez+dz))
def mk_lid(H_, W_, C, s):
    def lidp(u, t):                       # запас в долях миллиметра, а не в долях разреза: узкие глаза тоже закрываются
        q = max(0, 1-u*u); hu = H_.eh*(1-H_.lid)*q**.62*(1-.12*u)+.0016; hl = H_.eh*.74*q**.8*(1+.15*u)+.0014; dx = u*H_.ew; dz = hu-(hu+hl)*t+H_.tilt*dx*.6; R = H_.R+.0023+.0007*sin(t*3.14); return V((s*(H_.ex+dx), H_.ey-sqrt(max(1e-8, R*R-dx*dx-dz*dz)), H_.ez+dz))
    bm = bmesh.new(); G_ = [[bm.verts.new(W_(lidp(u, j/5))) for u in [-1.06+i*.212 for i in range(11)]] for j in range(6)]
    for p, q in zip(G_, G_[1:]):
        for i in range(10): bm.faces.new((p[i], p[i+1], q[i+1], q[i]))
    return face_away(bm, W_(V((s*H_.ex, H_.ey, H_.ez))))
def hood2(a, H_, W_, C):
    """глубокий капюшон со складками, внутри темнота"""
    m = a.m('robe2', '#32131a'); inn = a.m('hood_in', '#0c0708'); fo = lambda p: .0035*np.sin(p.y*70+p.z*55)+.003*np.sin(p.z*48-p.y*30+p.x*60)
    def sh(p, g): d = ell(p, (0, .024, .040), (.112+g, .128+g, .135+g)); d = smin(d, cap(p, (0, .05, -.06), (0, .06, -.20), .115+g, .150+g), .05); d = smin(d, cap(p, (0, .09, .12), (0, .175, .125), .045+g, .012+g), .05); return d
    op = lambda p: np.maximum(ell(p, (0, -.13, .005), (.082, .16, .118)), p.y+.012)
    def f(p): o = sh(p, .006)-fo(p)*sst(-.10, .0, p.y); return np.maximum(smax(o, -op(p), .012), -(sh(p, -.0165)))
    bm = mesh_sdf(f, (0, -.16, -.235), (.21, .245, .215), .0055, True, 5200); [setattr(v, 'co', W_(v.co)) for v in bm.verts]; cc = W_(V((0, .03, .02))); a.add(bm, lambda f: inn if f.normal.dot(f.calc_center_median()-cc) < 0 and f.calc_center_median().z > C[2]-.2 else m)
HEADN = [n for n in HEADS]
def _reg_heads():
    for n in HEADN:
        skin, k, st = HEADS[n]
        for p in ('head', 'jaw', 'lids'): BUILDERS[n+'_'+p] = ((lambda a, n=n, p=p, skin=skin, st=st: head2(a, (0, -.012, HEAD_Z*head_kz(n)-.012), skin, st, p, n)), {'ao': .85 if p != 'lids' else 0., 'ground': False, 'aod': .05}); crisp(n+'_'+p)
_reg_heads(); grp('v2_heads.json', *[n+'_'+p for n in HEADN for p in ('head', 'jaw', 'lids')])

# ================================================================ тело и одежда: профиль торса с грудью, лопатками и ягодицами; слои ткани со складками и подгибом
def tlevels(cfg):
    k, kd, kz = cfg.get('k', 1.), cfg.get('kd', 1.), cfg.get('kz', 1.); fat = cfg.get('fat', 0.)
    if cfg.get('sex') == 'f': L = [(.76, .13, .1, 0), (.84, .165, .112, 0), (.92, .172, .116, 0), (1.02, .140, .1, -.004), (1.10, .134, .098, -.008), (1.22, .150, .112, -.014), (1.3, .158, .112, -.014), (1.37, .164, .100, -.006), (1.41, .165, .090, .001), (1.440, .158, .081, .006), (1.466, .130, .073, .009), (1.490, .092, .064, .011), (1.51, .070, .058, .012), (1.54, .052, .050, .012), (1.64, .046, .046, .014)]
    else: L = [(.74, .13, .095, 0), (.8, .160, .106, 0), (.88, .168, .112, 0), (.98, .156, .106, -.004), (1.1, .156, .110, -.008), (1.24, .176, .120, -.012), (1.34, .188, .118, -.010), (1.405, .190, .104, -.002), (1.438, .187, .095, .003), (1.466, .158, .087, .008), (1.490, .116, .077, .010), (1.512, .084, .069, .011), (1.535, .066, .060, .012), (1.57, .060, .056, .012), (1.64, .056, .052, .014)]
    out = []
    for (z, rx, ry, yo) in L:
        if fat: b = fat*gs1(z-1.02, .16*1.41); rx += b*.035; ry += b*.055; yo -= b*.04
        rx *= 1+(cfg.get('shw', 1.)-1)*gs1(z-1.37, .13)+(cfg.get('hipw', 1.)-1)*gs1(z-.86, .13); ry *= 1+cfg.get('chest', 0.)*gs1(z-1.26, .1); yo += cfg.get('hunch', 0.)*.05*gs1(z-1.38, .12); out.append((z*kz, rx*k, ry*k*kd, yo*k))
    return out
def prof_(cfg, z):
    L = tlevels(cfg); i = 0
    if z <= L[0][0]: q = L[0]
    elif z >= L[-1][0]: q = L[-1]
    else:
        while L[i+1][0] < z: i += 1
        u = (z-L[i][0])/(L[i+1][0]-L[i][0]); g = lambda j, k: L[max(0, min(len(L)-1, j))][k]
        q = [0]+[.5*(2*g(i, k)+(g(i+1, k)-g(i-1, k))*u+(2*g(i-1, k)-5*g(i, k)+4*g(i+1, k)-g(i+2, k))*u*u+(-g(i-1, k)+3*g(i, k)-3*g(i+1, k)+g(i+2, k))*u**3) for k in (1, 2, 3)]
    rx, ry, yo = q[1], q[2], q[3]; zz = z/cfg.get('kz', 1.); nk = max(0, min(1, (zz-1.515)/.035)); k = cfg.get('k', 1.); r = (.043 if cfg.get('sex') != 'f' else .036)*(.6+.4*k); rx += (r-rx)*nk; ry += (r-ry)*nk; yo += (.012-yo)*nk; return rx, ry, yo
def bpt(cfg, t, z, grow=0.0, fold=0.0, wr=1.0):
    """точка поверхности тела или слоя одежды: t — угол (3π/2 — спереди), z — высота; fold — доля складок от вылета grow"""
    rx, ry, yo = prof_(cfg, z); kz = cfg.get('kz', 1.); k = cfg.get('k', 1.); zz = z/kz; c, s = cos(t), sin(t); fem = cfg.get('sex') == 'f'; e = .84; g = grow
    f = -s; ax = abs(c); d = 0.0; ph = cfg.get('_ph', 0)
    if fem: d += (.030+.05*cfg.get('chest', 0.))*k*max(0, f)*(gs1(ax-.40, .24))*gs1(zz-1.285, .062)-.004*max(0, f)*gs1(ax, .15)*gs1(zz-1.285, .05)
    else: d += .010*k*max(0, f)*gs1(ax-.45, .30)*gs1(zz-1.33, .07)-.0035*max(0, f)*gs1(ax, .10)*gs1(zz-1.30, .12)
    d += .018*k*max(0, -f)*gs1(ax-.42, .34)*gs1(zz-.89, .075)+.007*max(0, -f)*gs1(ax-.5, .25)*gs1(zz-1.36, .08)-.006*max(0, -f)*gs1(ax, .10)*gs1(zz-1.18, .22)
    if g > .012: d *= max(.35, 1-g*9)
    if fold: # драпировка: неровные вертикальные складки, глубже к подолу
        a = fold*g; sw = nz(V((c*1.6, s*1.6, z*1.2+ph)), 1.0, 7)*2.2; d += a*(.55*sin(t*9+sw*2+ph)+.35*sin(t*5+z*2.4+sw*3+ph*2)+.22*sin(t*17+sw*4))
    if wr and zz < 1.50: # мятая ткань: на талии и под мышками
        w = wr*(.0036+.0075*gs1(zz-1.04, .09)*(1 if g < .03 else .5)+.0060*ax*gs1(zz-1.30, .08)); d += w*(nz(V((c*2.2+ph, s*2.2, zz*13+ax*3)), 1.0, 3)*1.5+.6*sin(zz*62+c*5+nz(V((c, s, zz*3)), 1.4, 5)*7)*gs1(zz-1.04, .09))
    return V((copysign(abs(c)**e, c)*(rx+g+d), copysign(abs(s)**e, s)*(ry+g+d)+yo, z))
def tring_at(cfg, z, grow=0.0, n=48, fold=0.0): return [bpt(cfg, 2*pi*i/n, z, grow, fold) for i in range(n)]
def tring(z, rx, ry, yo, n=16, grow=0.0, fold=0.0): return [V((copysign(abs(cos(2*pi*i/n))**.84, cos(2*pi*i/n))*(rx+grow), copysign(abs(sin(2*pi*i/n))**.84, sin(2*pi*i/n))*(ry+grow)+yo, z)) for i in range(n)]
def rowsz(z0, z1, st=.034): n = max(1, int(abs(z1-z0)/st+.5)); return [z0+(z1-z0)*i/n for i in range(n+1)]
def grid(rows, closed, flip=False):
    bm = bmesh.new(); R_ = [[bm.verts.new(p) for p in r] for r in rows]; n = len(rows[0])
    for p, q in zip(R_, R_[1:]):
        for i in range(n if closed else n-1): j = (i+1) % n; f = (p[i], q[i], q[j], p[j]); bm.faces.new(f if not flip else tuple(reversed(f)))
    return bm
def torso(a, cfg):
    kz = cfg.get('kz', 1.); cfg['_ph'] = (sum(map(ord, a.name)) % 13)*.7; cm = a.m('cloth', cfg['cloth']); c2 = a.m('cloth2', cfg.get('cloth2', mix(cfg['cloth'], '#000000', .2))); sk = a.m('skin', cfg['skin']); tr = a.m('trousers', cfg.get('trousers', '#33302c')); fem = cfg.get('sex') == 'f'; pants = not fem and not cfg.get('robe'); a.done = True; n = 44
    lo = .925 if pants else .80; up = [tring_at(cfg, z*kz, .004, n) for z in rowsz(1.515, lo, .030)]; a.add(grid(up, True), cm); a.add(grid([tring_at(cfg, z*kz, -.001, 26) for z in (1.61, 1.57, 1.545, 1.525, 1.505, 1.47)], True), sk)
    if pants:
        P_ = [tring_at(cfg, z*kz, .010-.004*(i == 0), n) for i, z in enumerate(rowsz(.985, .79, .030))]; L_ = P_[-1]; P_ += [[V((p.x*.93, p.y*.9, p.z-.022*kz)) for p in L_], [V((p.x*.5, p.y*.5, p.z-.030*kz)) for p in L_], [V((0, 0, L_[0].z-.030*kz)) for p in L_]]; a.add(grid(P_, True), tr)
        if not cfg.get('nobelt'): beltv(a, cfg, .955*kz, .040*kz, .014, a.m('belt', cfg.get('belt', '#3a2e22')))
    return cm, c2
def beltv(a, cfg, z, h, g, m, buckle=True):
    a.add(grid([tring_at(cfg, z+dz*h, g+dg, 40) for dz, dg in ((.5, -.004), (.5, .003), (.35, .0055), (-.35, .0055), (-.5, .003), (-.5, -.004))], True), m)
    if buckle: br = a.m('brass', '#8f7436'); p = bpt(cfg, 1.5*pi, z, g+.008, 0, 0); a.add(tube([p+V((copysign(abs(cos(t))**.4, cos(t))*h*.62, 0, copysign(abs(sin(t))**.4, sin(t))*h*.62)) for t in [i/16*6.283 for i in range(17)]], .0028, 5, False, False), br); a.add(rbox(h*1.1, .003, .004, p, .001), br)
def tfront(cfg, z, w, g):
    """угол, на котором передний край лежит на расстоянии w от середины"""
    if w <= 0: return 0.0
    lo, hi = 0.0, 1.5
    for _ in range(14):
        m = (lo+hi)/2
        if abs(bpt(cfg, 1.5*pi+m, z, g, 0, 0).x) < w: lo = m
        else: hi = m
    return lo
def lip_(rows, inw=.010, dz=.0):
    """подгиб: последний ряд заворачивается внутрь — у ткани появляется толщина"""
    r = rows[-1]; c = sum(r, V((0, 0, 0)))/len(r); f = lambda p, k, h: V((p.x-(p.x-c.x)*k/max(.05, hypot(p.x-c.x, p.y-c.y)), p.y-(p.y-c.y)*k/max(.05, hypot(p.x-c.x, p.y-c.y)), p.z+h)); return rows+[[f(p, inw*.45, -.0035) for p in r], [f(p, inw, 0) for p in r], [f(p, inw*1.3, .035) for p in r]]
def garment(a, cfg, zs, grows, mat, halfw, front=False, fold=0.0, n=44):
    rows = []; zl = rowsz(zs[0], zs[-1], .032)
    for z in zl:
        g = at_z(zs, grows, z); phi = tfront(cfg, z, halfw(z), g); t0, t1 = (1.5*pi-phi, 1.5*pi+phi) if front else (1.5*pi+phi, 3.5*pi-phi); m = n if not front else max(8, min(n, 14)); row = [bpt(cfg, t0+(t1-t0)*i/m, z, g, fold*(1.2 if not front else .6), 1.0 if not front else .5) for i in range(m+1)]
        for s in (0, -1):    # подгиб переднего края
            p = row[s]; q = row[1] if s == 0 else row[-2]; ed = [p+(p-q).normalized()*.003+V((0, .0045 if p.y < .05 else -.0045, 0)), p+(q-p).normalized()*.012+V((0, .0085 if p.y < .05 else -.0085, 0))]; row = [ed[1], ed[0]]+row if s == 0 else row+[ed[0], ed[1]]
        rows.append(row)
    a.add(grid(lip_(rows), False), mat)
def skirtl(a, cfg, zs, grows, mat, fold=.0, cut=None, inner=None):
    n = 60; grows = [g+.007 for g in grows]; rows = [tring_at(cfg, z, at_z(zs, grows, z), n, fold*1.5+.04) for z in rowsz(zs[0], zs[-1], .040 if abs(zs[0]-zs[-1]) > .5 else .026)]; bm = grid(lip_(rows), True)
    if cut: bmesh.ops.delete(bm, geom=[f for f in bm.faces if cut(f.calc_center_median())], context='FACES')
    a.add(bm, mat)
def collar(a, cfg, z0, z1, g, mat):
    """отложной воротник: стойка вокруг шеи, перегиб и лежащее на плечах крыло с острыми концами; g — пышность"""
    n = 34; kz = cfg.get('kz', 1.); k = .6+.4*cfg.get('k', 1.); fem = cfg.get('sex') == 'f'; R = (.054 if not fem else .046)*k+g*.35; op = .16; rows = []; yo = prof_(cfg, 1.50*kz)[2]; h1 = max(.030*kz, min(.075*kz, z1-z0)); zb = 1.508*kz
    for (h, dr, w) in ((-.25, .010, 0), (0, .002, 0), (.5, .000, 0), (1.0, .002, 0), (1.10, .006, 0), (1.02, .012, .2), (.7, .017, .5), (.2, .026, .8), (-.35, .040, 1), (-.42, .038, 1), (-.30, .030, .9)):
        row = []
        for i in range(n+1):
            u = i/n; t = 1.5*pi+op+(2*pi-op*2)*u; fr = max(0, 1-min(u, 1-u)/.17); z = zb+h1*h-w*fr*(.030+g*.4)*kz; rr_ = R+dr*(1+g*14)+.010*fr*w; x = cos(t)*rr_; y = sin(t)*rr_*.94+yo+.004
            if h > .4: z += .010*kz*(-sin(t))*-.6*(1-fr*.3)      # сзади воротник выше
            if w >= .8:      # крыло ложится на плечи и грудь
                b = bpt(cfg, t, z, .010+.004*w, 0, 0); q = hypot(b.x, b.y-yo)
                if hypot(x, y-yo) < q: x, y = b.x*(.0+1), b.y
            row.append(V((x, y, z)))
        rows.append(row)
    bm = grid(rows, False); bm.normal_update(); q = sum((f.normal.x*f.calc_center_median().x+f.normal.y*(f.calc_center_median().y-yo)) for f in list(bm.faces)[n*7:n*8]); bmesh.ops.reverse_faces(bm, faces=bm.faces) if q < 0 else None; a.add(bm, mat)
def pline(P_, n):
    """n+1 точек на ломаной; изломы сохраняются"""
    L_ = [0]; [L_.append(L_[-1]+hypot(b[0]-a_[0], b[1]-a_[1])) for a_, b in zip(P_, P_[1:])]; T_ = L_[-1] or 1; o = []
    for i in range(n+1):
        q = T_*i/n; j = 0
        while j < len(P_)-2 and L_[j+1] < q-1e-9: j += 1
        u = (q-L_[j])/max(1e-9, L_[j+1]-L_[j]); u = max(0, min(1, u)); o.append((P_[j][0]+(P_[j+1][0]-P_[j][0])*u, P_[j][1]+(P_[j+1][1]-P_[j][1])*u))
    return o
def cband(a, bvh, C, top, bot, mat, off, side=0):
    """накладная деталь (лацкан, карман, галстук): плотная сетка лежит на ткани, край с толщиной"""
    if side != 0: return Z._cband0(a, bvh, C, top, bot, mat, off, side)
    ln = lambda P_: sum(hypot(b[0]-c_[0], b[1]-c_[1]) for c_, b in zip(P_, P_[1:])); st = .011; ks = [max(1, int(max(hypot(top[i+1][0]-top[i][0], top[i+1][1]-top[i][1]), hypot(bot[i+1][0]-bot[i][0], bot[i+1][1]-bot[i][1]))/st+.99)) for i in range(len(top)-1)]
    ex = lambda P_: [P_[0]]+[(P_[i][0]+(P_[i+1][0]-P_[i][0])*j/k, P_[i][1]+(P_[i+1][1]-P_[i][1])*j/k) for i, k in enumerate(ks) for j in range(1, k+1)]; A_, B_ = ex(top), ex(bot); m = max(1, int(max(hypot(p[0]-q[0], p[1]-q[1]) for p, q in zip(A_, B_))/st+.99)); G = []
    def pr(x, z, o):
        loc, n, i_, d_ = bvh.ray_cast(V((x+C[0], -.6, z+C[2])), V((0, 1, 0)), 1.2)
        if loc is None: return None
        n = V((n.x*.6, min(n.y, -.25), n.z*.6)).normalized(); return loc+n*o
    for i in range(m+1):
        row = [pr(p[0]+(q[0]-p[0])*i/m, p[1]+(q[1]-p[1])*i/m, off+.0022) for p, q in zip(A_, B_)]; G.append(row)
    if any(q is None for r_ in G for q in r_): return
    # сгладить вылет, чтобы деталь не повторяла каждую морщинку и не ныряла в ткань
    for _ in range(3):
        Y = [[q.y for q in r_] for r_ in G]
        for i in range(m+1):
            for j in range(len(G[0])): nb = [Y[u][v] for u, v in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)) if 0 <= u <= m and 0 <= v < len(G[0])]; G[i][j].y = min(Y[i][j], sum(nb)/len(nb)*.8+Y[i][j]*.2)
    w = len(G[0]); dn = lambda q: V((q.x, q.y+off+.010, q.z)); full = [[dn(q) for q in G[0]]]+G+[[dn(q) for q in G[-1]]]; full = [[dn(r_[0]) if 0 < i < len(full)-1 else r_[0]]+r_+[dn(r_[-1]) if 0 < i < len(full)-1 else r_[-1]] for i, r_ in enumerate(full)]
    bm = grid(full, False); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update(); q = sum(f.normal.y*f.calc_area() for f in bm.faces); bmesh.ops.reverse_faces(bm, faces=bm.faces) if q > 0 else None; a.add(bm, mat)
def lapels(a, cfg, mat, zk, openw, low=1.18):
    kz = cfg.get('kz', 1.); bv = body_bvh(a); O = V((0, 0, 0)); k = cfg.get('k', 1.); zz = [(1.488, .030), (1.462, .078), (1.438, .096), (1.432, .062), (1.420, .092), (1.36, .082), (1.28, .054), (1.22, .026), (low, .003)]
    for s_ in (-1, 1): cband(a, bv, O, [(s_*(at_z(zk, openw, z*kz)*.96), z*kz) for z, w in zz], [(s_*(at_z(zk, openw, z*kz)+w*k), (z+(.004 if w > .09 else 0))*kz) for z, w in zz], mat, .0045)
def coat(a, cfg, mat, trim, zs, grows, openw, lapel=True, fold=.10):
    kz = cfg.get('kz', 1.); zk = [z*kz for z in zs]; garment(a, cfg, zk, grows, mat, lambda z: at_z(zk, openw, z), fold=fold+.06)
    if lapel and openw[0] > .02: lapels(a, cfg, trim, zk, openw)
def welt(a, cfg, mat, x, z, w=.055, tilt=.012):
    bv = body_bvh(a); [cband(a, bv, V((0, 0, 0)), [(s_*x, z+.012), (s_*(x+w), z+.012+tilt)], [(s_*x, z-.012), (s_*(x+w), z-.012+tilt)], mat, .003) for s_ in (-1, 1)]
def patch_pocket(a, cfg, mat, edge, x0, x1, z0, z1):
    bv = body_bvh(a); O = V((0, 0, 0)); xm = (x0+x1)/2
    for s_ in (-1, 1): cband(a, bv, O, [(s_*x0, z1), (s_*x1, z1)], [(s_*(x0+.004), z0), (s_*(x1-.004), z0)], mat, .003); cband(a, bv, O, [(s_*(x0-.004), z1+.010), (s_*xm, z1+.010), (s_*(x1+.004), z1+.010)], [(s_*(x0-.002), z1-.020), (s_*xm, z1-.030), (s_*(x1+.002), z1-.020)], edge, .008)
    bv = body_bvh(a); [disc_on(a, bv, s_*xm, z1-.017, .006, a.m('button', '#2a2016'), .001) for s_ in (-1, 1)]
def disc_on(a, bv, x, z, r, mat, off=.002, h=.004, holes=True):
    loc, n, i_, d_ = bv.ray_cast(V((x, -.6, z)), V((0, 1, 0)), 1.2)
    if loc is None: return
    if n.y > 0: n = -n
    T = Tr(*(loc+n*off)) @ V((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4(); a.add(lathe([(r*.7, 0), (r, h*.35), (r, h*.75), (r*.86, h), (r*.72, h*.72), (0, h*.72)], 12, T=T), mat)
def buttons(a, bv, pts, mat, r=.009, off=.004):
    for (x, z) in pts: disc_on(a, bv, x, z, r*1.05, mat, max(.0005, off*.35))
def apron_trim(a, col, kz, hem_z):
    bv = body_bvh(a); O = V((0, 0, 0)); d = a.m('aprontrim', mix(col, '#000000', .16)); m = a.m('apron_p', mix(col, '#000000', .06)); cband(a, bv, O, [(-.085, .86*kz), (.085, .86*kz)], [(-.080, .72*kz), (.080, .72*kz)], m, .006); cband(a, bv, O, [(-.086, .866*kz), (.086, .866*kz)], [(-.086, .846*kz), (.086, .846*kz)], d, .009); [cord(a, [(x*.128, .985*kz), (x*.132, .80*kz), (x*.128, (hem_z+.03)*kz)], .0022, d, .004) for x in (-1, 1)]; cord(a, [(0, .85*kz), (0, .725*kz)], .0018, d, .008)
def scarf2(a, cfg, m, dk, kz):
    rr = random.Random(5)
    for k in range(3): P_ = []; r_ = []; z = 1.548-.026*k; n = 30; [(P_.append(bpt(cfg, 2*pi*i/n, 1.50*kz, -.010+.012*k, 0, 0)*1.0), r_.append(.0165+.0035*sin(i*1.9+k*2))) for i in range(n+1)]; P_ = [V((p.x, p.y, (z+.010*sin(i*.42+k)-(.030 if k else .012)*max(0, -sin(2*pi*i/n)))*kz)) for i, p in enumerate(P_)]; a.add(tube(P_, r_, 9, False, False), m if k != 1 else dk)
    for s, ln in ((1, .30), (.35, .22)):
        bv = body_bvh(a); rows = []; n = 9
        for j in range(n+1): z = (1.485-ln*j/n)*kz; x = .045*s+.012*sin(j*.7+s); w = .032+.004*sin(j*1.3); rows.append([onb(bv, x+w*(i/4*2-1), z, .010+.007*cos((i/4*2-1)*4+j*.3)) for i in range(5)])
        a.add(dbl(grid(rows, False)), m if s == 1 else dk); [a.add(tube([rows[-1][i], rows[-1][i]+V((rr.uniform(-.004, .004), -.002, -.028))], [.003, .0012], 4), dk) for i in range(5)]
_person0 = person
def person(a, B_):
    B_ = dict(B_); w = list(B_.get('wear', [])); sc = [i for i in w if i[0] == 'scarf']; bl = [i for i in w if i[0] == 'belt']; B_['wear'] = [i for i in w if i[0] not in ('scarf', 'belt')]; _person0(a, B_); cfg = {k: B_[k] for k in ('k', 'kd', 'kz', 'fat', 'shw', 'hipw', 'chest', 'hunch', 'sex') if k in B_}; kz = cfg.get('kz', 1.)
    for i in bl: beltv(a, cfg, .962*kz, .052*kz, .040, a.m('belt_'+i[1].lstrip('#'), i[1]))
    for i in sc: scarf2(a, cfg, a.m('scarf_'+i[1].lstrip('#'), i[1]), a.m('scarf2_'+i[1].lstrip('#'), mix(i[1], '#000000', .18)), kz)
# ---- рукава, штанины: трубы со складками у сгиба
def limb(rows, n=18, fold=None, cap0=True, cap1=True, sx=1.0):
    """rows: (z, rx, ry, x, y); fold(t, z) — прибавка к радиусу"""
    R_ = [[V((x+cos(t)*(rx+(fold(t, z) if fold else 0)), y+sin(t)*(ry+(fold(t, z) if fold else 0)), z)) for t in [2*pi*i/n for i in range(n)]] for z, rx, ry, x, y in rows]
    if cap0: R_ = [[V((rows[0][3], rows[0][4], rows[0][0]+rows[0][1]*.12))]*n]+R_
    if cap1: R_ = R_+[[V((rows[-1][3], rows[-1][4], rows[-1][0]-rows[-1][1]*.12))]*n]
    return grid(R_, True)
def spl(keys, n):
    """гладкая интерполяция строк по высоте"""
    o = []; 
    for i in range(n+1):
        z = keys[0][0]+(keys[-1][0]-keys[0][0])*i/n; j = 0
        while j < len(keys)-2 and z < keys[j+1][0]: j += 1
        a_, b_ = keys[j], keys[j+1]; u = max(0, min(1, (z-a_[0])/(b_[0]-a_[0]))); u = u*u*(3-2*u); o.append((z,)+tuple(a_[k]+(b_[k]-a_[k])*u for k in range(1, 5)))
    return o
dome = lambda r, z0, n=4, h=.95: [(z0+r*cos(q)*h, r*sin(q)) for q in [(i+1)/(n+1)*pi/2 for i in range(n)]]
wrk = lambda t, z, zc, s, A_, f=95, k=2.2: A_*gs1(z-zc, s)*(sin(z*f+cos(t)*k+1.4*sin(t*2+z*20))+.5*sin(z*f*.53+t*3))
crisp('arm_up', 'arm_lo', 'robe_up', 'robe_lo', 'leg_up', 'leg_lo', 'stock_lo', 'foot', 'shoe', 'hand_R', 'hand_L', 'fing_R', 'fing_L', 'fist_R', 'fist_L')
grp('v2_limbs.json', 'arm_up', 'arm_lo', 'robe_up', 'robe_lo', 'leg_up', 'leg_lo', 'stock_lo', 'foot', 'shoe', 'hand_R', 'hand_L', 'fing_R', 'fing_L', 'fist_R', 'fist_L', 'wpn_crowbar', 'wpn_club', 'wpn_torch')
@asset('arm_up', ao=.7, ground=False, aod=.1)
def _(a):
    U = ARM_L[0]; K = [(z, r, r*.97, 0, 0) for z, r in dome(.055, -.022, 5, .60)]+spl([(-.022, .056, .060, 0, 0), (-.09, .062, .060, 0, .003), (-.20, .054, .053, 0, .002), (-U, .051, .051, 0, 0)], 13)+[(-U-.028, .046, .046, 0, 0), (-U-.044, .026, .026, 0, 0)]
    a.add(limb(K, 18, lambda t, z: wrk(t, z, -U, .080, .0075)+wrk(t, z, -.075, .05, .0048, 70)+.0016*sin(t*3+z*22)), a.m('cloth', '#808080'))
@asset('arm_lo', ao=.7, ground=False, aod=.1)
def _(a):
    L = ARM_L[1]; cl = a.m('cloth', '#808080'); cf = a.m('cuff', '#606060'); K = [(z, r, r, 0, 0) for z, r in dome(.049, .0)]+spl([(0, .051, .051, 0, 0), (-.08, .050, .049, 0, -.004), (-.17, .043, .042, 0, -.005), (-.225, .041, .039, 0, -.004)], 13)
    a.add(limb(K, 18, lambda t, z: wrk(t, z, .0, .07, .0070)+wrk(t, z, -.19, .05, .0055, 120)), cl); a.add(limb([(-.212, .046, .044, 0, -.004), (-.214, .0495, .0475, 0, -.004), (-.248, .0485, .0465, 0, -.003), (-.252, .046, .044, 0, -.003), (-.250, .036, .034, 0, -.002), (-.225, .032, .030, 0, -.002)], 18, None, False, False), cf)
    a.add(limb([(-.20, .031, .026, 0, -.002), (-.24, .0285, .0235, 0, -.001), (-L-.006, .0275, .0225, 0, 0), (-L-.022, .025, .020, 0, 0)], 14, None), a.m('skin', NSKIN)); [a.add(lathe([(.004, 0), (.0055, .0012), (.005, .0025), (0, .002)], 8, T=Tr(0, .0445, z) @ Rx(-pi/2)), a.m('button', '#2a2016')) for z in (-.224, -.238)]
@asset('robe_up', ao=.7, ground=False, aod=.12)
def _(a):
    U = ARM_L[0]; K = [(z, r, r, 0, 0) for z, r in dome(.074, -.008, 5, .62)]+spl([(-.008, .075, .076, 0, 0), (-.12, .084, .084, 0, 0), (-U, .092, .09, 0, 0)], 11)+[(-U-.03, .08, .08, 0, 0), (-U-.05, .04, .04, 0, 0)]; a.add(limb(K, 22, lambda t, z: (.0045*sin(t*5+z*9)+.003*sin(t*9+z*17))*min(1, .4-z*3)+wrk(t, z, -U, .08, .004, 60)), a.m('cloth', '#4d1d22'))
@asset('robe_lo', ao=.8, ground=False, aod=.12)
def _(a):
    L = ARM_L[1]; cl = a.m('cloth', '#4d1d22'); cf = a.m('cuff', '#32131a'); inn = a.m('hood_in', '#0c0708'); fo = lambda t, z: (.006*sin(t*5+z*8+1)+.004*sin(t*9+z*15))*min(1, .3-z*4)
    K = [(z, r, r, 0, 0) for z, r in dome(.078, .0)]+spl([(0, .082, .082, 0, 0), (-.13, .106, .108, 0, .012), (-.245, .132, .140, 0, .03)], 10); a.add(limb(K, 26, fo, True, False), cl)
    a.add(limb([(-.245, .1325, .1405, 0, .03), (-.247, .136, .144, 0, .03), (-.272, .139, .147, 0, .034), (-.276, .136, .144, 0, .034), (-.27, .128, .136, 0, .033)], 26, fo, False, False), cf); a.add(limb([(-.268, .1275, .1355, 0, .033), (-.13, .098, .10, 0, .012), (-.02, .06, .06, 0, 0)], 26, fo, False, True), inn)
    a.add(limb([(-.05, .036, .034, 0, 0), (-.16, .031, .028, 0, 0), (-.24, .0285, .0235, 0, 0), (-L-.006, .0275, .0225, 0, 0), (-L-.022, .025, .020, 0, 0)], 14, None), a.m('skin', '#8f8f7a'))
@asset('leg_up', ao=.7, ground=False, aod=.12)
def _(a):
    U = LEG_L[0]; K = [(z, r, r, 0, 0) for z, r in dome(.084, .0)]+spl([(0, .088, .090, 0, 0), (-.12, .082, .084, 0, -.008), (-.28, .070, .070, 0, -.008), (-U, .061, .062, 0, -.002)], 14)+[(-U-.03, .054, .055, 0, 0), (-U-.05, .03, .03, 0, 0)]; a.add(limb(K, 20, lambda t, z: wrk(t, z, -U, .10, .0080, 75)+wrk(t, z, -.05, .06, .0070, 60)+.002*sin(t*4+z*16)), a.m('trousers', '#808080'))
@asset('leg_lo', ao=.7, ground=False, aod=.12)
def _(a):
    tr = a.m('trousers', '#808080'); bt = a.m('boot', '#1c1a18'); K = [(z, r, r, 0, 0) for z, r in dome(.060, .0)]+spl([(0, .062, .063, 0, -.004), (-.12, .062, .064, 0, .008), (-.24, .055, .057, 0, .006), (-.315, .057, .060, 0, .004)], 12)
    a.add(limb(K+[(-.320, .055, .058, 0, .004), (-.316, .044, .047, 0, .004)], 20, lambda t, z: wrk(t, z, .0, .08, .0070, 80)+wrk(t, z, -.28, .05, .0090, 105)), tr); a.add(limb([(-.27, .046, .048, 0, .004), (-.34, .046, .050, 0, .003), (-LEG_L[1]-.01, .047, .053, 0, 0)], 16, None), bt)
@asset('stock_lo', ao=.6, ground=False, aod=.1)
def _(a): a.add(limb([(z, r, r, 0, 0) for z, r in dome(.044, .0)]+spl([(0, .046, .047, 0, 0), (-.11, .047, .052, 0, .010), (-.26, .035, .037, 0, .004), (-LEG_L[1]-.012, .031, .034, 0, 0)], 11), 16, lambda t, z: .0008*sin(t*20)), a.m('stock', '#2a2624'))
def nfn_of(fn, mirror=False, mats=('skin',)):
    def f(co, no, mi):
        out = [tuple(n) for n in no]; ix = [i for i, m in enumerate(mi) if m in mats]
        if not ix: return out
        P = np.array([tuple(co[i]) for i in ix]); N = np.array([out[i] for i in ix]); sg = -1 if mirror else 1; P[:, 0] *= sg; e = .0006; ev = lambda Q: fn(F(Q[:, 0], Q[:, 1], Q[:, 2])); G = np.stack([(ev(P+np.array(q)*e)-ev(P-np.array(q)*e))/2/e for q in ([1, 0, 0], [0, 1, 0], [0, 0, 1])], 1); G[:, 0] *= sg; G /= np.linalg.norm(G, axis=1)[:, None]+1e-9; w = np.clip(((G*N).sum(1)-.4)/.3, 0, 1)[:, None]; R = N*(1-w)+G*w; R /= np.linalg.norm(R, axis=1)[:, None]+1e-9
        for i, q in zip(ix, R): out[i] = tuple(q)
        return out
    return f
FY = ((-.0305, .074, .0088), (-.0105, .083, .0092), (.0098, .076, .0088), (.0290, .060, .0078))
def hand_f(p):
    d = rbx(p, (-.001, .0005, -.052), (.0135, .0385-0, .047), .0125); d = d+.010*sst(-.045, .0, p.z)*sst(.012, .04, np.abs(p.y)); w = cap(p, (0, .0, .022), (0, 0, -.012), .0215, .0235); w = w+.0045*(1-gs(p.x, .02)); d = smin(d, w, .018); d = smin(d, ell(p, (.0085, -.021, -.044), (.0135, .0175, .030)), .010); d = smin(d, ell(p, (.007, .024, -.050), (.0115, .012, .034)), .010)
    d = d+.0022*gs(p.y-.002, .012)*gs(p.z+.055, .025)*sst(.0, .012, p.x); th = chain(p, [(.004, -.026, -.026), (.012, -.047, -.052), (.018, -.056, -.076), (.021, -.058, -.097)], [.0125, .0112, .0098, .0078], .004); th = th+.0006*np.sin(p.z*900)*gs(p.z+.076, .006); d = smin(d, th, .010)
    for y, L, r in FY: d = smin(d, ell(p, (-.0045, y, -.0905), (.0088, .0088, .0115)), .006); d = d-.0009*gs(p.y-y*.8, .0028)*sst(-.004, -.012, p.x)*gs(p.z+.055, .035)
    return d
def nail_(P_, i, r): return P_
def fing_f(curl=0.0):
    def f(p):
        d = None
        for y, L, r in FY:
            ys = y*1.03; q = chain(p, [(-.001, y, .010), (.003, ys, -.42*L), (.011, ys*1.0, -.73*L), (.0205, ys*.98, -L+r*.6)], [r*1.06, r*.95, r*.84, r*.66], .003); q = q-.0015*gs(p.z+.42*L, .0055)-.0011*gs(p.z+.73*L, .0045)+.0016*(gs(p.z+.42*L-.0016, .0010)+gs(p.z+.42*L+.0016, .0010)+gs(p.z+.73*L, .0011))*sst(.004, -.003, p.x-.004)+.0010*gs(np.hypot((p.y-ys*.98)/1.0, (p.z+L-r*1.15)/1.3)-r*.62, .0009)*sst(.016, .010, p.x); d = q if d is None else smin(d, q, .0009)
        return d
    return f
FIST = lambda y, k: [(-.002, y, .012), (.002, y, -.022*k), (.024, y, -.036*k), (.041*k, y, -.020*k), (.033*k, y, .002)]
def fist_f(p):
    d = None
    for (y, L, r), k in zip(FY, (1.0, 1.06, 1.0, .88)): q = chain(p, FIST(y, k), [r*1.05, r*1.08, r*1.04, r*.96, r*.82], .003); d = q if d is None else smin(d, q, .0022)
    return d
def handmesh(a, side, fn, lo, hi, tris, nails):
    sk = a.m('skin', NSKIN); bm = mesh_sdf(fn, lo, hi, .0015, False, tris); mir = side > 0
    if mir: mirror_x(bm)
    a.add(bm, sk); a.nfn = nfn_of(fn, mir)
    def tint(p, m):
        x = -p[0] if mir else p[0]; k = 0; c = [1, 1, 1]
        for (nx, ny, nz_), r in nails: k = max(k, gs1(hypot((p[1]-ny)/1.0, (p[2]-nz_)/1.35), r)*max(0, min(1, (nx-x+.0015)/.002)))
        j = max([0]+[gs1(p[2]-z_, .005)*gs1(p[1]-y_, .008) for y_, z_ in KN.get(fn, ())])*max(0, min(1, (.004-x)/.006)); c = [1+.20*k+.03*j, 1+.02*k-.17*j, 1+.03*k-.20*j]; return c
    a.tint = tint
for _s, _n in ((-1, 'R'), (1, 'L')):
    BUILDERS['hand_'+_n] = ((lambda a, s=_s: handmesh(a, s, hand_f, (-.036, -.080, -.116), (.045, .050, .042), 1700, [((.012, -.058, -.094), .0065)])), {'ao': .7, 'ground': False, 'aod': .04})
    BUILDERS['fing_'+_n] = ((lambda a, s=_s: handmesh(a, s, FING, (-.018, -.050, -.092), (.040, .046, .024), 3000, [((.0135+.0*r, y*1.0, -L+r*1.1), r*.62) for y, L, r in FY])), {'ao': .7, 'ground': False, 'aod': .03})
    BUILDERS['fist_'+_n] = ((lambda a, s=_s: handmesh(a, s, fist_f, (-.018, -.050, -.058), (.064, .046, .026), 1900, [])), {'ao': .7, 'ground': False, 'aod': .03})
FING = fing_f(); KN = {hand_f: [(y, -.0905) for y, L, r in FY], FING: [(y, -.42*L) for y, L, r in FY]+[(y, -.73*L) for y, L, r in FY], fist_f: [(y, -.024) for y, L, r in FY]}
def boot2(a, boot, sole, k, lady=False):
    m = a.m('boot', boot); so = a.m('sole', sole); lc = a.m('lace', '#14110e' if not lady else sole); A_ = -ANKLE; w = .044*k
    def f(p):
        d = cap(p, (0, .006, .03), (0, .008, -.040), .047*k, .046*k) if not lady else cap(p, (0, .004, .0), (0, .012, -.040), .036*k, .036*k); d = smin(d, ell(p, (0, .020, A_+.030), (w*.95, .052*k, .034)), .025); d = smin(d, ell(p, (.002, -.045*k, A_+.026), (w*.98, .070*k, .032)), .03); d = smin(d, ell(p, (.004, -.112*k, A_+.023), (w*1.02, .062*k, .026)), .024); d = smax(d, A_+.012-p.z, .005); q = np.abs(p.y+.115*k-.0)-.0; d = d-.0012*sst(.0, .004, -p.y-.118*k)*sst(0, .003, .055+A_-p.z); d = d+.0018*np.sin(p.z*130+p.y*40)*gs(p.z+.032, .02)*sst(.03, -.0, p.y)
        return d
    bm = mesh_sdf(f, (-.065, -.20*k, A_), (.068, .085, .085), .0034, False, 1500); a.add(bm, m); a.nfn = nfn_of(f, False, ('boot',))
    # подошва с рантом и каблуком
    out = lambda g: [V((x*(w+g)+.003, y*k, 0)) for x, y in ((0, .072+g), (.62, .064+g*.7), (.92, .035), (.86, -.01), (.90, -.06), (1.06, -.105), (.98, -.140), (.66, -.165-g*.7), (0.06, -.176-g), (-.56, -.163-g*.7), (-.92, -.135), (-1.0, -.10), (-.80, -.05), (-.78, -.01), (-.90, .035), (-.62, .064+g*.7))]
    def slab_(g, z0, z1, pts=None): o = pts or out(g); return grid([[V((0, -.05*k, z1))]*len(o), [V((p.x*.97, p.y*.985, z1)) for p in o], [V((p.x, p.y, z1-.002)) for p in o], [V((p.x, p.y, z0+.002)) for p in o], [V((p.x*.97, p.y*.985, z0)) for p in o], [V((0, -.05*k, z0))]*len(o)], True, True)
    a.add(slab_(.005, A_+.007, A_+.0155), so); a.add(slab_(.002, A_, A_+.0085, [V((p.x, p.y, 0)) if p.y > .012*k else V((p.x, .012*k, 0)) for p in out(.003)]), so); a.add(slab_(.001, A_, A_+.0085, [V((p.x, p.y, 0)) if p.y < -.035*k else V((p.x, -.035*k, 0)) for p in out(.003)]), so)
    if not lady:
        for i in range(5): z = A_+.058+i*.0155; y = -.052*k+i*.0075-(0 if i > 1 else .012*(2-i)); [a.add(tube([V((-.016*s, y+.003, z)), V((0, y-.0035, z+.005)), V((.016*s, y+.003, z+.011))], .0019, 4), lc) for s in (-1, 1)]
        for s in (-1, 1): z = A_+.136; a.add(tube([V((0, -.040*k, z)), V((s*.016, -.050*k, z+.008)), V((s*.022, -.052*k, z-.006)), V((s*.010, -.048*k, z-.008)), V((0, -.042*k, z))], .0016, 4), lc)
    else: a.add(tube([V((-.036*k, -.02, A_+.052)), V((0, -.038, A_+.062)), V((.036*k, -.02, A_+.052))], .0045, 5), lc); a.add(sph(.005, .003, .005, at=(.034*k, -.026, A_+.053), seg=8, rings=5), a.m('brass', '#8f7436'))
@asset('foot', ao=.8, ground=False, aod=.08)
def _(a): boot2(a, '#1c1a18', '#0e0d0c', 1.0)
@asset('shoe', ao=.8, ground=False, aod=.08)
def _(a): boot2(a, '#2a221c', '#141210', .86, True)
@asset('wpn_crowbar', ao=.4)
def _(a):
    m = a.m('iron', '#4a3f3a'); r = a.m('rust', '#5a3a28'); q = lambda P_, R_, mm: a.add(tube(P_, R_, 6), mm); q([V((0, .22, 0)), V((0, 0, 0)), V((0, -.30, 0)), V((0, -.52, 0)), V((0, -.575, .018)), V((0, -.585, .058)), V((0, -.555, .092)), V((0, -.52, .102))], [.0125]*6+[.012, .009], m); [a.add(rbox(.007, .042, .007, (s*.0085, -.512, .101), .002), m) for s in (-1, 1)]; a.add(rbox(.030, .055, .008, (0, .245, -.004), .003, Rx(.18)), m); q([V((0, .1, 0)), V((0, .0, 0))], [.0134, .0134], r)
@asset('wpn_club', ao=.5)
def _(a):
    w = a.m('wood', '#4a3a28'); w2 = a.m('woodd', '#33271a'); ir = a.m('iron', IRON); bm = tube([V((0, .12, 0)), V((0, .06, .002)), V((0, -.1, 0)), V((.004, -.28, .003)), V((0, -.44, 0)), V((-.002, -.53, .002))], [.019, .0165, .018, .026, .034, .029], 10); [setattr(v, 'co', v.co+V((nz(v.co, 26, 1), 0, nz(v.co, 26, 2)))*.007) for v in bm.verts]; a.add(bm, w); [a.add(tube([V((cos(t)*.018, .045-.013*k+.004*sin(t), sin(t)*.018)) for t in [i/10*6.283 for i in range(11)]], .0035, 4, False, False), a.m('rope', '#7a684a')) for k in range(6)]
    for y in (-.33, -.46): a.add(tube([V((cos(t)*(.031 if y > -.4 else .036), y, sin(t)*(.031 if y > -.4 else .036))) for t in [i/12*6.283 for i in range(13)]], .004, 4, False, False), ir)
    for k in range(7): g = k*2.4; y = -.36-.025*k; d = V((cos(g), 0, sin(g))); a.add(tube([V((0, y, 0))+d*.028, V((0, y, 0))+d*.052], [.0035, .0012], 4), ir)
def matte(f):
    def m(self, name, color, em=0.0): return f(self, name, color, 0.0 if name.split('_')[0].rstrip('2') in ('gold', 'silver', 'brass', 'chain', 'necklace', 'buttons') else em)
    return m
Z.A.m = matte(Z.A.m)
@asset('hero_body')
def _(a):
    cfg = {'cloth': '#8a7450', 'cloth2': '#6f5c3e', 'skin': '#c9a183', 'trousers': '#3a3530', 'nobelt': 1}; cm, c2 = torso(a, cfg); zs = [1.485, 1.44, 1.3, 1.16, 1.0, .82, .60]; shirt_front(a, cfg, a.m('shirt', '#c9c2b0'), a.m('tie', '#8a2f28'), w=.07, low=1.17); collar(a, cfg, 1.49, 1.53, .006, a.m('shirt', '#c9c2b0'))
    ow = [.066, .068, .044, .004, .003, .006, .022]; garment(a, cfg, zs, [.014, .020, .022, .022, .022, .040, .066], cm, lambda z: at_z(zs, ow, z), fold=.18); lapels(a, cfg, cm, zs, ow, 1.17); collar(a, cfg, 1.49, 1.54, .020, c2); beltv(a, cfg, .985, .046, .034, a.m('belt', '#5a452c')); O = V((0, 0, 0))
    patch_pocket(a, cfg, cm, c2, .062, .140, .745, .845); bv = body_bvh(a); bt = a.m('button', '#2a2016'); buttons(a, bv, [(s_*.038, z) for z in (1.14, 1.06, .90) for s_ in (-1, 1)], bt, .0105)
wear_ = lambda c, **k: dict({'cloth': c}, **k)
OLDFOLK = {
 'vill_body_0': wear_('#5a6b4a', k=1.08, trousers='#33302c', wear=[('stripes', '#48563b', [1.06, 1.12, 1.18, 1.24, 1.30, 1.36]), ('collar', '#48563b', .034), ('belt', '#2a2018'), ('patch', '#6d7a58', .09, 1.12), ('suspenders', '#3a2c20')]),
 'vill_body_1': wear_('#6b5346', trousers='#3a342e', wear=[('coat', '#6b5346', .56, 0.), ('scarf', '#5a2a2a'), ('toggles', '#c9b98a'), ('pockets', '#5a4438', .72)]),
 'vill_body_2': wear_('#4f5d6b', k=.92, kz=1.05, trousers='#2e2c2a', wear=[('shirt', '#a49c88'), ('coat', '#4f5d6b', .56, .05), ('collar', '#404c58', .02), ('buttons', '#1c1a18', -.05, [1.12, 1.02, .92]), ('pockets', '#46535f', .74), ('patch', '#5c6a70', .1, 1.02)]),
 'vill_body_3': wear_('#77705f', k=1.16, kd=1.05, fat=1.0, trousers='#33302c', wear=[('apron', '#b9b4a4'), ('collar', '#5e5849', .016), ('suspenders', '#3a2c20')])}
OLDFOLK['vill_body_3']['skin'] = '#b8987e'
for _n, _b in OLDFOLK.items(): _b.setdefault('skin', VSKIN); BUILDERS[_n] = ((lambda a, b=_b: person(a, b)), {})
OLDW = {'wom_body_0': dict(sex='f', cloth='#5a4a5a', skirt='#3a3440', k=.9, kd=.95, shw=.94, hipw=1.06, wear=[('shawl', '#7a6a58'), ('buttons', '#2a2016', 0., [1.12, 1.06])]), 'wom_body_1': dict(sex='f', cloth='#6a5a44', skirt='#4a3a2e', k=.94, kd=.95, fat=.45, chest=.08, wear=[('apron', '#cfc8b4'), ('collar', '#5a4c38', .012)]), 'wom_body_2': dict(sex='f', cloth='#3a3a3e', skirt='#2a2a2e', k=.86, kd=.95, hunch=.7, skirtw=.85, wear=[('shawl', '#4a4a46'), ('necklace', '#8a8272')]),
 'kid_body_0': dict(cloth='#4a5a6a', k=.74, kz=.66, trousers='#3a3836', wear=[('coat', '#4a5a6a', .74, 0.), ('collar', '#3c4a58', .010), ('buttons', '#2a2016', 0., [1.36, 1.24, 1.12, 1.0])]), 'kid_body_1': dict(sex='f', cloth='#7a4a44', skirt='#6a3e3a', k=.74, kz=.66, hem=.42, wear=[('whitecollar', '#d8d0c0'), ('buttons', '#d8d0c0', 0., [1.34, 1.24, 1.14])])}
for _n, _b in OLDW.items(): _b['skin'] = NSKIN; BUILDERS[_n] = ((lambda a, b=_b: person(a, b)), {})
@asset('cult_body')
def _(a):
    cfg = {'cloth': '#4d1d22', 'skin': '#8f8f7a', 'robe': 1, 'nobelt': 1, 'k': 1.04}; cm, c2 = torso(a, cfg); rb2 = a.m('robe2', '#32131a'); rope = a.m('rope', '#b9a36a'); sig = a.m('sigil', '#5fd6c0', .35); skirtl(a, cfg, [1.02, .8, .5, .25, .03], [.022, .060, .110, .150, .180], cm, fold=.34); skirtl(a, cfg, [.10, .025], [.176, .188], rb2, fold=.34)
    for dz in (0, .022): a.add(tube([bpt(cfg, i/28*2*pi, .985+dz+.004*sin(i*.45), .038, 0, 0) for i in range(29)], .0115, 7, False, False), rope)
    for s_, L_ in ((-1, .46), (1, .56)): cord(a, [(s_*.03, .98), (s_*.055, .75), (s_*.045, L_)], .0105, rope, .016); bv = body_bvh(a); p = onb(bv, s_*.045, L_, .018); a.add(lathe([(.004, .02), (.018, .010), (.020, -.004), (.015, -.018), (.020, -.075), (.006, -.08)], 10, T=Tr(*p)), rope)
    skirtl(a, cfg, [1.505, 1.44, 1.34, 1.20], [.018, .040, .060, .076], rb2, fold=.22); bv = body_bvh(a); cl = a.m('clasp', '#8f7436'); O = V((0, 0, 0)); p = onb(bv, 0, 1.345, .006); T = Tr(*p) @ Rx(pi/2+.18); a.add(lathe([(.034, 0), (.040, .003), (.038, .008), (.030, .009), (.028, .005), (0, .005)], 20, T=T), cl); [a.add(tube([T @ V((.010*sin(g*2)*(1-u*.4)*cos(g)+.024*u*cos(g+u*1.3), .024*u*sin(g+u*1.3), .0075)) for u in [i/7 for i in range(8)]], [.0032*(1-i/9) for i in range(8)], 4), sig) for g in [k*2*pi/5 for k in range(5)]]
for _w in ('SF',): pass
BODYN = [n for n in HEADS]; grp('v2_bodies.json', *BODYN)
for _n in BODYN: Z.SUBD.discard(_n); Z.SUBD2.discard(_n)
# всё, что вызывает переписанные здесь функции, в zov_lib ищет их по глобальным именам модуля
Z._cband0 = Z.cband
for _f in ('beltv', 'tlevels', 'cband', 'coat', 'patch_pocket', 'lapels', 'prof_', 'tring_at', 'tring', 'torso', 'garment', 'skirtl', 'collar', 'buttons', 'apron_trim', 'person'): setattr(Z, _f, globals()[_f])
Z._person0 = _person0
@asset('wpn_torch', ao=.6)
def _(a):
    """смоляной факел: сучковатая палка со снятой местами корой, железный обод с шипами, промасленная ветошь в несколько витков, лохмотья"""
    rr = random.Random(8); w = a.m('shaft', '#4a3524'); bk = a.m('bark', '#2c2219'); ir = a.m('iron', '#2f2c2a'); c = a.m('wrap_cloth', '#3a2d20'); c2 = a.m('char_cloth', '#17120e'); e = a.m('ember', '#ff7a22', .8)
    P = lambda t: V((.006*sin(t*9), .09-t*.91, -.066*t**1.5+.005*sin(t*7+1)))
    a.add(tube([P(i/10) for i in range(11)], [.0185+.002*sin(i*2.1)+.0008*i for i in range(11)], 9), w)
    for t, s in ((.42, .02), (.58, .017), (.7, .021)): a.add(ico(s, 1, P(t)+V((.012*cos(t*40), 0, .012*sin(t*40)))), bk)
    for k in range(5):
        t0 = .28+k*.09; an = rr.uniform(0, 6.28); a.add(tube([P(t0+j*.03)+V((cos(an)*.018, 0, sin(an)*.018)) for j in range(4)], [.004, .009, .008, .003], 5), bk)
    ax = (P(1)-P(.8)).normalized(); u = ax.orthogonal().normalized(); v = ax.cross(u); top = P(.8)
    ring = lambda t, r, an: top+ax*t+u*(cos(an)*r)+v*(sin(an)*r)
    for z, r in ((-.012, .03), (.018, .036)): a.add(tube([ring(z, r, i*pi/8) for i in range(17)], .0055, 5), ir)
    for i in range(4): an = i*pi/2+.3; a.add(tube([ring(-.012, .031, an), ring(.05, .05, an), ring(.15, .063, an+.1)], [.005, .0045, .002], 5), ir)
    for q, (m, r0, h0) in enumerate(((c, .034, .02), (c, .043, .045), (c2, .046, .075), (c2, .047, .105), (c2, .041, .135), (c2, .03, .158))):
        ph = q*1.7; a.add(tube([ring(h0+.012*sin(i*pi/10+ph)+.004*sin(i*1.9), r0+.005*sin(i*1.3+ph), i*pi/10+ph) for i in range(22)], [.017+.003*sin(i*.9+q) for i in range(22)], 6), m)
    for i in range(5):
        an = rr.uniform(0, 6.28); p0 = ring(rr.uniform(.0, .06), .05, an); d = V((rr.uniform(-.01, .01), rr.uniform(-.01, .02), -rr.uniform(.05, .11)))
        a.add(tube([p0, p0+d*.5+V((rr.uniform(-.008, .008), 0, 0)), p0+d], [.007, .005, .001], 4), c)
    for i in range(9): an = i*2.4; a.add(ico(.0085, 0, ring(.09+.009*i, .056-.002*i, an)), e)
